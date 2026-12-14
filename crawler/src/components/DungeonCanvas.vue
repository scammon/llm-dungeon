<template>
  <div class="canvas-wrap">
    <div class="canvas-head">
      <span class="floor-title">Floor {{ map.depth }}</span>
      <span class="muted small">{{ room ? room.label : '' }}</span>
      <span v-if="gamepadOn" class="pad-dot" title="gamepad connected">🎮</span>
    </div>
    <svg
      class="floor-svg"
      :viewBox="viewBox"
      preserveAspectRatio="xMidYMid meet"
    >
      <!-- corridors -->
      <line
        v-for="e in edges" :key="e.key"
        :x1="e.x1" :y1="e.y1" :x2="e.x2" :y2="e.y2"
        class="map-edge"
      />
      <!-- rooms -->
      <g
        v-for="r in map.rooms" :key="r.id"
        :transform="`translate(${pos.get(r.id).x},${pos.get(r.id).y})`"
        class="map-node-wrap"
        :class="{ clickable: isAdjacent(r.id) }"
        @click="onNodeClick(r.id)"
      >
        <rect
          :x="-TW / 2" :y="-TH / 2" :width="TW" :height="TH" rx="8"
          class="map-tile"
          :class="{
            current: r.is_current,
            cleared: r.cleared,
            highlighted: highlight && highlight.kind === 'room' && highlight.id === r.id,
          }"
          :fill="typeColor(r.type)"
        />
        <text class="map-icon" y="1" text-anchor="middle" dominant-baseline="middle">
          {{ typeIcon(r.type) }}
        </text>
        <text v-if="r.is_exit" class="map-badge" :x="TW / 2 - 8" :y="-TH / 2 + 12">▼</text>
        <text v-if="r.is_boss" class="map-badge boss" :x="-TW / 2 + 8" :y="-TH / 2 + 12">💀</text>

        <!-- contents of the current room (tap to interact) -->
        <template v-if="r.is_current && room">
          <g
            v-for="(m, i) in room.monsters" :key="'m' + i"
            class="dot-hit"
            :transform="`translate(${-TW / 2 + 11 + i * 15},${TH / 2 - 9})`"
            @click.stop="$emit('interact', { kind: 'monster', name: m.name })"
          >
            <circle r="10" fill="transparent" />
            <circle r="4.5" class="dot monster" />
          </g>
          <g
            v-for="(n, i) in room.npcs" :key="'n' + i"
            class="dot-hit"
            :transform="`translate(${-TW / 2 + 11 + i * 15},${-TH / 2 + 9})`"
            @click.stop="$emit('interact', { kind: 'npc', name: n.name })"
          >
            <circle r="10" fill="transparent" />
            <circle r="4.5" class="dot npc" />
          </g>
          <g v-if="room.item_count" class="dot-hit"
            :transform="`translate(${TW / 2 - 11},${TH / 2 - 9})`"
            @click.stop="$emit('interact', { kind: 'item' })">
            <circle r="10" fill="transparent" />
            <circle r="4.5" class="dot item" />
          </g>
          <g v-if="room.tome_count" class="dot-hit"
            :transform="`translate(${TW / 2 - 11},${-TH / 2 + 9})`"
            @click.stop="$emit('interact', { kind: 'tome' })">
            <circle r="10" fill="transparent" />
            <circle r="4.5" class="dot tome" />
          </g>
          <g v-if="room.has_lore" class="dot-hit"
            :transform="`translate(0,${TH / 2 - 9})`"
            @click.stop="$emit('interact', { kind: 'lore' })">
            <circle r="10" fill="transparent" />
            <circle r="4.5" class="dot lore" />
          </g>
        </template>
      </g>

      <!-- door stubs (undiscovered exits) -->
      <g
        v-for="st in stubs" :key="'st' + st.n"
        :transform="`translate(${st.x},${st.y})`"
        class="stub-wrap"
        @click="$emit('moveDoor', st.n)"
      >
        <circle
          r="13"
          class="map-stub"
          :class="{ highlighted: highlight && highlight.kind === 'door' && highlight.n === st.n }"
        />
        <text class="stub-icon" y="1" text-anchor="middle" dominant-baseline="middle">?</text>
      </g>

      <!-- player token -->
      <g v-if="playerPos" class="player-token" :transform="`translate(${playerPos.x},${playerPos.y})`">
        <circle r="15" class="player-glow" />
        <circle r="9" class="player-body" />
        <text y="1" text-anchor="middle" dominant-baseline="middle" class="player-face">☻</text>
      </g>
    </svg>
  </div>
</template>

<script>
import { layout, doorStubs } from '../layout'

const TW = 64
const TH = 46

const TYPE_ICON = {
  camp: '🔥', boss: '👑', treasure: '💰', shrine: '✨',
  library: '📚', pit: '🕳', market: '⚖', forge: '⚒',
}
const TYPE_COLOR = {
  camp: '#3f7d4e', boss: '#8a2f2f', treasure: '#a8842c', shrine: '#4e6fa8',
  library: '#5d4e8a', pit: '#5a3a2a', market: '#7a6a3a', forge: '#6a4a3a',
}

export default {
  name: 'DungeonCanvas',
  props: {
    map: { type: Object, required: true },
    room: { type: Object, default: null },
    highlight: { type: String, default: null },
    gamepadOn: { type: Boolean, default: false },
  },
  emits: ['select', 'moveDoor', 'interact'],
  setup() {
    return { TW, TH }
  },
  computed: {
    pos() { return layout(this.map.rooms, this.map.start) },
    edges() {
      const byId = new Map(this.map.rooms.map((r) => [r.id, r]))
      const seen = new Set()
      const out = []
      this.map.rooms.forEach((r) => {
        r.connections.forEach((c) => {
          if (!byId.has(c)) return
          const key = [r.id, c].sort().join('|')
          if (seen.has(key)) return
          seen.add(key)
          const a = this.pos.get(r.id)
          const b = this.pos.get(c)
          out.push({ key, x1: a.x, y1: a.y, x2: b.x, y2: b.y })
        })
      })
      return out
    },
    viewBox() {
      let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity
      this.pos.forEach((p) => {
        minX = Math.min(minX, p.x); minY = Math.min(minY, p.y)
        maxX = Math.max(maxX, p.x); maxY = Math.max(maxY, p.y)
      })
      if (!isFinite(minX)) { minX = minY = 0; maxX = maxY = 0 }
      const PAD = 40
      return `${minX - PAD} ${minY - PAD} ${maxX - minX + PAD * 2} ${maxY - minY + PAD * 2}`
    },
    playerPos() {
      const cur = this.map.rooms.find((r) => r.is_current)
      return cur ? this.pos.get(cur.id) : null
    },
    stubs() {
      return doorStubs(this.map, this.room, this.pos)
    },
  },
  methods: {
    typeIcon(t) { return TYPE_ICON[t] || '◻' },
    typeColor(t) { return TYPE_COLOR[t] || '#3a3a42' },
    isAdjacent(id) {
      const cur = this.map.rooms.find((r) => r.is_current)
      return !!cur && cur.connections.includes(id)
    },
    onNodeClick(id) {
      if (this.isAdjacent(id)) this.$emit('select', id)
    },
  },
}
</script>

<style scoped>
.canvas-wrap {
  display: flex;
  flex-direction: column;
  min-height: 0;
  flex: 1;
}
.canvas-head {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 14px;
  border-bottom: 1px solid rgba(226, 83, 27, 0.15);
}
.floor-title {
  font-weight: 700;
  letter-spacing: 0.06em;
  color: #e2531b;
  text-transform: uppercase;
  font-size: 13px;
}
.pad-dot { margin-left: auto; font-size: 14px; }
.floor-svg {
  flex: 1;
  width: 100%;
  min-height: 260px;
  background:
    radial-gradient(600px 300px at 50% 40%, rgba(226, 83, 27, 0.05), transparent 70%),
    #0b0908;
}
.map-edge {
  stroke: rgba(200, 180, 150, 0.25);
  stroke-width: 3;
  stroke-dasharray: 6 5;
}
.map-tile {
  stroke: rgba(244, 237, 226, 0.25);
  stroke-width: 1.5;
  fill-opacity: 0.75;
  transition: fill-opacity 0.2s;
}
.map-tile.cleared { fill-opacity: 0.35; }
.map-tile.current {
  stroke: #e2531b;
  stroke-width: 2.5;
  fill-opacity: 1;
}
.map-tile.highlighted {
  stroke: #ffd27a;
  stroke-width: 3;
  fill-opacity: 1;
  filter: drop-shadow(0 0 6px rgba(255, 210, 122, 0.7));
}
.map-node-wrap.clickable { cursor: pointer; }
.stub-wrap { cursor: pointer; }
.map-stub {
  fill: rgba(255, 255, 255, 0.04);
  stroke: rgba(200, 180, 150, 0.4);
  stroke-width: 1.5;
  stroke-dasharray: 4 3;
  transition: all 0.15s;
}
.map-stub.highlighted {
  stroke: #ffd27a;
  stroke-width: 2.5;
  stroke-dasharray: none;
  fill: rgba(255, 210, 122, 0.12);
  filter: drop-shadow(0 0 6px rgba(255, 210, 122, 0.7));
}
.stub-icon { font-size: 12px; fill: #9a8d7d; pointer-events: none; }
.map-icon { font-size: 18px; }
.map-badge { font-size: 11px; fill: #ffd27a; }
.map-badge.boss { fill: #ff6b5e; }
.dot { stroke: #0b0908; stroke-width: 1; }
.dot-hit { cursor: pointer; }
.dot-hit:hover .dot,
.dot-hit:active .dot {
  stroke: #ffd27a;
  stroke-width: 2;
  filter: drop-shadow(0 0 4px rgba(255, 210, 122, 0.8));
}
.dot.monster { fill: #d33; }
.dot.npc { fill: #5dbb63; }
.dot.item { fill: #e8c34a; }
.dot.tome { fill: #5a8fd6; }
.dot.lore { fill: #a06bd6; }
.player-token {
  transition: transform 0.35s cubic-bezier(0.3, 1.2, 0.4, 1);
  pointer-events: none;
}
.player-glow {
  fill: rgba(226, 83, 27, 0.25);
  animation: pulse 2s ease-in-out infinite;
}
.player-body {
  fill: #e2531b;
  stroke: #ffd27a;
  stroke-width: 1.5;
}
.player-face { font-size: 11px; fill: #fff; }
@keyframes pulse {
  0%, 100% { opacity: 0.6; r: 15; }
  50% { opacity: 1; r: 18; }
}
</style>