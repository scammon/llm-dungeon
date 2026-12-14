import { useEffect, useRef, useState } from "react";

export interface HpFlash {
  kind: "hit" | "heal";
  delta: number;
}

// Tracks a numeric value (HP/mana) and reports a transient flash whenever it
// changes: "hit" when it drops, "heal" when it rises, plus the delta so the UI
// can show a floating number. The flash clears itself after `ms`.
export function useHpFlash(value: number, ms = 700): HpFlash | null {
  const prev = useRef<number | null>(null);
  const [flash, setFlash] = useState<HpFlash | null>(null);

  useEffect(() => {
    const before = prev.current;
    prev.current = value;
    if (before === null || before === value) return;
    const delta = value - before;
    setFlash({ kind: delta < 0 ? "hit" : "heal", delta });
    const t = setTimeout(() => setFlash(null), ms);
    return () => clearTimeout(t);
  }, [value, ms]);

  return flash;
}

// Same idea for a keyed collection (monsters): returns a map of key -> flash.
// Keys are matched across renders; a changed value produces a flash entry that
// clears after `ms`.
export function useHpFlashMap<T extends { key: string; value: number }>(
  items: T[],
  ms = 700
): Record<string, HpFlash> {
  const prev = useRef<Record<string, number>>({});
  const [fx, setFx] = useState<Record<string, HpFlash>>({});

  useEffect(() => {
    const next: Record<string, HpFlash> = {};
    for (const it of items) {
      const before = prev.current[it.key];
      prev.current[it.key] = it.value;
      if (before !== undefined && before !== it.value) {
        next[it.key] = { kind: it.value < before ? "hit" : "heal", delta: it.value - before };
      }
    }
    if (Object.keys(next).length) setFx(next);
    // Always schedule a clear so a lingering flash can't stick around when a
    // later action leaves this key unchanged.
    const t = setTimeout(() => setFx({}), ms);
    return () => clearTimeout(t);
  }, [items, ms]);

  return fx;
}