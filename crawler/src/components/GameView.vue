<template>
  <div class="game">
    <header class="game-head">
      <button class="btn btn-ghost btn-tiny" @click="quit">← Camp</button>
      <span class="brand-mark">⚔</span>
      <span class="brand-name">Emberdeep</span>
      <span v-if="snap && snap.screen !== 'hub'" class="depth">Depth {{ snap.room ? snap.room.depth : '?' }}</span>
      <span class="spacer"></span>
      <span v-if="pad.connected" class="pad-badge" :title="pad.padName.value">🎮 connected</span>
      <span v-else class="pad-badge off">🎮 press a button to pair</span>
      <button class="btn btn-ghost btn-tiny" @click="helpOpen = !helpOpen">?</button>
    </header>

    <div v-if="helpOpen" class="help">
      <div class="help-col">
        <h4>Gamepad</h4>
        <p><b>Stick / D-pad</b> — move &amp; aim (explore) · target (combat)</p>
        <p><b>A</b> — enter room / attack / begin</p>
        <p><b>B</b> — cancel / defend</p>
        <p><b>X</b> — examine / cast spell</p>
        <p><b>Y</b> — talk / open pack</p>
        <p><b>LB / RB</b> — cycle doors / targets</p>
        <p><b>LT / RT</b> — cycle spells</p>
        <p><b>Start</b> — flee (combat) · pack (explore)</p>
      </div>
      <div class="help-col">
        <h4>Touch / mouse</h4>
        <p><b>Tap room / ? stub</b> — move there</p>
        <p><b>Tap NPC dot</b> — talk · <b>monster dot</b> — attack/examine</p>
        <p><b>Tap tablet/tome dot</b> — examine</p>
        <p><b>Tap monster card</b> — target, tap again — attack</p>
      </div>
      <div class="help-col">
        <h4>Keyboard</h4>
        <p><b>Arrows / WASD</b> — move &amp; aim / target</p>
        <p><b>Enter / Z</b> — confirm / attack</p>
        <p><b>Esc / X</b> — cancel / defend</p>
        <p><b>Space</b> — examine / cast</p>
        <p><b>T</b> — talk · <b>I</b> — pack</p>
        <p>Type in the text box for freeform actions.</p>
      </div>
    </div>

    <!-- HUB -->
    <main v-if="snap && snap.screen === 'hub'" class="hub-main">
      <HubPanel :meta="snap.meta" :busy="busy" @act="act" />
    </main>

    <!-- END (dead / victory) -->
    <main v-else-if="snap && (snap.screen === 'dead' || snap.screen === 'victory')" class="end-main">
      <h1 class="end-title" :class="snap.screen">
        {{ snap.screen === 'dead' ? '💀 You fell in the Deep' : '👑 The Deep is conquered' }}
      </h1>
      <FeedPanel :feed="snap.feed" :stream-text="streamText" />
      <button class="btn btn-primary" @click="act({ type: 'look' })">Return to camp <kbd>A</kbd></button>
    </main>

    <!-- PLAY (explore / combat) -->
    <main v-else-if="snap && snap.player" class="play">
      <div class="play-grid">
        <section class="col-left">
          <PlayerHud :player="snap.player" />
          <DungeonCanvas
            v-if="snap.map"
            :map="snap.map"
            :room="snap.room"
            :highlight="highlight"
            :gamepad-on="pad.connected.value"
            @select="moveToRoom"
            @move-door="moveDoorN"
            @interact="onInteract"
          />
          <RoomScene
            v-if="snap.room && !snap.combat"
            :room="snap.room"
            :busy="busy"
            @talk="n => act({ type: 'talk', npc: n.name })"
            @examine="m => act({ type: 'examine', text: m.name })"
          />
          <CombatPanel
            v-if="snap.combat"
            ref="combat"
            :combat="snap.combat"
            :player="snap.player"
            :busy="busy"
            @act="act"
            @open-pack="packOpen = !packOpen"
          />
          <RoomPanel
            v-else-if="snap.room"
            :room="snap.room"
            :busy="busy"
            @act="act"
            @move="moveByDoor"
          />
          <PackPanel
            v-if="packOpen && snap.player"
            :player="snap.player"
            :busy="busy"
            @act="act"
            @close="packOpen = false"
          />
        </section>
        <aside class="col-right">
          <FeedPanel :feed="snap.feed" :stream-text="streamText" />
        </aside>
      </div>
    </main>

    <!-- LOADING / ERROR -->
    <main v-else class="loading-main">
      <p v-if="error" class="err">{{ error }}</p>
      <p v-else class="muted">Descending…</p>
    </main>

    <p v-if="error" class="error-bar">{{ error }}</p>
  </div>
</template>

<script>
import { ref, watch, computed, onMounted, onBeforeUnmount } from 'vue'
import HubPanel from './HubPanel.vue'
import DungeonCanvas from './DungeonCanvas.vue'
import RoomScene from './RoomScene.vue'
import RoomPanel from './RoomPanel.vue'
import CombatPanel from './CombatPanel.vue'
import PackPanel from './PackPanel.vue'
import FeedPanel from './FeedPanel.vue'
import PlayerHud from './PlayerHud.vue'
import { useGamepad, pulse, BTN } from '../composables/useGamepad'
import { layout, doorStubs } from '../layout'

const DIR_VEC = {
  right: [1, 0],
  'down-right': [0.7, 0.7],
  down: [0, 1],
  'down-left': [-0.7, 0.7],
  left: [-1, 0],
  'up-left': [-0.7, -0.7],
  up: [0, -1],
  'up-right': [0.7, -0.7],
}

export default {
  name: 'GameView',
  components: { HubPanel, DungeonCanvas, RoomScene, RoomPanel, CombatPanel, PackPanel, FeedPanel, PlayerHud },
  props: {
    game: { type: Object, required: true },
  },
  emits: ['quit'],
  setup(props) {
    const { snap, busy, streamText, error, act, quit } = props.game
    const highlight = ref(null)
    const packOpen = ref(false)
    const helpOpen = ref(false)
    const combat = ref(null)
    let msgSent = false

    const pad = useGamepad({
      onButton: handleButton,
      onDirection: handleDirection,
    })

    // --- controller routing ------------------------------------------------
    function handleButton(btn) {
      if (busy.value) return
      const screen = snap.value && snap.value.screen

      if (screen === 'hub') {
        if (btn === BTN.A) act({ type: 'hub_begin' })
        return
      }
      if (screen === 'dead' || screen === 'victory') {
        if (btn === BTN.A) act({ type: 'look' })
        return
      }
      if (!snap.value || !snap.value.player) return

      if (screen === 'combat') {
        switch (btn) {
          case BTN.A: combat.value && combat.value.attack(); break
          case BTN.B: act({ type: 'defend' }); break
          case BTN.X: combat.value && combat.value.cast(); break
          case BTN.Y: packOpen.value = !packOpen.value; break
          case BTN.LB: combat.value && combat.value.cycleTarget(-1); break
          case BTN.RB: combat.value && combat.value.cycleTarget(1); break
          case BTN.LT: combat.value && combat.value.cycleSpell(-1); break
          case BTN.RT: combat.value && combat.value.cycleSpell(1); break
          case BTN.START: act({ type: 'flee' }); break
        }
        return
      }

      // explore
      switch (btn) {
        case BTN.A: {
          const h = highlight.value
          if (!h) break
          if (h.kind === 'room') moveToRoom(h.id)
          else act({ type: 'move', n: h.n })
          break
        }
        case BTN.B:
          if (packOpen.value) packOpen.value = false
          else highlight.value = null
          break
        case BTN.X:
          if (snap.value.room) act({ type: 'examine', text: snap.value.room.label })
          break
        case BTN.Y: {
          const npc = snap.value.room && snap.value.room.npcs[0]
          if (npc) act({ type: 'talk', npc: npc.name })
          else packOpen.value = !packOpen.value
          break
        }
        case BTN.LB: cycleHighlight(-1); break
        case BTN.RB: cycleHighlight(1); break
        case BTN.START: packOpen.value = !packOpen.value; break
      }
    }

    /** All movable targets from the current room: discovered rooms + door stubs. */
    function candidates() {
      const s = snap.value
      if (!s || !s.map || !s.room) return []
      const pos = layout(s.map.rooms, s.map.start)
      const cur = s.map.rooms.find((r) => r.is_current)
      const out = []
      if (cur) {
        const from = pos.get(cur.id)
        for (const cid of cur.connections) {
          const p = pos.get(cid)
          if (p && from) out.push({ kind: 'room', id: cid, x: p.x, y: p.y })
        }
      }
      for (const st of doorStubs(s.map, s.room, pos)) {
        out.push({ kind: 'door', n: st.n, x: st.x, y: st.y })
      }
      return out
    }

    function handleDirection(dir) {
      if (busy.value) return
      const screen = snap.value && snap.value.screen
      if (screen === 'combat') {
        if (dir === 'left') combat.value && combat.value.cycleTarget(-1)
        else if (dir === 'right') combat.value && combat.value.cycleTarget(1)
        return
      }
      if (screen !== 'explore') return
      const v = DIR_VEC[dir]
      if (!v) return
      const s = snap.value
      const pos = layout(s.map.rooms, s.map.start)
      const cur = s.map.rooms.find((r) => r.is_current)
      if (!cur || !pos.has(cur.id)) return
      const from = pos.get(cur.id)
      let best = null
      let bestDot = 0.35
      for (const c of candidates()) {
        const dx = c.x - from.x
        const dy = c.y - from.y
        const len = Math.hypot(dx, dy) || 1
        const dot = (dx / len) * v[0] + (dy / len) * v[1]
        if (dot > bestDot) {
          bestDot = dot
          best = c
        }
      }
      highlight.value = best ? { kind: best.kind, id: best.id, n: best.n } : null
    }

    // --- actions -----------------------------------------------------------
    function moveToRoom(roomId) {
      highlight.value = null
      act({ type: 'move_room', room: roomId })
    }

    function moveByDoor(door) {
      act({ type: 'move', n: door.n })
    }

    function moveDoorN(n) {
      highlight.value = null
      act({ type: 'move', n })
    }

    /** Tap/click on a room entity: NPC → talk, monster → attack (combat) or
     * examine, item/tome/tablet → examine. */
    function onInteract(payload) {
      if (busy.value) return
      const s = snap.value
      if (!s) return
      if (s.screen === 'combat') {
        if (payload.kind === 'monster' && combat.value) {
          const m = s.combat.monsters.find((m) => m.name === payload.name)
          if (m) {
            combat.value.target = m.n
            combat.value.attack()
          }
        }
        return
      }
      if (s.screen !== 'explore') return
      switch (payload.kind) {
        case 'npc':
          act({ type: 'talk', npc: payload.name })
          break
        case 'monster':
          act({ type: 'examine', text: payload.name })
          break
        case 'item':
          act({ type: 'examine', text: 'the items on the ground' })
          break
        case 'tome':
          act({ type: 'examine', text: 'the spell tome' })
          break
        case 'lore':
          act({ type: 'examine', text: 'the inscribed tablet' })
          break
      }
    }

    function cycleHighlight(d) {
      const cands = candidates()
      if (!cands.length) return
      const h = highlight.value
      let i = -1
      if (h) {
        i = cands.findIndex((c) =>
          h.kind === 'room' ? c.kind === 'room' && c.id === h.id
                            : c.kind === 'door' && c.n === h.n)
      }
      i = (i + d + cands.length + 1) % cands.length
      const c = cands[i]
      highlight.value = { kind: c.kind, id: c.id, n: c.n }
    }

    // --- keyboard mirror ---------------------------------------------------
    const KEY_DIR = {
      ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right',
      w: 'up', s: 'down', a: 'left', d: 'right',
      W: 'up', S: 'down', A: 'left', D: 'right',
    }
    function onKey(e) {
      if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA')) return
      if (busy.value) return
      if (KEY_DIR[e.key]) { handleDirection(KEY_DIR[e.key]); e.preventDefault(); return }
      switch (e.key) {
        case 'Enter': case 'z': case 'Z': handleButton(BTN.A); break
        case 'Escape': case 'x': case 'X': handleButton(BTN.B); break
        case ' ': handleButton(BTN.X); e.preventDefault(); break
        case 't': case 'T': handleButton(BTN.Y); break
        case 'i': case 'I': packOpen.value = !packOpen.value; break
      }
    }
    onMounted(() => window.addEventListener('keydown', onKey))
    onBeforeUnmount(() => window.removeEventListener('keydown', onKey))

    // --- feedback ----------------------------------------------------------
    let lastHp = null
    watch(() => snap.value && snap.value.player && snap.value.player.hp, (hp) => {
      if (lastHp !== null && hp !== null && hp < lastHp) pulse(0.8, 0.5, 180)
      lastHp = hp
    })
    watch(() => snap.value && snap.value.combat && snap.value.combat.monsters.length, (n, old) => {
      if (old && n !== null && n < old) pulse(0.4, 0.7, 120)
    })
    watch(() => snap.value && snap.value.map && snap.value.map.current, () => {
      highlight.value = null
    })

    // Landing-page prompt: send once as a freeform action when a run starts.
    watch(() => snap.value && snap.value.screen, (screen) => {
      if (msgSent || screen !== 'explore') return
      const m = window.location.hash.match(/msg=([^&]+)/)
      if (m) {
        msgSent = true
        act({ type: 'freeform', text: decodeURIComponent(m[1]) })
      }
    }, { immediate: true })

    return {
      snap, busy, streamText, error, act, quit,
      highlight, packOpen, helpOpen, combat, pad,
      moveToRoom, moveByDoor, moveDoorN, onInteract,
    }
  },
}
</script>

<style scoped>
.game {
  display: flex;
  flex-direction: column;
  height: 100vh;
  color: #f4ede2;
}
.game-head {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 16px;
  border-bottom: 1px solid rgba(226, 83, 27, 0.2);
  background: rgba(12, 10, 15, 0.9);
}
.brand-mark { color: #e2531b; font-size: 18px; }
.brand-name { font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; font-size: 14px; }
.depth { color: #9a8d7d; font-size: 13px; }
.spacer { flex: 1; }
.pad-badge { font-size: 12px; color: #7dc97d; }
.pad-badge.off { color: #7c6d5f; }
.help {
  display: flex;
  gap: 30px;
  flex-wrap: wrap;
  padding: 14px 20px;
  background: rgba(226, 83, 27, 0.06);
  border-bottom: 1px solid rgba(226, 83, 27, 0.15);
  font-size: 13px;
}
.help-col h4 { color: #e2531b; margin-bottom: 6px; }
.help-col p { color: #b7a897; margin: 3px 0; }
.help b { color: #f4ede2; }

.hub-main { flex: 1; overflow-y: auto; }
.end-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 30px;
  align-items: center;
  overflow: hidden;
}
.end-title { font-size: 2rem; }
.end-title.dead { color: #b03030; }
.end-title.victory { color: #ffd27a; }
.end-main :deep(.feed) { max-width: 720px; width: 100%; border: 1px solid rgba(226, 83, 27, 0.15); border-radius: 12px; }

.play { flex: 1; min-height: 0; }
.play-grid {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  height: 100%;
  min-height: 0;
}
.col-left {
  display: flex;
  flex-direction: column;
  min-height: 0;
  overflow-y: auto;
  border-right: 1px solid rgba(226, 83, 27, 0.15);
}
.col-right { display: flex; flex-direction: column; min-height: 0; }
.loading-main { flex: 1; display: flex; align-items: center; justify-content: center; }
.err { color: #e06458; }
.error-bar {
  position: fixed;
  bottom: 12px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(176, 48, 48, 0.9);
  color: #fff;
  padding: 8px 16px;
  border-radius: 10px;
  font-size: 13px;
  z-index: 50;
}
kbd {
  font-size: 10px;
  background: rgba(0, 0, 0, 0.35);
  border-radius: 4px;
  padding: 1px 5px;
  margin-left: 4px;
  color: #9a8d7d;
}
@media (max-width: 900px) {
  .play-grid { grid-template-columns: 1fr; grid-template-rows: 1fr auto; }
  .col-right { max-height: 30vh; }
}
</style>