<template>
  <div class="room-scene" :style="bgStyle">
    <div class="scene-vignette"></div>

    <!-- entities standing in the room -->
    <div class="scene-entities">
      <button
        v-for="(n, i) in room.npcs" :key="'n' + i"
        class="entity npc"
        :title="`Talk to ${n.name}`"
        :disabled="busy"
        @click="$emit('talk', n)"
      >
        <SpriteImg :file="npcSprite(n.role)" :size="84" class="bob" />
        <span class="entity-label">{{ n.name }}</span>
      </button>

      <button
        v-for="(m, i) in room.monsters" :key="'m' + i"
        class="entity monster"
        :class="{ boss: m.is_boss }"
        :title="`Examine the ${m.name}`"
        :disabled="busy"
        @click="$emit('examine', m)"
      >
        <SpriteImg :file="monsterIcon(m.name)" :size="m.is_boss ? 104 : 84" class="bob slow" />
        <span class="entity-label">{{ m.name }}</span>
      </button>

      <div v-if="room.item_count" class="entity static" title="Items on the ground">
        <span class="loot-icon">💰</span>
        <span class="entity-label">{{ room.item_count }} item{{ room.item_count > 1 ? 's' : '' }}</span>
      </div>
      <div v-if="room.tome_count" class="entity static" title="A spell tome">
        <span class="loot-icon">📖</span>
        <span class="entity-label">tome</span>
      </div>
      <div v-if="room.has_lore" class="entity static" title="An inscribed tablet">
        <span class="loot-icon">🪨</span>
        <span class="entity-label">tablet</span>
      </div>
    </div>

    <div class="scene-caption">
      <span class="scene-type">{{ room.label }}</span>
      <span v-if="room.is_exit && room.has_stairs" class="stairs-hint">▼ stairs down</span>
    </div>
  </div>
</template>

<script>
import SpriteImg from './SpriteImg.vue'
import { roomBgUrl, monsterIcon, npcSprite } from '../helpers'

export default {
  name: 'RoomScene',
  components: { SpriteImg },
  props: {
    room: { type: Object, required: true },
    busy: { type: Boolean, default: false },
  },
  emits: ['talk', 'examine'],
  computed: {
    bgStyle() {
      return {
        backgroundImage: `linear-gradient(180deg, rgba(11,9,8,0.25) 0%, rgba(11,9,8,0.55) 70%, rgba(11,9,8,0.9) 100%), url(${roomBgUrl(this.room.type)})`,
      }
    },
  },
  methods: { monsterIcon, npcSprite },
}
</script>

<style scoped>
.room-scene {
  position: relative;
  min-height: 150px;
  background-size: cover;
  background-position: center 30%;
  background-color: #0b0908;
  border-bottom: 1px solid rgba(226, 83, 27, 0.2);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.scene-vignette {
  position: absolute;
  inset: 0;
  background: radial-gradient(ellipse at 50% 120%, transparent 40%, rgba(0, 0, 0, 0.5) 100%);
  pointer-events: none;
}
.scene-entities {
  position: relative;
  display: flex;
  gap: 18px;
  align-items: flex-end;
  justify-content: center;
  flex-wrap: wrap;
  padding: 18px 14px 8px;
  min-height: 110px;
}
.entity {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  background: none;
  border: none;
  cursor: pointer;
  color: #f4ede2;
  padding: 4px;
  border-radius: 10px;
  transition: background 0.15s, transform 0.15s;
}
.entity:hover:not(:disabled) { background: rgba(226, 83, 27, 0.15); transform: translateY(-2px); }
.entity:disabled { cursor: default; opacity: 0.7; }
.entity.static { cursor: default; }
.entity-label {
  font-size: 11px;
  color: #d8cbb8;
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.9);
  max-width: 110px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.entity.monster.boss .entity-label { color: #ffd27a; }
.loot-icon { font-size: 34px; filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.8)); }
.bob { animation: bob 2.6s ease-in-out infinite; }
.bob.slow { animation-duration: 3.4s; }
@keyframes bob {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-5px); }
}
.scene-caption {
  position: relative;
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding: 6px 14px 10px;
}
.scene-type {
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  color: #e2531b;
  font-weight: 700;
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.9);
}
.stairs-hint { font-size: 12px; color: #ffd27a; text-shadow: 0 1px 3px rgba(0, 0, 0, 0.9); }
</style>