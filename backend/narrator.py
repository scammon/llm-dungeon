"""Narrator: OpenAI-compatible LLM client pointed at Dailey AI.

This replaces the local llama.cpp client (llm.py). Dailey AI exposes an
OpenAI-compatible chat endpoint via the injected env vars:
  DAILEY_AI_BASE_URL  e.g. https://ai.dailey.cloud/api/projects/<id>/ai
  DAILEY_AI_KEY       bearer token
  DAILEY_AI_MODEL     e.g. dailey-fast | dailey-pro | dailey-mini

Design (unchanged from the CLI):
  * The LLM only ever adds narrative flavor. Every method degrades gracefully:
    on any error (server down, timeout, empty result) it returns None and the
    engine uses pre-written fallback text, so the game is always playable.
  * NO_THINK appends /no_think for reasoning models that emit a thinking block
    before content. Off by default for the managed model; enable with
    DAILEY_AI_NOTHINK=1 if you know the hosted model wants it.
"""
import json
import os
import re
import requests

BASE_URL = os.environ.get("DAILEY_AI_BASE_URL", "").rstrip("/")
API_KEY = os.environ.get("DAILEY_AI_KEY", "")
MODEL = os.environ.get("DAILEY_AI_MODEL", "dailey-fast")
NO_THINK = os.environ.get("DAILEY_AI_NOTHINK", "0") == "1"
REQUEST_TIMEOUT = int(os.environ.get("DAILEY_AI_TIMEOUT", "60"))

MAX_TOKENS_SHORT = 140    # item flavor, room description, taunts
MAX_TOKENS_MED = 320      # NPC dialogue, examinations, lore
MAX_TOKENS_LONG = 520     # boss monologues, death scenes
TEMPERATURE = float(os.environ.get("DAILEY_AI_TEMP", "0.8"))

# Dialogue runs cooler than ambient prose: it must be specific, not flowery.
DIALOGUE_TEMP = 0.7
DIALOGUE_MAX = 200        # hard cap so replies stay 1-3 sentences

# Shared anti-purple-prose rules appended to narrator prompts. The failure
# mode we fight: with no concrete facts to reference, the model fills space
# with gothic filler ("the shadows whisper of forsaken halls..."). Grounding
# the prompt in real game facts (lore, monsters, items) plus these rules and
# a good/bad example keeps replies specific and playable.
STYLE_RULES = (
    " Style rules (hard): be concrete — name at least one specific thing "
    "that exists in this game (a monster, an item, a place, a piece of lore, "
    "or actionable advice). Never write empty atmosphere. Avoid these "
    "cliches: 'forsaken', 'eerie', 'shadows whisper', 'charged with', "
    "'the weight of', 'unspoken', 'consume you', 'ancient evil', "
    "'malevolent', 'sense of dread'. Respect the sentence limit exactly."
)

_JSON_ESCAPES = {"n": "\n", "t": "\t", "r": "\r", '"': '"', "\\": "\\", "/": "/"}


def rapport_attitude(r):
    """One-line attitude hint for the NPC system prompt, from rapport."""
    if r <= -3:
        return "You intensely distrust and dislike the player."
    if r <= -1:
        return "You are wary of the player."
    if r >= 3:
        return "You warmly trust and like the player."
    if r >= 1:
        return "You are friendly toward the player."
    return "You are neutral toward the player."


def extract_reply(buf):
    """Incrementally pull the "reply" string value out of a partial JSON
    buffer. Returns the decoded text so far ("" if the value hasn't started).
    Stops before an incomplete escape sequence so no partial char is emitted.
    """
    m = re.search(r'"reply"\s*:\s*"', buf)
    if not m:
        return ""
    s = buf[m.end():]
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '"':
            break
        if c == "\\":
            if i + 1 >= len(s):
                break  # incomplete escape; wait for more input
            nxt = s[i + 1]
            if nxt in _JSON_ESCAPES:
                out.append(_JSON_ESCAPES[nxt])
                i += 2
                continue
            if nxt == "u" and i + 6 <= len(s):
                try:
                    out.append(chr(int(s[i + 2:i + 6], 16)))
                    i += 6
                    continue
                except ValueError:
                    break
            break
        out.append(c)
        i += 1
    return "".join(out)


def parse_dialogue_json(text):
    """Parse a structured NPC reply. Returns (reply, action|None). Falls back
    to treating the whole text as plain dialogue when it isn't valid JSON."""
    t = (text or "").strip()
    if t.startswith("```"):
        t = re.sub(r"^```[a-zA-Z]*\s*", "", t)
        t = re.sub(r"\s*```$", "", t).strip()
    try:
        obj = json.loads(t)
        if isinstance(obj, dict):
            reply = str(obj.get("reply") or "").strip()
            action = obj.get("action")
            if not isinstance(action, dict) or "type" not in action:
                action = None
            return (reply or None), action
    except Exception:
        pass
    return (t or None), None


class Narrator:
    def __init__(self, enabled=None, verbose=False):
        self.enabled = (BASE_URL != "") if enabled is None else enabled
        self.verbose = verbose
        self._available = None  # lazily probed

    # -- low-level ---------------------------------------------------------
    def _headers(self):
        h = {"Content-Type": "application/json"}
        if API_KEY:
            h["Authorization"] = f"Bearer {API_KEY}"
        return h

    def probe(self):
        """Return True if the endpoint answers /models."""
        if not BASE_URL:
            self._available = False
            return False
        try:
            r = requests.get(BASE_URL + "/models", headers=self._headers(), timeout=5)
            self._available = r.status_code == 200
        except Exception:
            self._available = False
        return self._available

    def ready(self):
        if self._available is None:
            self.probe()
        return self.enabled and self._available

    def _chat(self, system, user, max_tokens, temperature, think, on_chunk=None):
        if not self.enabled:
            return None
        if self._available is None:
            self.probe()
        if not self._available:
            return None

        if not think and NO_THINK:
            user = user.rstrip() + "\n/no_think"

        payload = {
            "model": MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
        try:
            if on_chunk is not None:
                return self._chat_stream(payload, on_chunk)
            r = requests.post(BASE_URL + "/chat/completions", json=payload,
                              headers=self._headers(), timeout=REQUEST_TIMEOUT)
            r.raise_for_status()
            data = r.json()
            msg = data["choices"][0]["message"]
            content = (msg.get("content") or "").strip()
            if self.verbose and content:
                print(f"[narrator] {len(content)} chars, "
                      f"{data.get('usage', {}).get('completion_tokens', '?')} tok")
            return content or None
        except Exception as e:
            if self.verbose:
                print(f"[narrator] error: {e}")
            return None

    def _chat_stream(self, payload, on_chunk):
        """Stream an OpenAI-compatible chat completion, calling on_chunk per
        delta. Returns the full accumulated content (or None on failure)."""
        payload["stream"] = True
        parts = []
        with requests.post(BASE_URL + "/chat/completions", json=payload,
                           headers=self._headers(), timeout=REQUEST_TIMEOUT,
                           stream=True) as r:
            r.raise_for_status()
            for line in r.iter_lines(decode_unicode=True):
                if not line or not line.startswith("data:"):
                    continue
                body = line[5:].strip()
                if body == "[DONE]":
                    break
                try:
                    delta = json.loads(body)["choices"][0].get("delta") or {}
                except Exception:
                    continue
                piece = delta.get("content")
                if piece:
                    parts.append(piece)
                    on_chunk(piece)
        text = "".join(parts).strip()
        if self.verbose and text:
            print(f"[narrator] streamed {len(text)} chars")
        return text or None

    # -- high-level prompts ------------------------------------------------
    def room_scene(self, room_desc, depth, details=None):
        """Paint the room the player steps into. 1-3 sentences, grounded in
        what is concretely present (details) so it isn't empty atmosphere."""
        system = ("You are the narrator of a dark-fantasy dungeon crawler. "
                  "Describe what the player sees on entering a room. 1-3 "
                  "sentences, present tense, no lists. Do not mention the "
                  "player by name. Do not end with a question." + STYLE_RULES)
        user = f"Depth {depth}. Room: {room_desc}."
        if details:
            user += f" What is concretely here: {details}. Describe only these things."
        user += " Write the scene the player sees as they step in."
        return self._chat(system, user, MAX_TOKENS_SHORT, TEMPERATURE, think=False)

    def item_flavor(self, item_name, rarity, item_type, stats):
        """Lore-flavored description for a notable item (Epic/Legendary)."""
        system = ("You write item lore for a dark-fantasy RPG. Give this item a "
                  "haunting one-sentence backstory or inscription. 1 sentence, "
                  "under 30 words. No quotes around it.")
        user = (f"Item: {item_name} ({rarity} {item_type}). Stats: {stats}. "
                f"Write its lore.")
        return self._chat(system, user, 60, 0.9, think=False)

    def monster_intro(self, monster_name, monster_desc, is_boss):
        """A taunt / first impression when a new monster (or boss) appears."""
        system = ("You are the narrator of a dark-fantasy dungeon crawler. "
                  + ("The player faces a BOSS. Write a dramatic 1-2 sentence "
                     "monologue or taunt in its voice, then one narrator line. "
                     if is_boss else
                     "Write a short 1-sentence narrator line as this creature "
                     "reveals itself. ")
                  + "Present tense, no lists.")
        user = f"{monster_name}: {monster_desc}"
        mtok = MAX_TOKENS_MED if is_boss else MAX_TOKENS_SHORT
        return self._chat(system, user, mtok, 0.9, think=False)

    def npc_reply(self, npc_name, npc_persona, player_says, context):
        """Free-form in-character NPC dialogue. (Legacy; kept for callers
        that don't need memory/rapport/structured actions.)"""
        system = (f"You are {npc_name} in a dark-fantasy dungeon. "
                  f"Persona: {npc_persona}. Stay in character, reply in 1-3 "
                  f"sentences. You are a game NPC: you may offer clues, sell "
                  f"things, or teach the player, but you never control game "
                  f"state. If the player says something odd, respond "
                  f"colorfully in character.")
        user = f"Context: {context}\nThe player says: {player_says}"
        return self._chat(system, user, MAX_TOKENS_MED, 0.9, think=False)

    def npc_dialogue(self, npc_name, npc_persona, player_says, context,
                     history=None, rapport=0, facts=None, secret=None,
                     on_chunk=None):
        """In-character NPC reply with memory, rapport and structured intents.

        `secret` is one real, undiscovered lore fragment the NPC may ground a
        clue in (so hints reference something that actually exists instead of
        inventing vague atmosphere).

        The model answers with a raw JSON object:
            {"reply": "...", "action": null | {"type": "hint"|"discount"|"quest"}}
        Returns (reply, action). On any parse failure the raw text is used as
        the reply. When on_chunk is given, the reply text is streamed
        incrementally (the JSON wrapper is never shown).
        """
        system = (f"You are {npc_name}, an NPC in a dark-fantasy dungeon "
                  f"roguelite. {npc_persona} "
                  f"Speak in your own voice. "
                  f"{rapport_attitude(rapport)} You may offer clues, sell "
                  "things, or teach, but you never control game state."
                  + STYLE_RULES + " "
                  'Example — good: "The rats came first. Then the things that '
                  'feed the rats. Count your torches before you go deeper." '
                  'Example — bad, never write this: "Ah, traveler, the shadows '
                  'whisper of forsaken halls and the weight of unspoken '
                  'choices..." '
                  "Respond with ONLY a raw JSON object — no markdown fences, "
                  'no commentary: {"reply": "<your in-character reply>", '
                  '"action": null}. Set "action" to exactly one of '
                  '{"type":"hint"} (let slip a lore secret), '
                  '{"type":"discount"}, or {"type":"quest"} only when it '
                  "genuinely fits the moment.")
        parts = [f"Context: {context}"]
        if secret:
            parts.append("Something true you know and may mention (paraphrase "
                         "in your voice, keep the concrete facts, do not "
                         "invent beyond it): " + secret)
        if facts:
            parts.append("What you know about this player: " + "; ".join(facts))
        if history:
            transcript = []
            for turn in history[-8:]:
                who = "You" if turn.get("who") == "npc" else "The player"
                transcript.append(f"{who} said: {turn.get('text', '')}")
            if transcript:
                parts.append("Your conversation so far:\n" + "\n".join(transcript))
        parts.append(f"The player says: {player_says}")
        user = "\n".join(parts)

        if on_chunk is None:
            full = self._chat(system, user, DIALOGUE_MAX, DIALOGUE_TEMP, think=False)
            if full is None:
                return None, None
            return parse_dialogue_json(full)

        # Streaming: emit the reply text as it arrives, hide the JSON wrapper.
        buf = []
        emitted = 0

        def feed(piece):
            nonlocal emitted
            buf.append(piece)
            text = extract_reply("".join(buf))
            if len(text) > emitted:
                on_chunk(text[emitted:])
                emitted = len(text)

        full = self._chat(system, user, DIALOGUE_MAX, DIALOGUE_TEMP,
                          think=False, on_chunk=feed)
        if full is None:
            return None, None
        reply, action = parse_dialogue_json(full)
        if reply and len(reply) > emitted:
            on_chunk(reply[emitted:])
        return reply, action

    def npc_scene(self, npcs, player_line, context, on_chunk=None):
        """Banter between several NPCs sharing a room, addressed to the player.
        Returns a plain-text scene with speaker-prefixed lines."""
        roster = "; ".join(f"{n['name']} ({n['persona']})" for n in npcs)
        system = ("You are the narrator of a dark-fantasy dungeon. Several "
                  "NPCs share this room and the player has just spoken. Write "
                  "a short scene (2-4 sentences) in which the NPCs react to "
                  "the player and perhaps to each other, each in their own "
                  "voice. Prefix every line with the speaker's name followed "
                  "by a colon. No lists. Do not change game state."
                  + STYLE_RULES)
        user = f"NPCs: {roster}\nContext: {context}\nThe player says: {player_line}"
        return self._chat(system, user, MAX_TOKENS_MED, 0.9, think=False,
                          on_chunk=on_chunk)

    def quest_flavor(self, npc_name, npc_persona, quest_desc):
        """In-character ask for a quest favor. 1-2 sentences."""
        system = ("You are an NPC in a dark-fantasy dungeon. In 1-2 sentences, "
                  "in character, ask the player for this favor. No lists."
                  + STYLE_RULES)
        user = (f"You are {npc_name}. Persona: {npc_persona}. "
                f"The favor you ask: {quest_desc}. Ask for it.")
        return self._chat(system, user, MAX_TOKENS_SHORT, DIALOGUE_TEMP, think=False)

    def examine(self, target_desc, room_desc, on_chunk=None):
        """Narrate the player closely examining an object/thing."""
        system = ("You are the narrator of a dark-fantasy dungeon crawler. "
                  "The player is examining something up close. Describe it in "
                  "2-3 sentences, including one concrete detail that hints at "
                  "a specific use, maker, or piece of lore. Present tense, no "
                  "lists." + STYLE_RULES)
        user = f"Room: {room_desc}\nExamining: {target_desc}"
        return self._chat(system, user, MAX_TOKENS_MED, 0.8, think=False,
                          on_chunk=on_chunk)

    def ambient(self, player_action, room_desc, on_chunk=None):
        """Narrate a free-form player action that isn't a real command."""
        system = ("You are the narrator of a dark-fantasy dungeon crawler. The "
                  "player did something not covered by the game's commands. "
                  "Narrate the result or reaction in 1-2 sentences. Present "
                  "tense, no lists. Do not invent loot or game effects."
                  + STYLE_RULES)
        user = f"Room: {room_desc}\nThe player tries: {player_action}"
        return self._chat(system, user, MAX_TOKENS_SHORT, DIALOGUE_TEMP,
                          think=False, on_chunk=on_chunk)

    def lore_entry(self, topic, seed_text):
        """Expand a fragment into a codex/lore entry."""
        system = ("You write lore codex entries for a dark-fantasy dungeon "
                  "crawler. Turn the fragment into a 2-3 sentence codex "
                  "entry with an air of discovery. No lists, no heading.")
        user = f"Topic: {topic}\nFragment: {seed_text}"
        return self._chat(system, user, MAX_TOKENS_MED, 0.85, think=False)

    def death_scene(self, player_name, how_died, depth, monster_name):
        """A dramatic 2-4 sentence depiction of the player's death."""
        system = ("You are the narrator of a dark-fantasy dungeon crawler. "
                  "The player has just died. Write a grim, memorable 2-4 "
                  "sentence death scene. Present tense shifting to past. No "
                  "lists. End on a haunting note about their gear being lost "
                  "but their knowledge surviving.")
        user = (f"The player died at depth {depth} to {monster_name}. "
                f"How it happened: {how_died}")
        return self._chat(system, user, MAX_TOKENS_LONG, 0.9, think=False)

    def victory_scene(self, player_name, depth, boss_name):
        system = ("You are the narrator of a dark-fantasy dungeon crawler. "
                  "The player has conquered the dungeon. Write a triumphant "
                  "2-3 sentence victory scene. Present tense, no lists.")
        user = f"Depth {depth}. The final boss {boss_name} is slain."
        return self._chat(system, user, MAX_TOKENS_MED, 0.9, think=False)

    def shop_blurb(self, npc_name, persona, stock_names):
        system = ("You are a shopkeeper in a dark-fantasy dungeon. Greet the "
                  "player in 1-2 sentences in character and hint at your "
                  "wares. No lists.")
        user = (f"You are {npc_name}. Persona: {persona}. "
                f"For sale: {', '.join(stock_names)}. Greet the player.")
        return self._chat(system, user, MAX_TOKENS_SHORT, 0.9, think=False)


_shared = None
def get_narrator(enabled=None, verbose=False):
    global _shared
    if _shared is None or _shared.verbose != verbose or (enabled is not None and _shared.enabled != enabled):
        _shared = Narrator(enabled=enabled, verbose=verbose)
    return _shared
