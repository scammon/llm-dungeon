<template>
  <div class="hud">
    <div class="bars">
      <div class="bar-row">
        <span class="bar-label">HP</span>
        <div class="bar"><div class="fill hp" :style="{ width: pct(p.hp, p.max_hp) }"></div></div>
        <span class="bar-num">{{ p.hp }}/{{ p.max_hp }}</span>
      </div>
      <div class="bar-row">
        <span class="bar-label">MP</span>
        <div class="bar"><div class="fill mp" :style="{ width: pct(p.mana, p.max_mana) }"></div></div>
        <span class="bar-num">{{ p.mana }}/{{ p.max_mana }}</span>
      </div>
    </div>
    <div class="stats">
      <span title="gold">🪙 {{ p.gold }}</span>
      <span title="attack">⚔ {{ p.atk }}</span>
      <span title="defense">🛡 {{ p.def }}</span>
      <span title="spell power">✦ {{ p.sp }}</span>
      <span v-if="p.shield" title="shield">◈ {{ p.shield }}</span>
      <span v-if="p.essence_run" title="run essence">⬡ {{ p.essence_run }}</span>
    </div>
    <div v-if="p.status && p.status.length" class="statuses">
      <span v-for="(s, i) in p.status" :key="i" class="chip" :class="'st-' + s.kind">
        {{ s.kind }} {{ s.turns }}
      </span>
    </div>
  </div>
</template>

<script>
export default {
  name: 'PlayerHud',
  props: { player: { type: Object, required: true } },
  methods: {
    pct(v, max) { return max ? `${Math.max(0, Math.min(100, (v / max) * 100))}%` : '0%' },
  },
}
</script>

<style scoped>
.hud {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 10px 14px;
  border-bottom: 1px solid rgba(226, 83, 27, 0.15);
}
.bar-row { display: flex; align-items: center; gap: 8px; }
.bar-label { width: 26px; font-size: 11px; font-weight: 700; color: #9a8d7d; }
.bar {
  flex: 1;
  height: 10px;
  background: rgba(255, 255, 255, 0.07);
  border-radius: 5px;
  overflow: hidden;
}
.fill { height: 100%; border-radius: 5px; transition: width 0.3s ease; }
.fill.hp { background: linear-gradient(90deg, #b83a10, #e2531b); }
.fill.mp { background: linear-gradient(90deg, #2a4d8a, #5a8fd6); }
.bar-num { font-size: 11px; color: #9a8d7d; min-width: 58px; text-align: right; }
.stats { display: flex; gap: 12px; font-size: 13px; color: #cdbfae; flex-wrap: wrap; }
.statuses { display: flex; gap: 6px; flex-wrap: wrap; }
.chip {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.08);
  color: #cdbfae;
}
.st-burn { color: #e06458; }
.st-poison { color: #7dc97d; }
.st-freeze { color: #5a8fd6; }
</style>