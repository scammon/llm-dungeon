// Append a per-deploy ?v=<timestamp> to the asset references in dist/index.html.
// Asset filenames are stable (see vite.config.js); the query string gives each
// deploy a distinct CDN cache key so users get fresh JS/CSS right after a
// rollout, while the stable path keeps both old and new pods answering 200
// during the mixed-version window (no cacheable 404s).
import { readFileSync, writeFileSync, readdirSync } from 'node:fs'
import { join, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'

const here = dirname(fileURLToPath(import.meta.url))
const dist = join(here, 'dist')
const index = join(dist, 'index.html')
const ts = Math.floor(Date.now() / 1000)

let html = readFileSync(index, 'utf8')
const assets = readdirSync(join(dist, 'assets'))
for (const file of assets) {
  if (!/\.(js|css)$/.test(file)) continue
  const ref = `/crawler/assets/${file}`
  html = html.split(ref).join(`${ref}?v=${ts}`)
}
writeFileSync(index, html)
console.log(`postbuild: versioned assets with ?v=${ts}`)