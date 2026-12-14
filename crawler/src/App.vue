<template>
  <div class="app-root">
    <!-- Landing -->
    <Hero v-if="view === 'hero'" @play="goPlay" />

    <!-- Save select -->
    <SaveSelect
      v-else-if="view === 'saves'"
      :game="game"
      @enter="enterSave"
      @back="goHero"
    />

    <!-- Game -->
    <GameView v-else :game="game" @quit="goSaves" />
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import Hero from './components/Hero.vue'
import SaveSelect from './components/SaveSelect.vue'
import GameView from './components/GameView.vue'
import { useGame } from './composables/useGame'

export default {
  name: 'App',
  components: { Hero, SaveSelect, GameView },
  setup() {
    const game = useGame()
    const view = ref('hero')

    function routeFromHash() {
      if (window.location.hash.startsWith('#play')) {
        if (game.saveId.value) {
          view.value = 'game'
          game.enter(game.saveId.value)
        } else {
          view.value = 'saves'
        }
      } else {
        view.value = 'hero'
      }
    }

    function goPlay(msg) {
      window.location.hash = msg
        ? '#play?msg=' + encodeURIComponent(msg)
        : '#play'
      routeFromHash()
    }

    function goHero() {
      window.location.hash = ''
      view.value = 'hero'
    }

    function goSaves() {
      window.location.hash = '#play'
      view.value = 'saves'
    }

    async function enterSave(id) {
      await game.enter(id)
      view.value = 'game'
    }

    onMounted(() => {
      window.addEventListener('hashchange', routeFromHash)
      routeFromHash()
    })

    return { view, game, goPlay, goHero, goSaves, enterSave }
  },
}
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { height: 100%; }
#app { min-height: 100%; }
.app-root {
  min-height: 100vh;
  background:
    radial-gradient(1200px 600px at 50% -10%, #3a1a10 0%, transparent 60%),
    linear-gradient(180deg, #0c0a0f 0%, #140b10 40%, #0b0908 100%);
  color: #f4ede2;
  font-family: 'Inter', system-ui, -apple-system, sans-serif;
}

/* shared buttons */
.btn {
  padding: 10px 18px;
  border-radius: 10px;
  font-size: 14px;
  font-weight: 700;
  border: none;
  cursor: pointer;
  color: #f4ede2;
  background: rgba(255, 255, 255, 0.07);
  transition: transform 0.1s ease, box-shadow 0.2s ease, background 0.2s ease, border-color 0.2s;
}
.btn:active { transform: translateY(1px); }
.btn:disabled { opacity: 0.45; cursor: default; }
.btn-primary {
  background: linear-gradient(180deg, #e2531b, #b83a10);
  color: #fff;
  box-shadow: 0 6px 20px rgba(226, 83, 27, 0.3);
}
.btn-primary:hover:not(:disabled) { box-shadow: 0 8px 26px rgba(226, 83, 27, 0.45); }
.btn-ghost {
  background: transparent;
  border: 1px solid rgba(244, 237, 226, 0.25);
}
.btn-ghost:hover:not(:disabled) { border-color: #e2531b; color: #e2531b; }
.btn-small { padding: 7px 12px; font-size: 13px; border-radius: 8px; }
.btn-tiny { padding: 4px 9px; font-size: 12px; border-radius: 6px; }
.btn.danger { color: #e06458; }

.muted { color: #9a8d7d; }
.small { font-size: 12px; }

/* touch devices: comfortable tap targets */
@media (pointer: coarse) {
  .btn { min-height: 42px; }
  .btn-tiny { min-height: 34px; padding: 6px 12px; }
  .freeform input, .new-save input { min-height: 42px; }
}
</style>