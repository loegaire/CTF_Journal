import { MAX_LEVEL } from '../constants.js';

// Skill ids are short strings used everywhere (saves, packets, UI).
export const SKILLS = [
  { id: 'melee',   name: 'Melee',       color: '#d8392b', group: 'combat',  blurb: 'Swords and shields. Red as a holly berry.' },
  { id: 'ranged',  name: 'Ranged',      color: '#3fae4a', group: 'combat',  blurb: 'Bows from the evergreen woods.' },
  { id: 'magic',   name: 'Magic',       color: '#4a8fe0', group: 'combat',  blurb: 'Frost and starlight, bound into a staff.' },
  { id: 'defense', name: 'Defense',     color: '#b9c4d0', group: 'combat',  blurb: 'Shrug off blows and wear sturdier gear.' },
  { id: 'hp',      name: 'Hitpoints',   color: '#e86a8a', group: 'combat',  blurb: 'How much trouble you can take.' },
  { id: 'woodcutting', name: 'Woodcutting', color: '#7a5a3a', group: 'gather', blurb: 'Fell the evergreens for logs.' },
  { id: 'fletching',   name: 'Fletching',   color: '#5f9a5a', group: 'craft',  blurb: 'Whittle logs into bows and staff blanks.' },
  { id: 'mining',      name: 'Mining',      color: '#8a8f99', group: 'gather', blurb: 'Dig ore and coal out of the hills.' },
  { id: 'smithing',    name: 'Smithing',    color: '#c9743a', group: 'craft',  blurb: 'Smelt bars; hammer out blades, armour and tools.' },
  { id: 'foraging',    name: 'Foraging',    color: '#9bc45a', group: 'gather', blurb: 'Gather winter plants from under the snow.' },
  { id: 'enchanting',  name: 'Enchanting',  color: '#8a6ad8', group: 'craft',  blurb: 'Bind foraged magic into staves, robes and charms.' },
  { id: 'fishing',     name: 'Fishing',     color: '#4ab0c4', group: 'gather', blurb: 'Pull supper out of very cold water.' },
  { id: 'cooking',     name: 'Cooking',     color: '#e0a03a', group: 'craft',  blurb: 'Turn raw things into food that heals.' },
  { id: 'herblore',    name: 'Herblore',    color: '#4ac48a', group: 'craft',  blurb: 'Brew cordials and tonics with useful effects.' },
];

export const SKILL_IDS = SKILLS.map((s) => s.id);
export const SKILL = Object.fromEntries(SKILLS.map((s) => [s.id, s]));
export const COMBAT_STYLES = ['melee', 'ranged', 'magic'];

// Classic exponential curve, capped at MAX_LEVEL.
export const XP_TABLE = (() => {
  const t = [0, 0];
  let points = 0;
  for (let lvl = 1; lvl < MAX_LEVEL; lvl++) {
    points += Math.floor(lvl + 300 * Math.pow(2, lvl / 7));
    t.push(Math.floor(points / 4));
  }
  return t; // t[L] = xp needed to be level L
})();

export function levelForXp(xp) {
  let lvl = 1;
  while (lvl < MAX_LEVEL && xp >= XP_TABLE[lvl + 1]) lvl++;
  return lvl;
}

export function xpForLevel(lvl) {
  return XP_TABLE[Math.max(1, Math.min(MAX_LEVEL, lvl))];
}

// Combat level shown over heads and next to monster names.
export function combatLevel(lv) {
  const best = Math.max(lv.melee, lv.ranged, lv.magic);
  return Math.max(1, Math.floor((lv.defense + lv.hp) / 4 + best * 0.65 - 2));
}

export function startingXp() {
  const xp = {};
  for (const id of SKILL_IDS) xp[id] = 0;
  xp.hp = XP_TABLE[10];
  return xp;
}
