<template>
  <div class="save-select">
    <button class="btn btn-ghost btn-tiny back" @click="$emit('back')">← Back</button>
    <h2 class="ss-title">Choose a descent</h2>

    <div v-if="!game.backendUp.value" class="err">
      Backend unreachable. Start it with:
      <code>uvicorn backend.main:app --port 8000</code> (from the llm-dungeon repo)
    </div>

    <div v-if="loading" class="muted">Loading…</div>

    <div class="save-list">
      <div v-for="s in game.saves.value" :key="s.id" class="save-card">
        <button class="save-main" @click="$emit('enter', s.id)">
          <span class="save-name">{{ s.name }}</span>
          <span class="save-meta muted small">
            ⬡ {{ s.essence }} · {{ s.runs }} runs · {{ s.deaths }} deaths · best depth {{ s.best_depth }}
          </span>
        </button>
        <button class="btn btn-ghost btn-tiny danger" @click="confirmDelete(s)">✕</button>
      </div>
      <div v-if="!game.saves.value.length && !loading && game.backendUp.value" class="muted">
        No saves yet. Forge one below.
      </div>
    </div>

    <form class="new-save" @submit.prevent="create">
      <input v-model="name" type="text" placeholder="Name your legend…" maxlength="40" />
      <button type="submit" class="btn btn-primary" :disabled="!name.trim() || creating">
        {{ creating ? '…' : 'Forge save' }}
      </button>
    </form>
    <p v-if="err" class="err">{{ err }}</p>
  </div>
</template>

<script>
export default {
  name: 'SaveSelect',
  props: {
    game: { type: Object, required: true },
  },
  emits: ['enter', 'back'],
  data() {
    return { name: '', creating: false, err: '', loading: false }
  },
  mounted() {
    this.load()
  },
  methods: {
    async load() {
      this.loading = true
      await this.game.refreshSaves()
      this.loading = false
    },
    async create() {
      const n = this.name.trim()
      if (!n) return
      this.creating = true
      this.err = ''
      try {
        const row = await this.game.newSave(n)
        this.name = ''
        this.$emit('enter', row.id)
      } catch (e) {
        this.err = e.message
      } finally {
        this.creating = false
      }
    },
    confirmDelete(s) {
      if (confirm(`Delete "${s.name}"? This cannot be undone.`)) {
        this.game.removeSave(s.id)
      }
    },
  },
}
</script>

<style scoped>
.save-select {
  max-width: 560px;
  margin: 0 auto;
  padding: 30px 20px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}
.back { align-self: flex-start; }
.ss-title { font-size: 1.5rem; color: #f4ede2; }
.save-list { display: flex; flex-direction: column; gap: 10px; }
.save-card {
  display: flex;
  gap: 8px;
  align-items: stretch;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(226, 83, 27, 0.2);
  border-radius: 12px;
  padding: 4px;
}
.save-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
  text-align: left;
  background: none;
  border: none;
  color: #f4ede2;
  padding: 10px 14px;
  cursor: pointer;
  border-radius: 8px;
}
.save-main:hover { background: rgba(226, 83, 27, 0.08); }
.save-name { font-weight: 700; font-size: 16px; }
.new-save { display: flex; gap: 10px; }
.new-save input {
  flex: 1;
  padding: 12px 14px;
  border-radius: 10px;
  border: 1px solid rgba(226, 83, 27, 0.3);
  background: rgba(18, 12, 16, 0.7);
  color: #f4ede2;
  outline: none;
}
.err {
  color: #e06458;
  font-size: 13px;
  background: rgba(211, 51, 51, 0.1);
  border-radius: 8px;
  padding: 10px 12px;
}
.err code { color: #ffd27a; }
</style>