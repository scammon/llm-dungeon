// Gamepad API support: button edge detection, stick/d-pad direction events
// with auto-repeat, and dual-rumble vibration. Standard mapping only.
import { onBeforeUnmount, ref } from 'vue'

export const BTN = {
  A: 0, B: 1, X: 2, Y: 3,
  LB: 4, RB: 5, LT: 6, RT: 7,
  SELECT: 8, START: 9,
  L3: 10, R3: 11,
  UP: 12, DOWN: 13, LEFT: 14, RIGHT: 15,
}

const DEADZONE = 0.45
const REPEAT_MS = 300

function snapDir(ax, ay) {
  // 8-way snap from stick vector.
  const angle = Math.atan2(ay, ax) // screen coords: +y is down
  const oct = Math.round(angle / (Math.PI / 4)) // -4..4
  const dirs = ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right']
  return dirs[((oct % 8) + 8) % 8]
}

function dpadDir(up, down, left, right) {
  if (up && left) return 'up-left'
  if (up && right) return 'up-right'
  if (down && left) return 'down-left'
  if (down && right) return 'down-right'
  if (up) return 'up'
  if (down) return 'down'
  if (left) return 'left'
  if (right) return 'right'
  return null
}

/**
 * Poll the first connected gamepad.
 * handlers: { onButton(i), onDirection(dir|null), onConnect(pad), onDisconnect() }
 */
export function useGamepad(handlers = {}) {
  const connected = ref(false)
  const padName = ref('')
  let raf = null
  let prev = []
  let lastDir = null
  let lastDirAt = 0
  let padIndex = null

  function poll() {
    const pads = navigator.getGamepads ? navigator.getGamepads() : []
    let pad = null
    for (const p of pads) {
      if (p && p.connected) { pad = p; break }
    }
    const now = performance.now()

    if (!pad) {
      if (connected.value) {
        connected.value = false
        padName.value = ''
        handlers.onDisconnect && handlers.onDisconnect()
      }
      prev = []
      lastDir = null
      padIndex = null
      raf = requestAnimationFrame(poll)
      return
    }

    if (!connected.value || padIndex !== pad.index) {
      connected.value = true
      padIndex = pad.index
      padName.value = pad.id
      handlers.onConnect && handlers.onConnect(pad)
      prev = pad.buttons.map(() => false)
      lastDir = null
    }

    // Button edges.
    pad.buttons.forEach((b, i) => {
      const pressed = !!b.pressed
      if (pressed && !prev[i]) handlers.onButton && handlers.onButton(i)
      prev[i] = pressed
    })

    // Direction: stick first, then d-pad.
    let dir = null
    const ax = pad.axes[0] || 0
    const ay = pad.axes[1] || 0
    if (Math.hypot(ax, ay) > DEADZONE) {
      dir = snapDir(ax, ay)
    } else {
      const b = pad.buttons
      dir = dpadDir(b[BTN.UP]?.pressed, b[BTN.DOWN]?.pressed,
                    b[BTN.LEFT]?.pressed, b[BTN.RIGHT]?.pressed)
    }

    if (dir !== lastDir) {
      lastDir = dir
      lastDirAt = now
      if (dir) handlers.onDirection && handlers.onDirection(dir)
    } else if (dir && now - lastDirAt > REPEAT_MS) {
      lastDirAt = now
      handlers.onDirection && handlers.onDirection(dir)
    }

    raf = requestAnimationFrame(poll)
  }

  raf = requestAnimationFrame(poll)
  onBeforeUnmount(() => raf && cancelAnimationFrame(raf))

  return { connected, padName }
}

/** Dual-rumble pulse on whichever pads support it. */
export function pulse(strong = 0.6, weak = 0.4, ms = 120) {
  const pads = navigator.getGamepads ? navigator.getGamepads() : []
  for (const p of pads) {
    const act = p && p.vibrationActuator
    if (act && act.playEffect) {
      try {
        act.playEffect('dual-rumble', {
          duration: ms, strongMagnitude: strong, weakMagnitude: weak,
        }).catch(() => {})
      } catch { /* ignore */ }
    }
  }
}