<template>
  <div class="combat">
    <div class="combat-head">
      <span class="combat-title">⚔ Battle — turn {{ combat.turn }}</span>
      <span v-if="combat.defending" class="chip">🛡 defending</span>
    </div>

    <!-- monsters -->
    <div class="monsters">
      <button
        v-for="m in combat.monsters" :key="m.n"
        class="monster"
        :class="{ target: target === m.n, boss: m.is_boss }"
        :title="target === m.n ? 'Tap again to attack' : 'Tap to target'"
        @click="onMonsterTap(m.n)"
      >
        <div class="m-name">{{ m.is_boss ? '👑 ' : '' }}{{ m.name }}</div>
        <div class="bar"><div class="fill" :style="{ width: hpPct(m) }"></div></div>
        <div class="m-hp">{{ m.hp }}/{{ m.max_hp }}</div>
        <div v-if="m.status.length" class="m-status">
          <span v-for="(s, i) in m.status" :key="i" class="chip">{{ s }}</span>
        </div>
      </button>
    </div>

    <!-- actions -->
    <div class="actions">
      <button class="btn btn-primary btn-small" :disabled="busy" @click="attack">
        ⚔ Attack <kbd>A</kbd>
      </button>
      <button class="btn btn-small" :disabled="busy || !spells.length" @click="cast">
        ✦ Cast: {{ currentSpell ? currentSpell.name : '—' }} <kbd>X</kbd>
      </button>
      <button class="btn btn-small" :disabled="busy" @click="defend">
        🛡 Defend <kbd>B</kbd>
      </button>
      <button class="btn btn-small" :disabled="busy" @click="$emit('openPack')">
        🎒 Use item <kbd>Y</kbd>
      </button>
      <button class="btn btn-ghost btn-small" :disabled="busy" @click="flee">
        🏃 Flee <kbd>Start</kbd>
      </button>
    </div>

    <!-- spell picker -->
    <div v-if="spells.length" class="spell-row">
      <button
        v-for="(s, i) in spells" :key="s.id"
        class="btn btn-tiny spell"
        :class="{ sel: i === spellIdx }"
        :disabled="busy || s.cost > player.mana"
        @click="spellIdx = i; cast()"
      >
        {{ s.name }} <span class="muted">{{ s.cost }}mp</span>
      </button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'CombatPanel',
  props: {
    combat: { type: Object, required: true },
    player: { type: Object, required: true },
    busy: { type: Boolean, default: false },
  },
  emits: ['act', 'openPack'],
  data() {
    return { target: null, spellIdx: 0 }
  },
  computed: {
    spells() { return this.player.spells || [] },
    currentSpell() { return this.spells[this.spellIdx] || null },
  },
  watch: {
    'combat.monsters.length': {
      handler() {
        // keep target valid
        const ns = this.combat.monsters.map((m) => m.n)
        if (!ns.includes(this.target)) this.target = ns[0] || null
      },
      immediate: true,
    },
  },
  methods: {
    hpPct(m) { return `${Math.max(0, (m.hp / m.max_hp) * 100)}%` },
    onMonsterTap(n) {
      // First tap targets, second tap on the same monster attacks.
      if (this.target === n) this.attack()
      else this.target = n
    },
    attack() { this.$emit('act', { type: 'attack', n: this.target }) },
    cast() {
      const s = this.currentSpell
      if (!s) return
      this.$emit('act', { type: 'cast', spell: s.id, n: this.target })
    },
    defend() { this.$emit('act', { type: 'defend' }) },
    flee() { this.$emit('act', { type: 'flee' }) },
    cycleTarget(d) {
      const ns = this.combat.monsters.map((m) => m.n)
      if (!ns.length) return
      let i = ns.indexOf(this.target)
      i = (i + d + ns.length) % ns.length
      this.target = ns[i]
    },
    cycleSpell(d) {
      if (!this.spells.length) return
      this.spellIdx = (this.spellIdx + d + this.spells.length) % this.spells.length
    },
  },
}
</script>

<style scoped>
.combat {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 12px 14px;
  border-top: 1px solid rgba(211, 51, 51, 0.35);
  background: rgba(40, 10, 10, 0.25);
}
.combat-head { display: flex; align-items: center; gap: 10px; }
.combat-title { font-weight: 700; color: #e06458; font-size: 14px; }
.monsters { display: flex; gap: 10px; flex-wrap: wrap; }
.monster {
  flex: 1;
  min-width: 140px;
  text-align: left;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(244, 237, 226, 0.15);
  border-radius: 10px;
  padding: 8px 10px;
  color: #f4ede2;
  cursor: pointer;
  transition: border-color 0.15s;
}
.monster.target { border-color: #e2531b; box-shadow: 0 0 0 2px rgba(226, 83, 27, 0.25); }
.monster.boss { border-color: rgba(255, 210, 122, 0.5); }
.m-name { font-size: 13px; font-weight: 600; margin-bottom: 4px; }
.bar { height: 7px; background: rgba(255, 255, 255, 0.08); border-radius: 4px; overflow: hidden; }
.fill { height: 100%; background: linear-gradient(90deg, #8a2f2f, #d33); transition: width 0.3s; }
.m-hp { font-size: 11px; color: #9a8d7d; margin-top: 3px; }
.m-status { margin-top: 4px; display: flex; gap: 4px; }
.actions { display: flex; gap: 8px; flex-wrap: wrap; }
kbd {
  font-size: 10px;
  background: rgba(0, 0, 0, 0.35);
  border-radius: 4px;
  padding: 1px 5px;
  margin-left: 4px;
  color: #9a8d7d;
}
.spell-row { display: flex; gap: 6px; flex-wrap: wrap; }
.spell.sel { border-color: #5a8fd6; color: #9cc2ef; }
</style>