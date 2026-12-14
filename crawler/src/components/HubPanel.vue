<template>
  <div class="hub">
    <div class="hub-head">
      <h2 class="hub-title">🔥 The Ember Camp</h2>
      <p class="muted">Between descents, the fire remembers you.</p>
    </div>

    <div class="essence-row">
      <span class="essence">⬡ {{ meta.essence }} essence</span>
      <span class="muted small">runs {{ meta.runs }} · deaths {{ meta.deaths }} · best depth {{ meta.best_depth }}</span>
    </div>

    <section class="hub-section">
      <h3>Stat upgrades</h3>
      <div class="upgrades">
        <button
          v-for="u in meta.upgrades" :key="u.stat"
          class="btn btn-small upgrade"
          :disabled="busy || meta.essence < u.cost"
          @click="$emit('act', { type: 'hub_upgrade', stat: u.stat })"
        >
          {{ u.stat.replace('_', ' ') }} <span class="lvl">Lv {{ u.level }}</span>
          <span class="cost">⬡ {{ u.cost }}</span>
        </button>
      </div>
    </section>

    <section class="hub-section">
      <h3>Grimoire ({{ meta.grimoire.length }}/{{ meta.grimoire_capacity }})</h3>
      <div v-if="!meta.grimoire.length" class="muted small">No spells learned yet. Find tomes below.</div>
      <div class="spells">
        <div v-for="s in meta.grimoire" :key="s.id" class="spell-row">
          <span class="spell-name">{{ s.name }} <span class="muted small">T{{ s.tier }} · {{ s.element }}</span></span>
          <span class="muted small">attuned {{ s.attuned }}</span>
          <button
            class="btn btn-tiny"
            :disabled="busy || s.attune_max || meta.essence < s.attune_cost"
            @click="$emit('act', { type: 'hub_attune', spell: s.id })"
          >Attune ⬡ {{ s.attune_cost }}</button>
        </div>
      </div>
      <button
        v-if="!meta.grimoire_max"
        class="btn btn-small"
        :disabled="busy || meta.essence < meta.grimoire_cost"
        @click="$emit('act', { type: 'hub_grimoire' })"
      >Bind new page ⬡ {{ meta.grimoire_cost }}</button>
    </section>

    <section v-if="meta.spare_tomes.length" class="hub-section">
      <h3>Spare tomes</h3>
      <div class="spells">
        <div v-for="t in meta.spare_tomes" :key="t.id" class="spell-row">
          <span class="spell-name">{{ t.name }} <span class="muted small">T{{ t.tier }}</span></span>
          <button class="btn btn-tiny" :disabled="busy"
            @click="$emit('act', { type: 'hub_use_tome', spell: t.id })">Bind</button>
        </div>
      </div>
    </section>

    <section v-if="meta.codex.length" class="hub-section">
      <h3>Codex ({{ meta.codex.length }})</h3>
      <details v-for="c in meta.codex" :key="c.key" class="codex-entry">
        <summary>{{ c.title }}</summary>
        <p>{{ c.text }}</p>
      </details>
    </section>

    <button class="btn btn-primary hub-begin" :disabled="busy" @click="$emit('act', { type: 'hub_begin' })">
      ▼ Begin descent <kbd>A</kbd>
    </button>
  </div>
</template>

<script>
export default {
  name: 'HubPanel',
  props: {
    meta: { type: Object, required: true },
    busy: { type: Boolean, default: false },
  },
  emits: ['act'],
}
</script>

<style scoped>
.hub {
  display: flex;
  flex-direction: column;
  gap: 18px;
  padding: 20px;
  max-width: 720px;
  margin: 0 auto;
  width: 100%;
}
.hub-title { font-size: 1.6rem; color: #e2531b; }
.essence-row { display: flex; align-items: baseline; gap: 14px; }
.essence { font-size: 1.1rem; font-weight: 700; color: #ffd27a; }
.hub-section h3 {
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: #9a8d7d;
  margin-bottom: 8px;
}
.upgrades { display: flex; gap: 8px; flex-wrap: wrap; }
.upgrade { display: flex; gap: 8px; align-items: center; text-transform: capitalize; }
.lvl { color: #9a8d7d; font-size: 11px; }
.cost { color: #ffd27a; font-size: 12px; }
.spells { display: flex; flex-direction: column; gap: 6px; margin-bottom: 8px; }
.spell-row {
  display: flex; align-items: center; gap: 10px;
  background: rgba(255, 255, 255, 0.03);
  border-radius: 8px;
  padding: 6px 10px;
  font-size: 13px;
}
.spell-name { flex: 1; }
.codex-entry { font-size: 13px; margin-bottom: 6px; }
.codex-entry summary { cursor: pointer; color: #cdbfae; }
.codex-entry p { color: #9a8d7d; margin: 6px 0 0 14px; line-height: 1.5; }
.hub-begin { align-self: center; font-size: 18px; padding: 14px 34px; }
</style>