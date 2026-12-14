<template>
  <main class="hero">
    <div class="ember-glow" aria-hidden="true"></div>

    <nav class="nav">
      <div class="brand">
        <span class="brand-mark">⚔</span>
        <span class="brand-name">Emberdeep</span>
      </div>
      <div class="nav-links">
        <a href="#how">How it works</a>
        <a href="#features">Features</a>
        <a class="btn btn-ghost" href="#play">Play now</a>
      </div>
    </nav>

    <section class="hero-copy">
      <p class="eyebrow">An LLM-powered dungeon crawler</p>
      <h1 class="title">
        Every corridor is <span class="accent">unwritten</span>.
      </h1>
      <p class="subtitle">
        Talk to the dark. Fight what answers back. No two runs share the same
        walls, monsters, or fate — the dungeon is generated live by an AI,
        responding to your words, not your button mashing.
      </p>

      <form class="cta" @submit.prevent="enterDungeon">
        <input
          v-model="prompt"
          type="text"
          placeholder="Tell the deep what you seek…"
          autocomplete="off"
        />
        <button type="submit" class="btn btn-primary">Enter the deep</button>
      </form>

      <p class="hint">Free to play · Runs in your browser · No install</p>
    </section>

    <section class="scene" aria-hidden="true">
      <div class="torch left"></div>
      <div class="torch right"></div>
      <div class="vault">
        <span class="vault-gate">▣</span>
      </div>
    </section>

    <section id="how" class="how">
      <h2 class="section-title">Three steps into the dark</h2>
      <div class="steps">
        <div class="step">
          <span class="step-num">1</span>
          <h3>Describe your move</h3>
          <p>
            Type natural language — “pick the lock”, “burn the curtain”,
            “negotiate with the skeleton”.
          </p>
        </div>
        <div class="step">
          <span class="step-num">2</span>
          <h3>The AI decides</h3>
          <p>
            The dungeon interprets your intent, rolls the dice, and writes the
            consequence on the fly.
          </p>
        </div>
        <div class="step">
          <span class="step-num">3</span>
          <h3>Descend deeper</h3>
          <p>
            Each floor reshapes itself from your choices. Reach the ember core.
            If you survive.
          </p>
        </div>
      </div>
    </section>

    <section id="features" class="features">
      <h2 class="section-title">Forged for endless runs</h2>
      <div class="feature-grid">
        <div class="feature">
          <h3>Living narrative</h3>
          <p>Procedural story that remembers your deeds and grudges.</p>
        </div>
        <div class="feature">
          <h3>Any input</h3>
          <p>Do almost anything you can describe. The model judges intent.</p>
        </div>
        <div class="feature">
          <h3>Real-time combat</h3>
          <p>Tactical turns with AI adversaries that adapt to your style.</p>
        </div>
        <div class="feature">
          <h3>Permadeath</h3>
          <p>Deaths are permanent. Your legend, however, is eternal.</p>
        </div>
      </div>
    </section>

    <section class="final-cta">
      <h2 class="final-title">The deep is patient.</h2>
      <form class="cta" @submit.prevent="enterDungeon">
        <input
          v-model="prompt"
          type="text"
          placeholder="What do you bring into the dark?"
          autocomplete="off"
        />
        <button type="submit" class="btn btn-primary">Begin descent</button>
      </form>
    </section>
  </main>
</template>

<script>
import { ref } from 'vue'

export default {
  name: 'Hero',
  emits: ['play'],
  setup(props, { emit }) {
    const prompt = ref('')

    function enterDungeon() {
      const text = prompt.value.trim()
      emit('play', text)
    }

    return { prompt, enterDungeon }
  },
}
</script>

<style scoped>
.hero {
  position: relative;
  overflow: hidden;
  color: #f4ede2;
  font-family: 'Inter', system-ui, -apple-system, sans-serif;
  background:
    radial-gradient(1200px 600px at 50% -10%, #3a1a10 0%, transparent 60%),
    linear-gradient(180deg, #0c0a0f 0%, #140b10 40%, #0b0908 100%);
}

.ember-glow {
  position: absolute;
  top: 30%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 70vw;
  height: 70vh;
  background: radial-gradient(circle, rgba(226, 83, 27, 0.18), transparent 65%);
  filter: blur(20px);
  pointer-events: none;
}

.nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24px 8vw;
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
}

.brand-mark {
  color: #e2531b;
  font-size: 22px;
}

.brand-name {
  text-transform: uppercase;
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 28px;
}

.nav-links a {
  color: #cdbfae;
  text-decoration: none;
  font-size: 15px;
}

.nav-links a:hover {
  color: #f4ede2;
}

.hero-copy {
  max-width: 820px;
  margin: 8vh auto 0;
  padding: 0 6vw;
  text-align: center;
}

.eyebrow {
  color: #e2531b;
  letter-spacing: 0.3em;
  text-transform: uppercase;
  font-size: 13px;
  margin-bottom: 20px;
}

.title {
  font-size: clamp(2.6rem, 7vw, 5rem);
  line-height: 1.02;
  font-weight: 800;
  letter-spacing: -0.02em;
}

.accent {
  color: #e2531b;
  text-shadow: 0 0 24px rgba(226, 83, 27, 0.5);
}

.subtitle {
  margin-top: 26px;
  font-size: clamp(1rem, 2.2vw, 1.25rem);
  color: #c7b9a8;
  line-height: 1.6;
  max-width: 640px;
  margin-left: auto;
  margin-right: auto;
}

.cta {
  display: flex;
  gap: 12px;
  margin-top: 40px;
  justify-content: center;
  flex-wrap: wrap;
}

.cta input {
  width: min(460px, 78vw);
  padding: 16px 18px;
  border-radius: 12px;
  border: 1px solid rgba(226, 83, 27, 0.35);
  background: rgba(18, 12, 16, 0.7);
  color: #f4ede2;
  font-size: 16px;
  outline: none;
}

.cta input:focus {
  border-color: #e2531b;
  box-shadow: 0 0 0 4px rgba(226, 83, 27, 0.15);
}

.cta input::placeholder {
  color: #8a7a6c;
}

.btn {
  padding: 16px 26px;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 700;
  border: none;
  cursor: pointer;
  transition: transform 0.12s ease, box-shadow 0.2s ease,
    background 0.2s ease;
}

.btn:active {
  transform: translateY(1px);
}

.btn-primary {
  background: linear-gradient(180deg, #e2531b, #b83a10);
  color: #fff;
  box-shadow: 0 10px 30px rgba(226, 83, 27, 0.35);
}

.btn-primary:hover {
  box-shadow: 0 14px 40px rgba(226, 83, 27, 0.5);
}

.btn-ghost {
  background: transparent;
  color: #f4ede2;
  border: 1px solid rgba(244, 237, 226, 0.25);
}

.btn-ghost:hover {
  border-color: #e2531b;
  color: #e2531b;
}

.hint {
  margin-top: 18px;
  font-size: 13px;
  color: #7c6d5f;
  letter-spacing: 0.06em;
}

.scene {
  position: relative;
  height: 340px;
  margin-top: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.vault {
  font-size: 8rem;
  color: #e2531b;
  text-shadow: 0 0 40px rgba(226, 83, 27, 0.6);
  animation: breathe 4s ease-in-out infinite;
}

@keyframes breathe {
  0%,
  100% {
    transform: scale(1);
    opacity: 0.85;
  }
  50% {
    transform: scale(1.06);
    opacity: 1;
  }
}

.torch {
  position: absolute;
  top: 40px;
  width: 14px;
  height: 60px;
  background: linear-gradient(180deg, #e2531b, #5a2210);
  border-radius: 4px;
}

.torch::before {
  content: '';
  position: absolute;
  top: -22px;
  left: 50%;
  transform: translateX(-50%);
  width: 24px;
  height: 30px;
  background: radial-gradient(circle, #ffd27a, #e2531b 70%, transparent 75%);
  border-radius: 50% 50% 50% 50% / 60% 60% 40% 40%;
  animation: flicker 0.9s ease-in-out infinite alternate;
}

@keyframes flicker {
  from {
    transform: translateX(-50%) scaleY(1);
    opacity: 0.9;
  }
  to {
    transform: translateX(-50%) scaleY(1.2);
    opacity: 1;
  }
}

.torch.left {
  left: 22vw;
}

.torch.right {
  right: 22vw;
}

.how,
.features,
.final-cta {
  padding: 90px 6vw;
  text-align: center;
}

.section-title,
.final-title {
  font-size: clamp(1.8rem, 4vw, 2.6rem);
  font-weight: 800;
  letter-spacing: -0.01em;
  margin-bottom: 50px;
}

.steps {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 24px;
  max-width: 1000px;
  margin: 0 auto;
}

.step {
  background: rgba(226, 83, 27, 0.06);
  border: 1px solid rgba(226, 83, 27, 0.18);
  border-radius: 16px;
  padding: 32px 26px;
  text-align: left;
}

.step-num {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: linear-gradient(180deg, #e2531b, #b83a10);
  color: #fff;
  font-weight: 800;
  margin-bottom: 16px;
}

.step h3 {
  font-size: 1.2rem;
  margin-bottom: 8px;
}

.step p {
  color: #b7a897;
  line-height: 1.5;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 20px;
  max-width: 1000px;
  margin: 0 auto;
}

.feature {
  border: 1px solid rgba(244, 237, 226, 0.12);
  border-radius: 16px;
  padding: 28px 24px;
  text-align: left;
  background: rgba(255, 255, 255, 0.02);
}

.feature h3 {
  font-size: 1.1rem;
  margin-bottom: 8px;
  color: #f4ede2;
}

.feature p {
  color: #a99a88;
  line-height: 1.5;
}

.final-cta {
  background: radial-gradient(800px 400px at 50% 0%, rgba(226, 83, 27, 0.14), transparent 70%);
}

.final-title {
  color: #f4ede2;
}

@media (max-width: 640px) {
  .nav-links {
    gap: 18px;
  }
  .cta {
    flex-direction: column;
    align-items: center;
  }
  .cta input {
    width: 100%;
  }
  .btn {
    width: 100%;
  }
}
</style>
