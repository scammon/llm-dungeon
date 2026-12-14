<template>
  <div class="pack">
    <div class="pack-head">
      <span class="pack-title">🎒 Pack</span>
      <button class="btn btn-ghost btn-tiny" @click="$emit('close')">✕</button>
    </div>

    <div class="equip">
      <div v-for="(it, slot) in player.equipment" :key="slot" class="equip-slot">
        <span class="slot-name">{{ slot }}</span>
        <button
          v-if="it" class="btn btn-tiny"
          :disabled="busy"
          @click="$emit('act', { type: 'unequip', slot })"
        >{{ it.name }} ✕</button>
        <span v-else class="muted">—</span>
      </div>
    </div>

    <div v-if="!player.inventory.length" class="muted small empty">Pack is empty.</div>
    <div v-for="it in player.inventory" :key="it.n" class="inv-item">
      <div class="inv-info">
        <span class="inv-name" :class="'r-' + it.rarity">{{ it.n }}. {{ it.name }}</span>
        <span class="muted small">
          {{ it.rarity }}
          <template v-if="it.stats"> · {{ statStr(it.stats) }}</template>
          <template v-if="it.effect"> · {{ it.effect }}</template>
          <template v-if="it.value"> · {{ it.value }}g</template>
        </span>
      </div>
      <div class="inv-actions">
        <button class="btn btn-tiny" :disabled="busy"
          @click="$emit('act', { type: 'use', n: it.n })">Use</button>
        <button v-if="it.slot !== 'consumable'" class="btn btn-tiny" :disabled="busy"
          @click="$emit('act', { type: 'equip', arg: it.n })">Equip</button>
        <button class="btn btn-tiny danger" :disabled="busy"
          @click="$emit('act', { type: 'drop', arg: it.n })">Drop</button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'PackPanel',
  props: {
    player: { type: Object, required: true },
    busy: { type: Boolean, default: false },
  },
  emits: ['act', 'close'],
  methods: {
    statStr(stats) {
      return Object.entries(stats).map(([k, v]) => `${k}+${v}`).join(' ')
    },
  },
}
</script>

<style scoped>
.pack {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 12px 14px;
  border-top: 1px solid rgba(226, 83, 27, 0.2);
  background: rgba(14, 10, 14, 0.85);
  max-height: 300px;
  overflow-y: auto;
}
.pack-head { display: flex; justify-content: space-between; align-items: center; }
.pack-title { font-weight: 700; font-size: 14px; }
.equip { display: flex; gap: 8px; flex-wrap: wrap; }
.equip-slot {
  display: flex; align-items: center; gap: 6px;
  font-size: 12px;
  background: rgba(255, 255, 255, 0.04);
  border-radius: 8px;
  padding: 4px 8px;
}
.slot-name { color: #9a8d7d; text-transform: capitalize; }
.inv-item {
  display: flex; justify-content: space-between; align-items: center; gap: 8px;
  padding: 6px 8px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.03);
}
.inv-info { display: flex; flex-direction: column; }
.inv-name { font-size: 13px; }
.r-common { color: #cdbfae; }
.r-uncommon { color: #7dc97d; }
.r-rare { color: #5a8fd6; }
.r-epic { color: #a06bd6; }
.r-legendary { color: #e8c34a; }
.inv-actions { display: flex; gap: 4px; }
.empty { padding: 8px 0; }
</style>