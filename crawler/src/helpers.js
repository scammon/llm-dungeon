// Display helpers: asset paths + name→file mappings (ported from the React
// frontend's helpers.ts). Sprites live in crawler/public/sprites.

const BASE = import.meta.env.BASE_URL // '/crawler/' in build and dev

export const spriteUrl = (file) => `${BASE}sprites/${file}.png`
export const roomBgUrl = (type) => `${BASE}sprites/rooms/${type}.png`

// Monster display name -> sprite file (names come from data.MONSTERS).
const MONSTER_ICONS = {
  'Giant Dungeon Rat': 'dungeon_rat',
  'Cave Bat': 'cave_bat',
  'Goblin Raider': 'goblin',
  'Restless Skeleton': 'skeleton',
  'Orc Brute': 'orc',
  'Dark Mage': 'dark_mage',
  'Wraith': 'wraith',
  'Harpy': 'harpy',
  'Troll': 'troll',
  'Minotaur': 'minotaur',
  'Lich': 'lich',
  'Stone Golem': 'stone_golem',
  'Bone Colossus': 'bone_colossus',
  'Abyssal Horror': 'abyssal_horror',
  'The Goblin King': 'goblin_king',
  'Ogre Shaman': 'ogre_shaman',
  'The Wraith Lord': 'wraith_lord',
  'The Hollow King': 'the_hollow_king',
}

export function monsterIcon(name) {
  return MONSTER_ICONS[name] || 'skeleton'
}

// NPC role -> full-color sprite file.
const NPC_SPRITES = {
  shop: 'merchant',
  sage: 'sage',
  blacksmith: 'blacksmith',
  lore: 'wandering_soul',
  healer: 'hermit',
  hermit: 'hermit',
}

export function npcSprite(role) {
  return NPC_SPRITES[role] || 'merchant'
}

// Rapport (-5..+5) -> display label.
export function rapportLabel(r) {
  if (r <= -3) return 'hostile'
  if (r <= -1) return 'wary'
  if (r >= 3) return 'trusting'
  if (r >= 1) return 'friendly'
  return 'neutral'
}