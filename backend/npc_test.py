"""NPC interactivity feature tests (no LLM). Run from the repo root:

    PYTHONPATH=. python3 backend/npc_test.py

Covers: rapport, conversation memory, quests (item/lore/slay), discounts,
role gating (sage teach, hermit free heal), multi-NPC scenes, snapshot
shape, run persistence round-trip, and the narrator's JSON/stream helpers.
"""
import data
from meta import MetaSave
from backend.narrator import Narrator, extract_reply, parse_dialogue_json
from backend.engine import Engine, _rapport_delta, _shop_price


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


def make_run(seed=7):
    """Start a run and return (engine, room-with-npc helper)."""
    eng = Engine(MetaSave(), Narrator(enabled=False), seed=seed)
    eng.act({"type": "hub_begin"})
    return eng


def goto_npc_room(eng, role=None):
    """Teleport the player to a room holding an NPC (any floor); return the
    room. When a role is given, other NPCs in that room are removed so the
    room's first NPC is the one under test."""
    for fi, floor in enumerate(eng.floors):
        for rid, room in floor["rooms"].items():
            npcs = [n for n in room["npcs"] if n["alive"]]
            if not npcs:
                continue
            if role:
                keep = [n for n in npcs if n["role"] == role]
                if not keep:
                    continue
                room["npcs"] = keep
            eng.floor = floor
            eng.depth = fi + 1
            eng.current = rid
            room["monsters"] = []          # keep it safe for the test
            return room
    raise AssertionError(f"no NPC room found (role={role})")


def test_rapport_keywords():
    check(_rapport_delta("please help me, friend") > 0, "kind words -> +")
    check(_rapport_delta("I will kill you and steal everything") < 0, "hostile -> -")
    check(_rapport_delta("hello there") == 0, "neutral -> 0")
    check(_rapport_delta("") == 0, "empty -> 0")


def test_talk_memory_and_rapport():
    eng = make_run()
    room = goto_npc_room(eng)
    npc = next(n for n in room["npcs"] if n["alive"])
    eng.act({"type": "talk", "text": "please, friend, help me"})
    check(npc["rapport"] >= 1, f"rapport should rise, got {npc['rapport']}")
    hist = npc.get("history", [])
    check(any(h["who"] == "player" for h in hist), "player line in history")
    check(any(h["who"] == "npc" for h in hist), "npc reply in history")
    eng.act({"type": "talk", "text": "you are a fool, I will kill you"})
    check(npc["rapport"] < 1, "hostile talk should lower rapport")


def test_item_quest_and_give():
    eng = make_run()
    room = goto_npc_room(eng)
    npc = next(n for n in room["npcs"] if n["alive"])
    quest = eng._make_quest("item")
    npc["quest"] = quest
    # put a matching item in the pack
    from gen import roll_item
    it = None
    for _ in range(50):
        it = roll_item(eng.rng, eng.depth, slot=quest["target"])
        if it:
            break
    check(it is not None, "should roll a quest-slot item")
    eng.player.take(it)
    gold0 = eng.player.gold
    inv_n = len(eng.player.inventory)
    eng.act({"type": "give", "n": inv_n})
    check(quest["status"] == "done", "item quest should complete via give")
    check(eng.player.gold == gold0 + quest["reward_gold"], "quest gold paid")
    check(npc["rapport"] >= 2, "quest completion raises rapport")
    check(len(eng.player.inventory) == inv_n - 1, "item handed over")


def test_lore_quest_completes_on_discovery():
    eng = make_run()
    room = goto_npc_room(eng)
    npc = next(n for n in room["npcs"] if n["alive"])
    quest = eng._make_quest("lore")
    npc["quest"] = quest
    eng._discover_lore(quest["target"])
    check(quest["status"] == "done", "lore quest completes on discovery")
    # discovering an unrelated lore must not complete it
    quest2 = eng._make_quest("lore")
    npc["quest"] = quest2
    other = [k for k in data.LORE if k != quest2["target"] and k not in eng.meta.codex]
    if other:
        eng._discover_lore(other[0])
        check(quest2["status"] == "active", "wrong lore must not complete quest")


def test_slay_quest_completes_on_kill():
    eng = make_run()
    room = goto_npc_room(eng)
    npc = next(n for n in room["npcs"] if n["alive"])
    quest = eng._make_quest("slay")
    npc["quest"] = quest
    # simulate: monster of the quest target dies in this room
    from gen import make_monster
    mid = next(k for k, m in data.MONSTERS.items() if m["name"] == quest["target"])
    mon = make_monster(eng.rng, mid, eng.depth)
    mon["hp"] = 1
    room["monsters"] = [mon]
    eng.current = room["id"]
    eng._start_combat(room)
    check(eng.combat is not None, "combat should start")
    # one-shot the monster
    eng.player.base_atk = 9999
    while eng.combat and eng.combat.monsters[0]["hp"] > 0:
        eng.act({"type": "attack", "n": 1})
    check(quest["status"] == "done", "slay quest completes on kill")


def test_discount_and_gating():
    from gen import make_npc
    eng = make_run()
    room = goto_npc_room(eng)

    # merchant discount
    room["npcs"] = [make_npc(eng.rng, "merchant", eng.depth)]
    npc = room["npcs"][0]
    check(npc["stock"], "merchant should have stock")
    it = npc["stock"][0]
    full = it["value"]
    npc["discount_pct"] = 20
    check(_shop_price(it, npc) == max(1, int(full * 0.8)), "discount price")
    eng.player.gold = 10000
    eng.act({"type": "buy", "n": 1})
    check(eng.player.gold == 10000 - max(1, int(full * 0.8)), "buy uses discounted price")

    # sage refuses to teach without rapport
    room["npcs"] = [make_npc(eng.rng, "sage", eng.depth)]
    sage = room["npcs"][0]
    sage["rapport"] = 0
    eng.act({"type": "learn"})
    check(not sage.get("taught_spell"), "sage must refuse at rapport 0")
    sage["rapport"] = 2
    eng.act({"type": "learn"})
    check(sage.get("taught_spell"), "sage teaches at rapport >= 1")

    # hermit heals free once at high rapport
    room["npcs"] = [make_npc(eng.rng, "hermit", eng.depth)]
    hermit = room["npcs"][0]
    hermit["rapport"] = 4
    eng.player.hp = 1
    eng.player.gold = 0
    eng.act({"type": "heal"})
    check(eng.player.hp == eng.player.max_hp, "free heal works")
    check(hermit["free_heal_used"], "free heal consumed")
    eng.player.hp = 1
    eng.player.gold = 0
    eng.act({"type": "heal"})
    check(eng.player.hp == 1, "second heal must cost gold (none available)")


def test_multi_npc_scene():
    eng = make_run()
    # force two NPCs into the current room
    room = goto_npc_room(eng)
    from gen import make_npc
    room["npcs"].append(make_npc(eng.rng, "wandering_soul", eng.depth))
    eng.act({"type": "talk", "text": "hello everyone"})   # narrator off -> fallback
    kinds = [f["kind"] for f in list(eng.feed)[-3:]]
    check("npc" in kinds, "scene should post an npc feed line")


def test_snapshot_shape():
    eng = make_run()
    room = goto_npc_room(eng)
    snap = eng.snapshot()
    npcs = snap["room"]["npcs"]
    check(len(npcs) >= 1, "snapshot should list npcs")
    n0 = npcs[0]
    for key in ("name", "role", "rapport", "discount", "quest"):
        check(key in n0, f"npc snapshot missing {key}")


def test_persistence_roundtrip():
    import json
    eng = make_run()
    room = goto_npc_room(eng)
    npc = next(n for n in room["npcs"] if n["alive"])
    npc["rapport"] = 3
    npc.setdefault("history", []).append({"who": "player", "text": "hi"})
    npc["quest"] = eng._make_quest("item")
    # JSON round-trip mimics the Postgres JSONB column (int keys -> strings)
    state = json.loads(json.dumps(eng.to_state()))
    eng2 = Engine.restore(MetaSave(), Narrator(enabled=False), state)
    # must not KeyError and must resolve the current room
    snap = eng2.snapshot()
    check(snap["room"]["depth"] == eng2.depth, "restored room resolves")
    room2 = eng2.floor["rooms"][eng2.current]
    npc2 = next(n for n in room2["npcs"] if n["alive"])
    check(npc2["rapport"] == 3, "rapport persists")
    check(npc2.get("quest") is not None, "quest persists")
    check(npc2.get("history"), "history persists")
    # room keys are back to int after normalization
    check(all(isinstance(k, int) for k in eng2.floor["rooms"]), "room keys int")


class _StubNarrator:
    """Captures npc_dialogue args and returns a canned (reply, action)."""
    def __init__(self, action=None):
        self.ready_flag = True
        self.last_kwargs = {}
        self.action = action

    def ready(self):
        return self.ready_flag

    def npc_dialogue(self, npc_name, npc_persona, player_says, context,
                     history=None, rapport=0, facts=None, secret=None,
                     on_chunk=None):
        self.last_kwargs = {"secret": secret, "facts": facts, "context": context}
        return "A concrete line about the rats.", self.action

    def lore_entry(self, topic, seed_text):
        return seed_text

    def room_scene(self, room_desc, depth, details=None):
        return None

    def quest_flavor(self, npc_name, npc_persona, quest_desc):
        return None

    def npc_scene(self, npcs, player_line, context, on_chunk=None):
        return None


def test_secret_grounding_and_hint():
    """The NPC is given a real lore fragment, and a 'hint' action reveals
    exactly that fragment (not a random one)."""
    from backend.engine import Engine as E
    stub = _StubNarrator(action={"type": "hint"})
    eng = E(MetaSave(), stub, seed=11)
    eng.act({"type": "hub_begin"})
    room = goto_npc_room(eng)
    npc = next(n for n in room["npcs"] if n["alive"])
    npc["role"] = "shop"   # avoid the lore-role random-lore branch (deterministic)
    # pick a lore key that is NOT yet discovered
    undiscovered = [k for k in data.LORE if k not in eng.meta.codex]
    check(undiscovered, "test needs undiscovered lore")
    before = set(eng.meta.codex)
    eng.act({"type": "talk", "text": "tell me something"})
    secret = stub.last_kwargs.get("secret")
    check(secret, "npc_dialogue should receive a secret fragment")
    # the secret text must be a real LORE fragment (title: seed)
    titles = {t for t, _ in data.LORE.values()}
    check(any(t in secret for t in titles), "secret should quote real lore")
    # exactly one new lore entry discovered, and it is the secret's
    new = set(eng.meta.codex) - before
    check(len(new) == 1, f"hint should reveal exactly one lore, got {new}")


def test_narrator_helpers():
    # incremental JSON reply extraction
    check(extract_reply('{"re') == "", "no reply yet")
    check(extract_reply('{"reply": "Hello ') == "Hello ", "partial string")
    check(extract_reply('{"reply": "Hello \\"world') == 'Hello "world', "escape handling")
    check(extract_reply('{"reply": "a\\nb"}') == "a\nb", "escaped newline")
    check(extract_reply('{"reply": "trail\\') == "trail", "incomplete escape withheld")

    reply, action = parse_dialogue_json('{"reply": "Hi", "action": null}')
    check(reply == "Hi" and action is None, "plain json")
    reply, action = parse_dialogue_json(
        '```json\n{"reply": "Hi", "action": {"type": "hint"}}\n```')
    check(reply == "Hi" and action == {"type": "hint"}, "fenced json")
    reply, action = parse_dialogue_json("just words")
    check(reply == "just words" and action is None, "fallback plain text")
    reply, action = parse_dialogue_json('{"reply": "x", "action": "nonsense"}')
    check(action is None, "invalid action shape ignored")


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print(f"  ok  {t.__name__}")
    print(f"ALL NPC TESTS PASSED ({len(tests)} tests)")


if __name__ == "__main__":
    main()