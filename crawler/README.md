# Emberdeep — 2D Dungeon Crawler

Vue 3 + Vite client for this repo's FastAPI engine: the text dungeon reborn
as a 2D room-graph crawler with full gamepad support. Served by the backend
at **/crawler** (same origin, so `/api` just works). The React text UI stays
at `/`.

## Run

```bash
# backend (repo root)
uvicorn backend.main:app --host 0.0.0.0 --port 8000

# crawler frontend (dev, proxies /api → :8000)
npm --prefix crawler install
npm --prefix crawler run dev     # http://localhost:5174/crawler/
```

Production: `npm --prefix crawler run build` → `crawler/dist`, which
`backend.main` serves at `/crawler` when present. The Dockerfile builds it
automatically.

## Play

- **Play now → forge/pick a save → descend.**
- The floor renders as a 2D map: rooms left-to-right from the entrance.
  Dashed `?` stubs are undiscovered doors; solid tiles are discovered rooms.
- Move through doors/stubs, fight turn-based battles, talk to NPCs, shop,
  examine, and type freeform actions ("burn the curtain", "negotiate with
  the skeleton") — the LLM narrator streams responses live.
- Death is permanent; essence + grimoire persist at the camp between runs.

## Controls

| Action | Gamepad | Keyboard |
|---|---|---|
| Move / aim / target | Stick or D-pad | Arrows / WASD |
| Confirm · enter room · attack · begin | A | Enter / Z |
| Cancel · defend | B | Esc / X |
| Examine · cast spell | X | Space |
| Talk · open pack | Y | T · I |
| Cycle doors / targets | LB / RB | — |
| Cycle spells | LT / RT | — |
| Flee (combat) · pack (explore) | Start | — |

Gamepad vibration fires on damage taken/dealt (dual-rumble, where supported).
Press any button once to pair the pad (browser security requirement).

## Layout

```
crawler/
  src/
    api.js                  backend client (REST + SSE + save cookie)
    layout.js               BFS floor-map layout + door-stub placement
    composables/
      useGame.js            saves, snapshot, action dispatch, busy guard
      useGamepad.js         gamepad polling, button edges, rumble
    components/
      Hero.vue              landing page
      SaveSelect.vue        save list / create / delete
      GameView.vue          screen router + controller/keyboard routing
      DungeonCanvas.vue     2D SVG floor map, player token, door stubs
      RoomPanel.vue         room contents, doors, shop, freeform input
      CombatPanel.vue       turn-based battle UI
      HubPanel.vue          camp: upgrades, grimoire, codex
      PackPanel.vue         inventory / equipment
      FeedPanel.vue         narration feed with live streaming
      PlayerHud.vue         HP/MP bars, stats, statuses
```