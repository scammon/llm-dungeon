import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// Dev server proxies /api to the FastAPI backend (uvicorn on :8000).
// In production the backend serves the built SPA under /crawler, so the
// build base must match.
//
// Asset filenames are STABLE (no content hash) on purpose: during a rolling
// deploy the old pod still serves, and a hashed URL requested in that window
// would 404 — which the CDN then caches for hours. Stable names mean both
// pods answer 200. Freshness comes from the per-deploy ?v= query appended by
// postbuild.mjs (different cache key per deploy).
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
    rollupOptions: {
      output: {
        entryFileNames: 'assets/index.js',
        chunkFileNames: 'assets/[name].js',
        assetFileNames: 'assets/[name].[ext]',
      },
    },
  },
})