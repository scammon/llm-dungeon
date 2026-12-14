import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// Dev server proxies /api to the FastAPI backend (uvicorn on :8000).
// In production the backend serves the built SPA under /crawler, so the
// build base must match.
export default defineConfig({
  plugins: [vue()],
  base: '/crawler/',
  server: {
    port: 5174,
    host: true,
    proxy: {
      '/api': { target: 'http://localhost:8000', changeOrigin: true },
    },
  },
  build: {
    outDir: 'dist',
    emptyOutDir: true,
  },
})