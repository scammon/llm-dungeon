// Floor-map layout: BFS from the start room. x = distance from start,
// same-distance rooms stack vertically (centered). Left-to-right flow
// entrance → exit. Shared by the canvas renderer and controller routing.
export const SPACING_X = 96
export const SPACING_Y = 62

export function layout(rooms, start) {
  const ids = new Set(rooms.map((r) => r.id))
  const root = ids.has(start) ? start : rooms[0]?.id
  const adj = new Map()
  rooms.forEach((r) => adj.set(r.id, []))
  rooms.forEach((r) =>
    r.connections.forEach((c) => {
      if (ids.has(c)) {
        adj.get(r.id).push(c)
        adj.get(c).push(r.id)
      }
    })
  )
  const level = new Map()
  if (root !== undefined) {
    const q = [root]
    level.set(root, 0)
    while (q.length) {
      const cur = q.shift()
      for (const nb of adj.get(cur) || []) {
        if (!level.has(nb)) {
          level.set(nb, level.get(cur) + 1)
          q.push(nb)
        }
      }
    }
  }
  rooms.forEach((r) => { if (!level.has(r.id)) level.set(r.id, 0) })
  const groups = new Map()
  rooms.forEach((r) => {
    const l = level.get(r.id)
    if (!groups.has(l)) groups.set(l, [])
    groups.get(l).push(r.id)
  })
  let maxCount = 1
  groups.forEach((g) => { maxCount = Math.max(maxCount, g.length) })
  const pos = new Map()
  groups.forEach((g, l) => {
    const offset = ((maxCount - g.length) / 2) * SPACING_Y
    g.forEach((id, i) => {
      pos.set(id, { x: l * SPACING_X, y: offset + i * SPACING_Y })
    })
  })
  return pos
}

const STUB_R = 80

/**
 * Undiscovered doors as radial stub nodes around the current room.
 * The engine only exposes discovered rooms in the floor map, so stubs give
 * the player (and the gamepad) spatial targets for unexplored exits.
 * Moving through a stub uses {type:'move', n}; the real room then appears
 * at its true position and the stub disappears.
 * Returns [{n, type, x, y}].
 */
export function doorStubs(map, room, pos) {
  const cur = map.rooms.find((r) => r.is_current)
  if (!cur || !pos.has(cur.id)) return []
  const from = pos.get(cur.id)
  const occupied = []
  for (const cid of cur.connections) {
    const p = pos.get(cid)
    if (p) occupied.push(Math.atan2(p.y - from.y, p.x - from.x))
  }
  const slots = []
  for (let k = 0; k < 8; k++) {
    const ang = (k * Math.PI) / 4
    const taken = occupied.some((a) => {
      let d = Math.abs(a - ang) % (2 * Math.PI)
      if (d > Math.PI) d = 2 * Math.PI - d
      return d < 0.6
    })
    if (!taken) {
      slots.push({ x: from.x + STUB_R * Math.cos(ang), y: from.y + STUB_R * Math.sin(ang) })
    }
  }
  const undiscovered = room && room.doors ? room.doors.filter((d) => !d.discovered) : []
  return undiscovered
    .map((d, i) => (slots[i] ? { n: d.n, type: d.type, ...slots[i] } : null))
    .filter(Boolean)
}