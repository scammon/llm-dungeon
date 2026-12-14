<template>
  <div class="feed" ref="el">
    <div
      v-for="(f, i) in feed" :key="i"
      class="feed-item" :class="'kind-' + f.kind"
    >{{ f.text }}</div>
    <div v-if="streamText" class="feed-item kind-narration streaming">{{ streamText }}▌</div>
  </div>
</template>

<script>
export default {
  name: 'FeedPanel',
  props: {
    feed: { type: Array, default: () => [] },
    streamText: { type: String, default: '' },
  },
  watch: {
    feed: { handler: 'scrollDown', deep: true },
    streamText: 'scrollDown',
  },
  mounted() { this.scrollDown() },
  methods: {
    scrollDown() {
      this.$nextTick(() => {
        const el = this.$refs.el
        if (el) el.scrollTop = el.scrollHeight
      })
    },
  },
}
</script>

<style scoped>
.feed {
  flex: 1;
  min-height: 120px;
  overflow-y: auto;
  padding: 10px 14px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 14px;
  line-height: 1.45;
  background: rgba(10, 8, 10, 0.6);
  border-top: 1px solid rgba(226, 83, 27, 0.15);
}
.feed-item { color: #c7b9a8; }
.kind-narration { color: #9a8d7d; font-style: italic; }
.kind-npc { color: #e8c34a; }
.kind-combat { color: #e06458; }
.kind-loot { color: #7dc97d; }
.kind-system { color: #7c6d5f; font-size: 13px; }
.kind-death { color: #b03030; font-weight: 600; }
.kind-victory { color: #ffd27a; font-weight: 700; }
.streaming::after { content: '▌'; animation: blink 0.8s step-end infinite; }
@keyframes blink { 50% { opacity: 0; } }
</style>