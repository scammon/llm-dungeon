import type { Action, SaveSummary, Snapshot } from "./types";

// Same origin in production (backend serves the SPA). In dev, vite proxies /api.
const BASE = "";

async function req<T>(path: string, opts?: RequestInit): Promise<T> {
  const r = await fetch(BASE + path, {
    headers: { "Content-Type": "application/json" },
    ...opts,
  });
  if (!r.ok) {
    let msg = `${r.status} ${r.statusText}`;
    try {
      const j = await r.json();
      if (j && j.detail) msg = typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail);
    } catch {
      /* ignore */
    }
    throw new Error(msg);
  }
  return r.json() as Promise<T>;
}

export const listSaves = () => req<SaveSummary[]>("/api/saves");

export const createSave = (name: string) =>
  req<SaveSummary>("/api/saves", { method: "POST", body: JSON.stringify({ name }) });

export const deleteSave = (id: string) =>
  req<{ ok: boolean }>(`/api/saves/${id}`, { method: "DELETE" });

export const getState = (id: string) => req<Snapshot>(`/api/saves/${id}/state`);

export const doAction = (id: string, action: Action) =>
  req<Snapshot>(`/api/saves/${id}/action`, { method: "POST", body: JSON.stringify(action) });

// Streaming action: POST /action/stream and consume the SSE events.
// onChunk receives narrator text as it is generated; resolves with the final
// snapshot on the `done` event. Errors thrown before the engine saw the
// request (HTTP status, e.g. 404 on an older backend) carry `preEngine = true`
// so the caller can safely retry via the plain endpoint; a mid-stream break
// does NOT, because the action may already be applied server-side.
export async function streamAction(
  id: string,
  action: Action,
  onChunk: (text: string) => void
): Promise<Snapshot> {
  const r = await fetch(`/api/saves/${id}/action/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(action),
  });
  if (!r.ok || !r.body) {
    const err = new Error(`${r.status} ${r.statusText}`) as Error & {
      preEngine?: boolean;
    };
    err.preEngine = true;
    throw err;
  }
  const reader = r.body.getReader();
  const decoder = new TextDecoder();
  let buf = "";
  let snap: Snapshot | null = null;
  let errMsg: string | null = null;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    buf += decoder.decode(value, { stream: true });
    let idx: number;
    while ((idx = buf.indexOf("\n\n")) >= 0) {
      const raw = buf.slice(0, idx).trim();
      buf = buf.slice(idx + 2);
      if (!raw.startsWith("data:")) continue;
      try {
        const ev = JSON.parse(raw.slice(5).trim());
        if (ev.type === "chunk") onChunk(ev.text || "");
        else if (ev.type === "done") snap = ev.snapshot;
        else if (ev.type === "error") errMsg = ev.text || "stream error";
      } catch {
        /* ignore malformed event */
      }
    }
  }
  if (errMsg) throw new Error(errMsg);
  if (!snap) throw new Error("stream ended without a snapshot");
  return snap;
}

// --- active-save persistence (cookie) -------------------------------------
const COOKIE = "llm_dungeon_save";

export function getActiveSave(): string | null {
  const m = document.cookie.match(new RegExp(`(?:^|; )${COOKIE}=([^;]*)`));
  return m ? decodeURIComponent(m[1]) : null;
}

export function setActiveSave(id: string | null) {
  if (id) {
    document.cookie = `${COOKIE}=${encodeURIComponent(id)}; path=/; max-age=${60 * 60 * 24 * 365}`;
  } else {
    document.cookie = `${COOKIE}=; path=/; max-age=0`;
  }
}
