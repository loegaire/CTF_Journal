// The player's character: skills, pack, equipment, effects, and the save
// blob that carries it between sessions.

import { INV_SIZE, BANK_SIZE, SPAWN, MAX_LEVEL } from '../shared/constants.js';
import { SKILL_IDS, levelForXp, startingXp, combatLevel, XP_TABLE } from '../shared/data/skills.js';
import { ITEMS, SLOTS } from '../shared/data/items.js';

export const SAVE_VERSION = 1;

export const DEFAULT_LOOK = { skin: '#f1c9a5', hair: '#8a5a34', hat: '#d8392b', tunic: '#3fae4a', legs: '#2f6b3a' };

export function newPlayer(id, profile) {
  const p = {
    id,
    name: cleanName(profile && profile.name),
    look: { ...DEFAULT_LOOK, ...((profile && profile.look) || {}) },
    x: SPAWN.x, y: SPAWN.y,
    hp: 10,
    xp: startingXp(),
    inv: new Array(INV_SIZE).fill(null),
    equip: Object.fromEntries(SLOTS.map((s) => [s, null])),
    bank: [],
    quests: {},     // key -> stage (number); 100 = complete
    qv: {},         // quest counters and one-off flags
    stance: 'focus',
    effects: {},    // kind -> { until, mag }
    bellAt: 0,
    kills: 0,
    played: 0,      // ticks
  };
  give(p, 'peppermint_stick', 1);
  give(p, 'candy_cane', 3);
  give(p, 'coins', 25);
  refresh(p);
  return p;
}

export function cleanName(name) {
  const s = String(name || '').replace(/[^A-Za-z0-9 _'-]/g, '').trim().slice(0, 14);
  return s || 'Elf';
}

// ---------------------------------------------------------------- save / load
export function toSave(p) {
  return {
    v: SAVE_VERSION, name: p.name, look: p.look, x: p.x, y: p.y, hp: p.hp, xp: p.xp,
    inv: p.inv.map((s) => (s ? [s.id, s.n] : 0)), equip: p.equip, bank: p.bank.map((s) => [s.id, s.n]),
    quests: p.quests, qv: p.qv, stance: p.stance, effects: p.effects, bellAt: p.bellAt, kills: p.kills, played: p.played,
  };
}

export function fromSave(id, save, tick) {
  if (!save || save.v !== SAVE_VERSION) return null;
  try {
    const p = newPlayer(id, { name: save.name, look: save.look });
    p.x = save.x | 0; p.y = save.y | 0;
    for (const k of SKILL_IDS) p.xp[k] = Math.max(0, +save.xp[k] || 0);
    p.inv = new Array(INV_SIZE).fill(null);
    (save.inv || []).slice(0, INV_SIZE).forEach((s, i) => { if (s && ITEMS[s[0]]) p.inv[i] = { id: s[0], n: Math.max(1, s[1] | 0) }; });
    for (const s of SLOTS) p.equip[s] = save.equip && ITEMS[save.equip[s]] ? save.equip[s] : null;
    p.bank = (save.bank || []).filter((s) => ITEMS[s[0]]).map((s) => ({ id: s[0], n: Math.max(1, s[1] | 0) }));
    p.quests = save.quests || {};
    p.qv = save.qv || {};
    p.stance = save.stance || 'focus';
    p.bellAt = 0;
    p.kills = save.kills | 0;
    p.played = save.played | 0;
    // effects are stored as remaining ticks so they survive a break
    p.effects = {};
    for (const [k, e] of Object.entries(save.effects || {})) if (e && e.left > 0) p.effects[k] = { until: tick + e.left, mag: e.mag };
    refresh(p);
    p.hp = Math.max(1, Math.min(p.maxHp, save.hp | 0));
    return p;
  } catch (err) {
    return null;
  }
}

export function saveBlob(p, tick) {
  const s = toSave(p);
  s.effects = {};
  for (const [k, e] of Object.entries(p.effects)) if (e.until > tick) s.effects[k] = { left: e.until - tick, mag: e.mag };
  return s;
}

// ---------------------------------------------------------------- skills
// p.lv holds the real level of every skill; p.maxHp follows Hitpoints.
export function refresh(p) {
  p.lv = {};
  for (const k of SKILL_IDS) p.lv[k] = levelForXp(p.xp[k]);
  p.maxHp = p.lv.hp;
  p.combat = combatLevel(p.lv);
  if (p.hp > p.maxHp) p.hp = p.maxHp;
}

// Returns the new level if this xp caused a level-up, else 0.
export function addXp(p, skill, amount) {
  if (!(skill in p.xp) || amount <= 0) return 0;
  const before = p.lv[skill];
  p.xp[skill] = Math.min(p.xp[skill] + amount, XP_TABLE[MAX_LEVEL] * 3);
  const after = levelForXp(p.xp[skill]);
  if (after === before) return 0;
  p.lv[skill] = after;
  if (skill === 'hp') { p.maxHp = after; p.hp = Math.min(p.maxHp, p.hp + (after - before)); }
  p.combat = combatLevel(p.lv);
  return after;
}

// Level after potion boosts.
export function boosted(p, skill, tick) {
  const base = p.lv[skill];
  let e = p.effects[skill];
  if (!e || e.until <= tick) e = (skill !== 'hp' && ['melee', 'ranged', 'magic', 'defense'].includes(skill)) ? p.effects.all : null;
  if (!e || e.until <= tick) return base;
  return base + 2 + Math.floor(base * e.mag);
}

export const hasEffect = (p, kind, tick) => !!p.effects[kind] && p.effects[kind].until > tick;

// ---------------------------------------------------------------- pack
export function count(p, id) {
  let n = 0;
  for (const s of p.inv) if (s && s.id === id) n += s.n;
  return n;
}

export function freeSlots(p) {
  let n = 0;
  for (const s of p.inv) if (!s) n++;
  return n;
}

export function canHold(p, id, n = 1) {
  const it = ITEMS[id];
  if (!it) return false;
  if (it.stack) return p.inv.some((s) => s && s.id === id) || freeSlots(p) > 0;
  return freeSlots(p) >= n;
}

// Adds as many as fit; returns how many were added.
export function give(p, id, n = 1) {
  const it = ITEMS[id];
  if (!it || n <= 0) return 0;
  if (it.stack) {
    const cur = p.inv.find((s) => s && s.id === id);
    if (cur) { cur.n += n; return n; }
    const i = p.inv.indexOf(null);
    if (i < 0) return 0;
    p.inv[i] = { id, n };
    return n;
  }
  let added = 0;
  for (let i = 0; i < p.inv.length && added < n; i++) {
    if (!p.inv[i]) { p.inv[i] = { id, n: 1 }; added++; }
  }
  return added;
}

// Removes up to n; returns how many were removed.
export function take(p, id, n = 1) {
  let left = n;
  for (let i = p.inv.length - 1; i >= 0 && left > 0; i--) {
    const s = p.inv[i];
    if (!s || s.id !== id) continue;
    const k = Math.min(s.n, left);
    s.n -= k; left -= k;
    if (s.n <= 0) p.inv[i] = null;
  }
  return n - left;
}

export const has = (p, id, n = 1) => count(p, id) >= n;

// ---------------------------------------------------------------- bank
export function bankAdd(p, id, n) {
  const cur = p.bank.find((s) => s.id === id);
  if (cur) { cur.n += n; return true; }
  if (p.bank.length >= BANK_SIZE) return false;
  p.bank.push({ id, n });
  return true;
}

export function bankTake(p, id, n) {
  const i = p.bank.findIndex((s) => s.id === id);
  if (i < 0) return 0;
  const k = Math.min(n, p.bank[i].n);
  p.bank[i].n -= k;
  if (p.bank[i].n <= 0) p.bank.splice(i, 1);
  return k;
}

// ---------------------------------------------------------------- equipment
export function weaponOf(p) {
  const it = p.equip.weapon && ITEMS[p.equip.weapon];
  return it ? it.equip : { style: 'melee', acc: 0, pow: 0, speed: 6, range: 1 };
}

// Total bonuses for the style currently wielded.
export function bonuses(p) {
  const style = weaponOf(p).style;
  let acc = 0, pow = 0, def = 0;
  for (const slot of SLOTS) {
    const it = p.equip[slot] && ITEMS[p.equip[slot]];
    if (!it) continue;
    const e = it.equip;
    def += e.def || 0;
    if (e.style === style || e.style === 'all') { acc += e.acc || 0; pow += e.pow || 0; }
  }
  return { style, acc, pow, def };
}

export function hasPerk(p, perk) {
  for (const slot of SLOTS) {
    const it = p.equip[slot] && ITEMS[p.equip[slot]];
    if (it && it.equip.perk === perk) return true;
  }
  return false;
}

// What other players need in order to draw this elf.
export function gearVis(p) {
  const g = {};
  for (const slot of SLOTS) {
    const it = p.equip[slot] && ITEMS[p.equip[slot]];
    if (it && it.vis) g[slot] = it.vis;
  }
  return g;
}

export function meetsReq(p, req) {
  for (const [skill, lvl] of Object.entries(req || {})) if ((p.lv[skill] || 1) < lvl) return [skill, lvl];
  return null;
}

// The best tool of a kind the player carries and is able to use: its tier, or -1.
export function bestTool(p, kind) {
  let best = -1;
  for (const s of p.inv) {
    if (!s) continue;
    const it = ITEMS[s.id];
    if (it.tool !== kind) continue;
    if (it.req && meetsReq(p, it.req)) continue;
    best = Math.max(best, it.tier || 0);
  }
  return best;
}
