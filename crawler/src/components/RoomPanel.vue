<template>
  <div class="room-panel">
    <p class="scene">{{ room.scene }}</p>

    <!-- monsters (explore screen only shows pre-combat; combat has its own panel) -->
    <div v-if="room.monsters.length" class="row">
      <span class="tag danger">⚔ {{ room.monsters.map(m => m.name).join(', ') }}</span>
    </div>

    <!-- NPCs -->
    <div v-if="room.npcs.length" class="row npcs">
      <button
        v-for="(n, i) in room.npcs" :key="i"
        class="btn btn-small npc-btn"
        :disabled="busy"
        @click="$emit('act', { type: 'talk', npc: n.name })"
      >
        <SpriteImg :file="npcSprite(n.role)" :size="30" />
        💬 {{ n.name }} <span class="muted">({{ n.role }})</span>
        <span v-if="n.discount" class="discount">-{{ n.discount }}%</span>
      </button>
    </div>

    <!-- shop stock -->
    <div v-if="room.stock.length" class="row stock">
      <button
        v-for="s in room.stock" :key="s.n"
        class="btn btn-small"
        :disabled="busy"
        @click="$emit('act', { type: 'buy', n: s.n })"
      >
        🛒 {{ s.name }} <span class="gold">{{ s.value }}g</span>
      </button>
    </div>

    <!-- room actions -->
    <div class="row actions">
      <button v-if="room.has_stairs" class="btn btn-primary btn-small" :disabled="busy"
        @click="$emit('act', { type: 'descend' })">▼ Descend</button>
      <button v-if="room.type === 'camp'" class="btn btn-small" :disabled="busy"
        @click="$emit('act', { type: 'rest' })">🔥 Rest</button>
      <button class="btn btn-small" :disabled="busy"
        @click="$emit('act', { type: 'examine', text: room.label })">👁 Examine</button>
    </div>

    <!-- doors -->
    <div v-if="room.doors.length" class="row doors">
      <span class="muted small">Doors:</span>
      <button
        v-for="d in room.doors" :key="d.n"
        class="btn btn-small door"
        :class="{ discovered: d.discovered }"
        :disabled="busy"
        @click="$emit('move', d)"
      >
        {{ d.discovered ? d.label : '???' }}
      </button>
    </div>

    <!-- freeform -->
    <form class="freeform" @submit.prevent="send">
      <input
        v-model="text"
        type="text"
        placeholder="Do anything… (talk, examine, burn, negotiate)"
        autocomplete="off"
        :disabled="busy"
      />
      <button type="submit" class="btn btn-primary btn-small" :disabled="busy || !text.trim()">➤</button>
    </form>
  </div>
</template>

<script>
import SpriteImg from './SpriteImg.vue'
import { npcSprite } from '../helpers'

export default {
  name: 'RoomPanel',
  components: { SpriteImg },
  props: {
    room: { type: Object, required: true },
    busy: { type: Boolean, default: false },
  },
  emits: ['act', 'move'],
  data() { return { text: '' } },
  methods: { npcSprite },
  methods: {
    send() {
      const t = this.text.trim()
      if (!t) return
      this.text = ''
      this.$emit('act', { type: 'freeform', text: t })
    },
  },
}
</script>

<style scoped>
.room-panel {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 12px 14px;
  border-top: 1px solid rgba(226, 83, 27, 0.15);
}
.scene {
  font-size: 14px;
  color: #d8cbb8;
  line-height: 1.5;
  font-style: italic;
}
.row { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
.npc-btn { display: inline-flex; align-items: center; gap: 6px; }
.tag {
  font-size: 13px;
  padding: 3px 10px;
  border-radius: 10px;
}
.tag.danger { background: rgba(211, 51, 51, 0.15); color: #e06458; }
.gold { color: #e8c34a; }
.discount { color: #7dc97d; font-size: 11px; }
.doors .door:not(.discovered) { opacity: 0.5; }
.freeform { display: flex; gap: 8px; }
.freeform input {
  flex: 1;
  padding: 9px 12px;
  border-radius: 10px;
  border: 1px solid rgba(226, 83, 27, 0.3);
  background: rgba(18, 12, 16, 0.7);
  color: #f4ede2;
  font-size: 14px;
  outline: none;
}
.freeform input:focus { border-color: #e2531b; }
</style>