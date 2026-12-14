<template>
  <img
    :src="src"
    :alt="alt"
    :width="size"
    :style="{ height: Math.round(size * 1.05) + 'px' }"
    class="sprite-img"
    draggable="false"
    @error="onError"
  />
</template>

<script>
import { spriteUrl } from '../helpers'

export default {
  name: 'SpriteImg',
  props: {
    file: { type: String, required: true },
    alt: { type: String, default: 'sprite' },
    size: { type: Number, default: 96 },
  },
  computed: {
    src() { return spriteUrl(this.file) },
  },
  methods: {
    onError(e) {
      // Hide broken sprites instead of showing alt-text boxes.
      e.target.style.visibility = 'hidden'
    },
  },
}
</script>

<style scoped>
.sprite-img {
  image-rendering: auto;
  object-fit: contain;
  user-select: none;
}
</style>