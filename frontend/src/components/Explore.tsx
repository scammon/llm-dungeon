import { useEffect, useState } from "react";
import type { Action, Snapshot } from "../types";
import { Icon } from "./Icon";
import { DungeonMap } from "./DungeonMap";
import { DungeonView } from "./DungeonView";
import { rarityColor, npcSprite, rapportLabel } from "../helpers";

// True when the viewport matches the mobile breakpoint in styles.css.
function useIsMobile() {
  const [isMobile, setIsMobile] = useState(
    () => window.matchMedia("(max-width: 860px)").matches
  );
  useEffect(() => {
    const mq = window.matchMedia("(max-width: 860px)");
    const handler = (e: MediaQueryListEvent) => setIsMobile(e.matches);
    mq.addEventListener("change", handler);
    return () => mq.removeEventListener("change", handler);
  }, []);
  return isMobile;
}

// Turn a freeform line into a structured action when it matches a command,
// otherwise pass it through as freeform narration.
function parseCommand(text: string): Action {
  const t = text.trim();
  let m: RegExpMatchArray | null;
  if ((m = t.match(/^buy\s+(\d+)$/i))) return { type: "buy", n: +m[1] };
  if ((m = t.match(/^sell\s+(\d+)$/i))) return { type: "sell", n: +m[1] };
  if ((m = t.match(/^give\s+(\d+)$/i))) return { type: "give", n: +m[1] };
  if ((m = t.match(/^equip\s+(.+)$/i))) return { type: "equip", arg: m[1] };
  if ((m = t.match(/^unequip\s+(\w+)$/i))) return { type: "unequip", slot: m[1] };
  if ((m = t.match(/^drop\s+(.+)$/i))) return { type: "drop", arg: m[1] };
  if ((m = t.match(/^examine\s+(.+)$/i))) return { type: "examine", text: m[1] };
  // "talk to Bramble: hello" targets a specific NPC; bare "talk ..." lets the
  // engine match a name in the line (or use the room's first NPC).
  if ((m = t.match(/^talk\s+to\s+([^:]+):\s*(.+)$/i)))
    return { type: "talk", text: m[2], npc: m[1].trim() };
  if ((m = t.match(/^talk\s+(.+)$/i))) return { type: "talk", text: m[1] };
  return { type: "freeform", text: t };
}

export function Explore({ snap, onAction }: { snap: Snapshot; onAction: (a: Action) => void }) {
  const [cmd, setCmd] = useState("");
  const [talkTarget, setTalkTarget] = useState<string | null>(null);
  const isMobile = useIsMobile();
  const [sceneOpen, setSceneOpen] = useState(!isMobile);
  useEffect(() => { setSceneOpen(!isMobile); }, [isMobile]);
  const room = snap.room!;
  const npc = room.npcs[0];
  const depth = room.depth;
  const gold = snap.player?.gold ?? 0;
  const roomId = snap.map?.current;

  // Clicking an NPC targets them for dialogue; targeting resets per room.
  useEffect(() => { setTalkTarget(null); }, [roomId]);

  const submit = () => {
    if (!cmd.trim()) return;
    const a = parseCommand(cmd);
    // Honour a clicked NPC target for dialogue-ish actions.
    if (talkTarget && (a.type === "talk" || a.type === "freeform") && !a.npc) {
      a.npc = talkTarget;
    }
    onAction(a);
    setCmd("");
  };

  return (
    <div className="explore">
      {snap.map && (
        <DungeonMap
          map={snap.map}
          onSelect={(roomId) => onAction({ type: "move_room", room: roomId })}
        />
      )}
      <DungeonView roomType={room.type}>
        {room.npcs.map((n) => (
          <div
            key={n.name}
            className={`actor actor-npc${talkTarget === n.name ? " actor-targeted" : ""}`}
            onClick={() => setTalkTarget(talkTarget === n.name ? null : n.name)}
            title={talkTarget === n.name ? "Stop targeting" : `Talk to ${n.name}`}
          >
            <img
              className="sprite"
              src={`/sprites/${npcSprite(n.role)}.png`}
              alt={n.name}
              width={150}
              height={158}
              draggable={false}
            />
            <div className="actor-name">{n.name}</div>
          </div>
        ))}
      </DungeonView>
      <div className="room">
        <div className="room-head">
          <span className="room-type">{room.label}</span>
          <span className="muted">· depth {depth}</span>
        </div>
        <p className={`room-scene${sceneOpen ? "" : " clamped"}`}>{room.scene}</p>
        <button className="scene-toggle" onClick={() => setSceneOpen(!sceneOpen)}>
          {sceneOpen ? "less" : "more"}
        </button>

        {room.npcs.map((n) => (
          <div key={n.name} className="npc-info">
            <div className="npc-row">
              <Icon name="ui_trophy" size={18} className="c-gold" />
              <span>
                <b>{n.name}</b> <em className="muted">({n.role} · {rapportLabel(n.rapport)})</em>
                {n.discount > 0 && <span className="c-gold small"> · {n.discount}% off</span>}
              </span>
            </div>
            {n.quest && n.quest.status === "active" && (
              <div className="quest-line">✦ Favor: {n.quest.desc}</div>
            )}
          </div>
        ))}

        {(room.item_count > 0 || room.tome_count > 0 || room.has_lore) && (
          <div className="room-hints muted small">
            {room.item_count > 0 && <span>{room.item_count} item(s) here</span>}
            {room.tome_count > 0 && <span>{room.tome_count} tome(s)</span>}
            {room.has_lore && <span>a lore tablet</span>}
          </div>
        )}
      </div>

      {room.stock.length > 0 && (
        <div className="shop">
          <div className="shop-head">
            <Icon name="ui_coin" size={14} className="c-gold" />
            <span className="shop-title">{npc?.name ?? "Merchant"}'s wares</span>
            <span className="muted small">{gold}g</span>
          </div>
          <div className="shop-list">
            {room.stock.map((s) => (
              <div key={s.n} className="shop-item">
                <span className="shop-n">{s.n}</span>
                <span className="shop-name" style={{ color: rarityColor(s.rarity) }}>
                  {s.name}
                </span>
                <span className="shop-price c-gold">{s.value}g</span>
                <button
                  className="btn-tiny"
                  disabled={gold < s.value}
                  onClick={() => onAction({ type: "buy", n: s.n })}
                >
                  Buy
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="action-grid">
        {room.doors.map((d) => (
          <button key={d.n} className="btn" onClick={() => onAction({ type: "move", n: d.n })}>
            <span className="door-n">{d.n}</span> {d.label}
            {!d.discovered && <span className="muted"> ?</span>}
          </button>
        ))}
        {room.has_stairs && (
          <button className="btn btn-primary" onClick={() => onAction({ type: "descend" })}>
            <Icon name="ui_skull" size={16} /> Descend to depth {depth + 1}
          </button>
        )}
        {npc?.role === "sage" && (
          <button className="btn" onClick={() => onAction({ type: "learn" })}>
            Learn a spell
          </button>
        )}
        {(npc?.role === "healer" || npc?.role === "blacksmith") && (
          <button className="btn" onClick={() => onAction({ type: "heal" })}>
            Be mended (15g)
          </button>
        )}
        {room.type === "camp" && (
          <button className="btn" onClick={() => onAction({ type: "rest" })}>
            Rest by the fire
          </button>
        )}
      </div>

      <div className="cmd-row">
        <input
          value={cmd}
          placeholder="say or do something… (e.g. talk to Bramble: hello, give 2, examine the tablet)"
          onChange={(e) => setCmd(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && submit()}
        />
        <button className="btn btn-primary" onClick={submit} disabled={!cmd.trim()}>
          Do
        </button>
      </div>
    </div>
  );
}
