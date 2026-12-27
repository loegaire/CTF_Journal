// Deterministic world generation. Every peer runs this and gets the
// same map, the same object ids and the same NPC spawn list, so the
// world never has to be sent over the wire.

import { MAP_W as W, MAP_H as H, POLE, VEIL_RADIUS, SPAWN } from '../constants.js';
import { hash2, makeRng, noise2, fbm } from '../rng.js';
import { RESOURCES, OBJECTS } from '../data/resources.js';
import { NPCS, REINDEER_NAMES } from '../data/npcs.js';
import { floodWithin } from './pathfind.js';

export const T = {
  SNOW: 0, DEEP: 1, ICE: 2, WATER: 3, PATH: 4, COBBLE: 5, ROCK: 6, CLIFF: 7,
  FLOOR: 8, BRIDGE: 9, SHORE: 10, ASH: 11, VEIL: 12, DIRT: 13, TILE: 14, PIER: 15,
};

export const AREAS = [
  { key: 'snowfields',  name: 'The Snowfields',     amb: 'village' },
  { key: 'village',     name: 'Hollyhearth',        amb: 'village' },
  { key: 'circle',      name: 'The Pole Circle',    amb: 'pole' },
  { key: 'pole',        name: 'The North Pole',     amb: 'pole' },
  { key: 'tinselwood',  name: 'Tinselwood',         amb: 'forest' },
  { key: 'bay',         name: 'Frostfin Bay',       amb: 'shore' },
  { key: 'lake',        name: 'Mirror Lake',        amb: 'shore' },
  { key: 'coalpits',    name: 'The Coalpit Hills',  amb: 'mine' },
  { key: 'toyworks',    name: 'The Old Toyworks',   amb: 'toyworks' },
  { key: 'whisperwood', name: 'Whisperwood',        amb: 'forest' },
  { key: 'glacier',     name: 'Frostfang Glacier',  amb: 'glacier', cold: true },
  { key: 'hollow',      name: "Krampus' Hollow",    amb: 'hollow', cold: true },
];
const A = Object.fromEntries(AREAS.map((a, i) => [a.key, i]));

const LAKE = { x: 36, y: 153, r: 10 };
const SOLID_DECOR = new Set(['pine', 'deadtree', 'boulder', 'lamp', 'fence', 'candycane', 'snowman', 'crate', 'barrel', 'giftpile', 'bench', 'icespike', 'stump', 'logpile', 'cart', 'toyjunk', 'banner', 'pierpost', 'tent']);

let cached = null;
export function getWorld() {
  if (!cached) cached = generateWorld();
  return cached;
}

export function generateWorld() {
  const N = W * H;
  const terrain = new Uint8Array(N);
  const block = new Uint8Array(N);     // 0 open, 1 blocked (low), 2 blocked (tall: stops projectiles)
  const area = new Uint8Array(N);
  const objAt = new Int32Array(N);     // object index + 1
  const reserved = new Uint8Array(N);  // nothing may be scattered here
  let objects = [], npcs = [];
  const decor = [], buildings = [];
  const rng = makeRng(0x4e4f5254);     // "NORT"
  const idx = (x, y) => y * W + x;
  const inb = (x, y) => x >= 0 && y >= 0 && x < W && y < H;
  const dist = (ax, ay, bx, by) => Math.sqrt((ax - bx) * (ax - bx) + (ay - by) * (ay - by));
  const poleDist = (x, y) => dist(x + 0.5, y + 0.5, POLE.x + 0.5, POLE.y + 0.5);

  // ---------------------------------------------------------------- areas
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const pd = poleDist(x, y);
    let a = A.snowfields;
    if (pd < VEIL_RADIUS - 0.5) a = A.pole;
    else if (pd < 17.5) a = A.circle;
    else if (dist(x, y, LAKE.x, LAKE.y) < LAKE.r + 3) a = A.lake;
    else if (y >= 153 && x > 62) a = A.bay;
    else if (x >= 74 && x <= 133 && y >= 112 && y <= 152) a = A.village;
    else if (y < 33 && x > 58 && x < 134) a = A.hollow;
    else if (y < 69) a = x <= 58 ? A.whisperwood : x >= 134 ? A.toyworks : A.glacier;
    else if (x < 60) a = A.tinselwood;
    else if (x > 122) a = A.coalpits;
    area[idx(x, y)] = a;
  }

  // ---------------------------------------------------------------- base terrain
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = idx(x, y), a = area[i];
    const n = fbm(x / 9, y / 9, 11, 3);
    let t = T.SNOW;
    if (a === A.tinselwood || a === A.whisperwood) t = n > 0.42 ? T.DEEP : T.SNOW;
    else if (a === A.glacier) t = T.ICE;
    else if (a === A.hollow) t = T.ASH;
    else if (a === A.coalpits) t = n > 0.4 ? T.ROCK : T.SNOW;
    else if (a === A.toyworks) t = n > 0.55 ? T.ROCK : T.SNOW;
    terrain[i] = t;
  }

  // border mountains (west, north, east) and the sea (south)
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const edge = Math.min(x, y, W - 1 - x);
    const wob = fbm(x / 7, y / 7, 23, 3);
    if (edge < 6 + wob * 6) terrain[idx(x, y)] = T.CLIFF;
    const shore = 167 + (fbm(x / 10, 3.3, 41, 3) - 0.5) * 7;
    if (y > shore) terrain[idx(x, y)] = T.WATER;
    else if (y > shore - 2.2 && terrain[idx(x, y)] !== T.CLIFF) terrain[idx(x, y)] = T.SHORE;
  }

  // ridges
  const ridge = (x0, y0, x1, y1, half) => {
    const len = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0));
    for (let s = 0; s <= len; s++) {
      const cx = x0 + ((x1 - x0) * s) / len, cy = y0 + ((y1 - y0) * s) / len;
      const r = half + (noise2(cx / 5, cy / 5, 57) - 0.5) * 2.4;
      for (let y = Math.floor(cy - r - 1); y <= cy + r + 1; y++) for (let x = Math.floor(cx - r - 1); x <= cx + r + 1; x++) {
        if (inb(x, y) && dist(x, y, cx, cy) <= r) terrain[idx(x, y)] = T.CLIFF;
      }
    }
  };
  ridge(0, 69, 191, 69, 3.2);     // the Frostfang Range, east to west
  ridge(58, 0, 58, 67, 2.8);      // Whisperwood | glacier
  ridge(134, 0, 134, 67, 2.8);    // glacier | Toyworks
  ridge(58, 33, 134, 33, 2.6);    // glacier | the Hollow

  // crags in the Coalpit Hills
  for (let y = 74; y < 152; y++) for (let x = 124; x < 184; x++) {
    if (area[idx(x, y)] !== A.coalpits) continue;
    if (x >= 127 && x <= 148 && y >= 107 && y <= 124) continue; // Coalbert's camp stays clear
    if (fbm(x / 6, y / 6, 77, 3) > 0.66) terrain[idx(x, y)] = T.CLIFF;
  }

  // Mirror Lake (frozen) and the Silverrun river
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const d = dist(x, y, LAKE.x, LAKE.y) + (noise2(x / 4, y / 4, 5) - 0.5) * 2.5;
    if (d < LAKE.r && terrain[idx(x, y)] !== T.WATER) terrain[idx(x, y)] = T.ICE;
  }
  const river = [[60, 73], [57, 88], [61, 100], [58, 116], [60, 131], [56, 146], [60, 158], [62, 175]];
  for (let s = 0; s < river.length - 1; s++) {
    const [x0, y0] = river[s], [x1, y1] = river[s + 1];
    const len = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)) * 2;
    for (let k = 0; k <= len; k++) {
      const cx = x0 + ((x1 - x0) * k) / len, cy = y0 + ((y1 - y0) * k) / len;
      for (let y = Math.floor(cy - 2); y <= cy + 2; y++) for (let x = Math.floor(cx - 2); x <= cx + 2; x++) {
        if (inb(x, y) && dist(x, y, cx, cy) <= 1.6 && terrain[idx(x, y)] !== T.CLIFF) terrain[idx(x, y)] = T.WATER;
      }
    }
  }

  // ---------------------------------------------------------------- roads
  const stamp = (x, y, t, wide) => {
    for (let dy = 0; dy < wide; dy++) for (let dx = 0; dx < wide; dx++) {
      const tx = x + dx, ty = y + dy;
      if (!inb(tx, ty)) continue;
      const i = idx(tx, ty), cur = terrain[i];
      if (cur === T.WATER || cur === T.BRIDGE) terrain[i] = T.BRIDGE;
      else if (cur === T.COBBLE || cur === T.FLOOR || cur === T.PIER) { /* keep */ }
      else terrain[i] = t;
      reserved[i] = 1;
    }
  };
  const road = (pts, wide = 2, t = T.PATH) => {
    for (let s = 0; s < pts.length - 1; s++) {
      let [x, y] = pts[s];
      const [x1, y1] = pts[s + 1];
      stamp(x, y, t, wide);
      while (x !== x1 || y !== y1) {
        const dx = x1 - x, dy = y1 - y;
        if (Math.abs(dx) >= Math.abs(dy)) x += Math.sign(dx); else y += Math.sign(dy);
        stamp(x, y, t, wide);
      }
    }
  };

  // the Pole Circle ring road
  for (let y = 78; y < 116; y++) for (let x = 78; x < 116; x++) {
    const d = poleDist(x, y);
    if (d >= 11 && d <= 13.6) { terrain[idx(x, y)] = T.PATH; reserved[idx(x, y)] = 1; }
  }
  road([[96, 122], [96, 108]]);                                              // village -> circle
  road([[96, 83], [96, 60], [96, 36]], 3);                                   // circle -> Frostfang Pass -> Hollow gate
  road([[87, 131], [74, 131], [62, 130], [52, 126], [46, 121], [30, 119], [20, 124]]); // west road
  road([[44, 121], [42, 108], [41, 98], [40, 84], [40, 60], [40, 51]], 3);   // Tinselwood north to the Observatory
  road([[83, 96], [70, 97], [62, 98], [52, 99], [42, 99]]);                  // circle -> west
  road([[105, 131], [116, 130], [128, 124], [136, 119], [150, 114], [152, 100], [150, 86], [150, 64], [156, 48], [156, 41]], 3); // east road to the mines and the Toyworks
  road([[109, 96], [124, 98], [138, 104], [151, 106]]);                      // circle -> east
  road([[96, 142], [96, 163]]);                                              // south road to the bay
  road([[96, 157], [90, 157]]);
  road([[97, 158], [110, 161]]);
  road([[40, 121], [38, 134], [41, 143]]);                                   // to Mirror Lake
  road([[44, 52], [60, 50], [66, 50]], 3);                                   // Observatory -> glacier
  road([[143, 52], [130, 52]], 3);                                           // Toyworks -> glacier
  road([[117, 131], [122, 131]]);
  road([[95, 31], [95, 35]], 3);                                             // through the Hollow ridge (the gate sits here)
  road([[96, 30], [96, 18]], 2);

  // pier
  for (let y = 162; y <= 174; y++) for (let x = 96; x <= 97; x++) { terrain[idx(x, y)] = T.PIER; reserved[idx(x, y)] = 1; }

  // village square
  for (let y = 122; y <= 142; y++) for (let x = 87; x <= 105; x++) { terrain[idx(x, y)] = T.COBBLE; reserved[idx(x, y)] = 1; }

  // the Pole and its Veil
  for (let y = 80; y < 114; y++) for (let x = 80; x < 114; x++) {
    const d = poleDist(x, y), i = idx(x, y);
    if (d < VEIL_RADIUS - 0.5) { terrain[i] = T.SNOW; reserved[i] = 1; }
    else if (d < VEIL_RADIUS + 1.2) { terrain[i] = T.VEIL; reserved[i] = 1; }
  }

  // ---------------------------------------------------------------- buildings
  const flat = []; // rectangles whose ground is levelled
  const building = (kind, x, y, w, h, doors, name, floor = T.FLOOR) => {
    for (let j = 0; j < h; j++) for (let i2 = 0; i2 < w; i2++) {
      const tx = x + i2, ty = y + j, i = idx(tx, ty);
      const edge = i2 === 0 || j === 0 || i2 === w - 1 || j === h - 1;
      const door = doors.some((d) => d[0] === tx && d[1] === ty);
      terrain[i] = floor;
      block[i] = edge && !door ? 2 : 0;
      if (edge) reserved[i] = 1;
    }
    for (const [dx, dy] of doors) { // keep the doorstep clear
      for (const [ox, oy] of [[0, 1], [0, -1], [1, 0], [-1, 0]]) if (inb(dx + ox, dy + oy)) reserved[idx(dx + ox, dy + oy)] = 1;
    }
    flat.push([x - 1, y - 1, x + w, y + h]);
    const b = { id: buildings.length, kind, x, y, w, h, doors, name };
    buildings.push(b);
    return b;
  };

  building('workshop', 76, 119, 11, 10, [[86, 124], [86, 125]], 'The Workshop');
  building('bakery', 106, 119, 10, 9, [[106, 124]], "Mrs. Claus's Bakery");
  building('shop', 78, 134, 8, 7, [[85, 137]], "Bauble's Baubles");
  building('depot', 107, 134, 8, 7, [[107, 137]], 'The Gift Depot');
  building('cabin', 86, 145, 7, 6, [[89, 145]], "Thimble's Needle & Thread");
  building('hut', 100, 145, 7, 6, [[103, 145]], "Nutmeg's Apothecary");
  building('stable', 120, 133, 10, 7, [[124, 133], [125, 133]], 'The Reindeer Stables', T.DIRT);
  building('cabin', 42, 112, 7, 6, [[45, 117]], "Juniper's Cabin");
  building('hut', 84, 153, 6, 5, [[89, 155]], "Finn's Shack");
  building('hut', 132, 111, 6, 5, [[135, 115]], "Coalbert's Hut");
  building('tower', 36, 42, 9, 9, [[40, 50]], 'The Observatory');
  building('factory', 142, 26, 29, 15, [[155, 40], [156, 40], [155, 26], [156, 26]], 'The Old Toyworks', T.TILE);
  building('factory', 148, 13, 17, 13, [[155, 25], [156, 25]], 'The Assembly Hall', T.TILE);

  // ---------------------------------------------------------------- object placement
  const blocked = (x, y) => {
    if (!inb(x, y)) return true;
    const i = idx(x, y), t = terrain[i];
    return block[i] > 0 || t === T.WATER || t === T.CLIFF || t === T.VEIL;
  };
  const placeObj = (type, x, y, extra = {}) => {
    const def = RESOURCES[type] || OBJECTS[type];
    const [w, h] = def.size || [1, 1];
    const o = { id: objects.length, type, x, y, w, h, res: !!RESOURCES[type], ...extra };
    objects.push(o);
    for (let j = 0; j < h; j++) for (let i2 = 0; i2 < w; i2++) {
      const i = idx(x + i2, y + j);
      objAt[i] = o.id + 1;
      block[i] = Math.max(block[i], 1);
      reserved[i] = 1;
    }
    return o;
  };
  const placeDecor = (kind, x, y, extra = {}) => {
    const d = { kind, x, y, seed: hash2(x, y, 9001), ...extra };
    decor.push(d);
    if (SOLID_DECOR.has(kind) && !extra.soft) { block[idx(x, y)] = Math.max(block[idx(x, y)], 1); reserved[idx(x, y)] = 1; }
    return d;
  };
  const placeNpc = (type, x, y, extra = {}) => {
    const def = NPCS[type];
    const n = { id: npcs.length, type, x, y, wander: def.wander || 0, ...extra };
    npcs.push(n);
    reserved[idx(x, y)] = 1;
    return n;
  };
  const sign = (x, y, text) => { placeObj('signpost', x, y, { text }); };

  // ---- Hollyhearth
  placeObj('great_tree', 95, 127);
  placeObj('well', 90, 138);
  placeNpc('elder', 99, 132);
  for (const [x, y] of [[88, 123], [104, 123], [88, 141], [104, 141], [92, 132], [100, 136]]) placeDecor('lamp', x, y);
  for (const [x, y] of [[92, 126], [100, 126]]) placeDecor('bench', x, y);
  placeDecor('giftpile', 93, 129); placeDecor('giftpile', 99, 128);
  placeDecor('snowman', 102, 139); placeDecor('candycane', 94, 123); placeDecor('candycane', 98, 123);
  sign(94, 143, 'South: Frostfin Bay.  West: Tinselwood.  East: the Coalpit Hills.  North: the Pole Circle.');
  // workshop
  placeObj('furnace', 78, 121); placeObj('anvil', 81, 125); placeObj('anvil', 83, 126);
  placeNpc('tinker', 83, 123);
  placeDecor('crate', 78, 126); placeDecor('barrel', 79, 126); placeDecor('crate', 77, 124);
  // bakery
  placeObj('range', 109, 120); placeNpc('mrs_claus', 111, 124);
  placeDecor('barrel', 113, 121); placeDecor('crate', 114, 125);
  // general store
  placeNpc('bauble', 81, 137); placeDecor('crate', 79, 135); placeDecor('barrel', 79, 139); placeDecor('giftpile', 83, 135);
  // depot
  placeObj('bank', 112, 135); placeObj('bank', 112, 139); placeNpc('ledger', 112, 137);
  // tailor and herbalist
  placeObj('loom', 87, 148); placeNpc('thimble', 90, 147);
  placeObj('cauldron', 104, 148); placeNpc('nutmeg', 102, 147); placeDecor('barrel', 101, 149);
  // stables
  placeNpc('hazel', 123, 131); placeObj('sleigh', 131, 135);
  for (let x = 117; x <= 131; x++) { if (x !== 124 && x !== 125) placeDecor('fence', x, 141); placeDecor('fence', x, 150); }
  for (let y = 142; y <= 149; y++) { placeDecor('fence', 117, y, { rot: 1 }); placeDecor('fence', 131, y, { rot: 1 }); }
  for (let k = 0; k < 8; k++) {
    const name = REINDEER_NAMES[k];
    placeNpc('reindeer', 119 + (k % 4) * 3, 143 + Math.floor(k / 4) * 4, { name, wander: 2, ...(name === 'Comet' && { treat: 'candy_cane' }) });
  }
  for (let y = 142; y <= 149; y++) for (let x = 118; x <= 130; x++) { terrain[idx(x, y)] = T.DIRT; reserved[idx(x, y)] = 1; }
  // villagers
  for (const [x, y] of [[91, 134], [101, 130], [96, 138], [89, 127], [103, 139]]) placeNpc('villager', x, y);

  // ---- the Pole
  placeObj('pole', POLE.x, POLE.y);
  placeObj('present', 95, 98);
  placeNpc('santa', 97, 98);
  placeObj('stone', 79, 93); placeObj('stone', 113, 93); placeObj('stone', 99, 79);
  for (const [x, y] of [[85, 107], [107, 107], [85, 85], [107, 85], [82, 100], [110, 100]]) placeDecor('lamp', x, y);
  placeDecor('bench', 94, 110); placeDecor('bench', 99, 110);
  sign(93, 109, 'The North Pole. Please do not touch the Veil. (Everyone touches the Veil.)');

  // ---- Tinselwood
  placeNpc('juniper', 47, 119); placeObj('campfire', 50, 118); placeObj('bank', 41, 119);
  placeDecor('logpile', 49, 114); placeDecor('logpile', 49, 115);
  sign(47, 123, 'North: Whisperwood and the Observatory (wolves!).  West: deep Tinselwood.  South: Mirror Lake.');
  placeObj('campfire', 44, 143);

  // ---- Frostfin Bay
  placeNpc('finn', 91, 158); placeObj('campfire', 93, 155); placeObj('bank', 87, 159);
  placeNpc('pip', 108, 163, { wander: 2 });
  placeDecor('barrel', 91, 154); placeDecor('crate', 94, 160);
  for (const y of [164, 168, 172]) { placeDecor('pierpost', 95, y, { soft: true }); placeDecor('pierpost', 98, y, { soft: true }); }

  // ---- Coalpit Hills
  placeNpc('coalbert', 137, 118); placeObj('bank', 131, 117);
  placeObj('furnace', 140, 113); placeObj('anvil', 143, 116);
  placeDecor('cart', 139, 121); placeDecor('cart', 146, 119); placeDecor('lamp', 134, 119);
  sign(152, 110, 'North: the Old Toyworks. Keep out!  West: the Pole Circle and Hollyhearth.');

  // ---- Observatory
  placeNpc('snowbell', 40, 46); placeObj('telescope', 38, 44); placeObj('bank', 44, 53); placeObj('stone', 47, 56);
  placeDecor('lamp', 38, 52); placeDecor('crate', 42, 44);

  // ---- Frostfang Pass and the glacier
  placeNpc('warden', 99, 76); placeObj('campfire', 100, 78); placeDecor('tent', 102, 76); placeObj('bank', 101, 80);
  placeDecor('banner', 94, 74); placeDecor('banner', 99, 73);
  sign(93, 78, 'Frostfang Pass. Beyond here the cold bites: carry cocoa, tea or a hearthfire tonic.');
  placeObj('hollow_gate', 95, 33);
  for (let x = 95; x <= 97; x++) for (let y = 30; y <= 36; y++) reserved[idx(x, y)] = 1;

  // ---- the Old Toyworks
  placeObj('toy_door', 155, 26);
  placeObj('bank', 147, 62); placeObj('campfire', 149, 60);
  sign(153, 66, 'OLD TOYWORKS: closed by order of the Foreman. Wound-up toys beyond this point.');
  placeNpc('nutcracker_general', 156, 17, { wander: 2 });
  placeNpc('krampus', 96, 13, { wander: 2 });

  // ---------------------------------------------------------------- scattering
  const free = (x, y) => inb(x, y) && !blocked(x, y) && !reserved[idx(x, y)] && !objAt[idx(x, y)];
  const scatter = (n, rect, test, place, gap = 1) => {
    const [x0, y0, x1, y1] = rect, placed = [];
    let tries = n * 60;
    while (placed.length < n && tries-- > 0) {
      const x = rng.range(x0, x1), y = rng.range(y0, y1);
      if (!inb(x, y) || !test(x, y)) continue;
      if (placed.some((p) => Math.abs(p[0] - x) <= gap && Math.abs(p[1] - y) <= gap)) continue;
      placed.push([x, y]);
      place(x, y);
    }
    return placed.length;
  };
  const groundFor = (types) => (x, y) => free(x, y) && types.includes(terrain[idx(x, y)]);
  const SOFT = [T.SNOW, T.DEEP], OPEN = [T.SNOW, T.DEEP, T.ROCK, T.SHORE, T.ASH, T.ICE];
  const res = (type, n, rect, ground = SOFT, gap = 1) => scatter(n, rect, groundFor(ground), (x, y) => placeObj(type, x, y), gap);
  const mob = (type, n, rect, ground = OPEN, gap = 2) => scatter(n, rect, groundFor(ground), (x, y) => placeNpc(type, x, y), gap);

  // trees
  res('pine_tree', 36, [62, 110, 74, 150]);
  res('pine_tree', 16, [64, 100, 86, 118]);
  res('pine_tree', 8, [108, 142, 116, 152]);
  res('fir_tree', 55, [28, 102, 56, 146]);
  res('spruce_tree', 40, [12, 76, 36, 118]);
  res('spruce_tree', 18, [12, 44, 54, 64]);
  res('cedar_tree', 18, [12, 122, 30, 148]);
  res('cedar_tree', 24, [34, 12, 54, 40]);
  res('frostwood_tree', 16, [12, 10, 52, 24]);
  res('frostwood_tree', 8, [62, 37, 130, 64], [T.ICE], 2);

  // rocks
  const STONY = [T.SNOW, T.ROCK, T.ASH, T.ICE];
  res('tin_rock', 20, [124, 122, 146, 138], STONY);
  res('coal_rock', 24, [142, 116, 166, 138], STONY);
  res('iron_rock', 20, [150, 90, 174, 116], STONY);
  res('silver_rock', 16, [156, 124, 180, 148], STONY);
  res('gold_rock', 12, [158, 76, 182, 98], STONY);
  for (const [x, y] of [[73, 41], [76, 40], [78, 43], [75, 45], [71, 44]]) if (free(x, y)) placeObj('star_rock', x, y);
  res('star_rock', 3, [78, 12, 114, 26], STONY, 3);
  res('coal_rock', 5, [72, 12, 120, 28], STONY, 2);

  // fishing
  const shoreWater = (x, y) => inb(x, y) && terrain[idx(x, y)] === T.WATER && !objAt[idx(x, y)] &&
    [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => inb(x + dx, y + dy) && !blocked(x + dx, y + dy));
  const fish = (type, n, rect, test = shoreWater) => scatter(n, rect, test, (x, y) => placeObj(type, x, y), 2);
  fish('herring_spot', 7, [86, 160, 108, 175]);
  fish('char_spot', 6, [110, 160, 140, 172]);
  fish('salmon_spot', 5, [54, 84, 64, 150]);
  const iceHole = (x, y) => free(x, y) && terrain[idx(x, y)] === T.ICE;
  fish('cod_spot', 5, [28, 146, 44, 160], iceHole);
  fish('halibut_spot', 3, [110, 38, 128, 48], iceHole);

  // foraging
  res('snowdrop_patch', 14, [76, 104, 116, 120]);
  res('snowdrop_patch', 8, [62, 128, 76, 152]);
  res('snowdrop_patch', 5, [98, 150, 132, 158], [T.SNOW, T.SHORE]);
  res('cranberry_bush', 16, [61, 98, 70, 152]);
  res('wintermint_patch', 14, [40, 102, 56, 130]);
  res('holly_bush', 16, [20, 110, 44, 142]);
  res('chestnut_tree', 12, [12, 124, 34, 148]);
  res('frostcap_ring', 14, [14, 44, 54, 66]);
  res('ginger_patch', 12, [122, 138, 162, 152], [T.SNOW, T.ROCK]);
  res('mistletoe_bough', 12, [12, 12, 34, 40]);
  res('starbloom_patch', 5, [82, 74, 110, 82]);
  res('starbloom_patch', 6, [62, 37, 130, 48], [T.ICE], 3);

  // monsters
  mob('snowling', 10, [78, 106, 114, 119]);
  mob('snowling', 6, [63, 132, 76, 150]);
  mob('gingerbread', 14, [116, 103, 142, 121]);
  mob('coal_imp', 14, [140, 116, 166, 138]);
  mob('frost_wolf', 14, [13, 84, 35, 112]);
  mob('toy_soldier', 14, [138, 43, 178, 64]);
  mob('feral_teddy', 10, [144, 28, 168, 38], [T.TILE]);
  mob('nutcracker', 4, [144, 28, 168, 38], [T.TILE]);
  mob('nutcracker', 6, [150, 15, 162, 23], [T.TILE]);
  mob('frost_wisp', 12, [13, 28, 34, 62]);
  mob('ice_golem', 12, [64, 50, 128, 64]);
  mob('yeti', 10, [62, 37, 130, 48]);
  mob('krampling', 10, [70, 17, 122, 29]);

  // dressing: forests, boulders, ice
  const dress = (kind, n, rect, ground, gap = 0, extra) => scatter(n, rect, groundFor(ground), (x, y) => placeDecor(kind, x, y, extra), gap);
  const wooded = (x, y) => free(x, y) && SOFT.includes(terrain[idx(x, y)]) && fbm(x / 8, y / 8, 301, 3) > 0.47;
  scatter(520, [10, 72, 58, 152], wooded, (x, y) => placeDecor('pine', x, y), 1);
  scatter(300, [10, 8, 56, 66], wooded, (x, y) => placeDecor('pine', x, y), 1);
  scatter(110, [62, 100, 90, 152], wooded, (x, y) => placeDecor('pine', x, y), 1);
  scatter(70, [100, 72, 124, 122], wooded, (x, y) => placeDecor('pine', x, y), 2);
  scatter(60, [98, 142, 160, 160], wooded, (x, y) => placeDecor('pine', x, y), 2);
  dress('boulder', 70, [122, 74, 184, 152], [T.SNOW, T.ROCK], 1);
  dress('boulder', 30, [136, 42, 180, 66], [T.SNOW, T.ROCK], 1);
  dress('toyjunk', 26, [138, 42, 178, 64], [T.SNOW, T.ROCK], 2);
  dress('toyjunk', 12, [144, 28, 168, 38], [T.TILE], 2);
  dress('crate', 10, [144, 28, 168, 38], [T.TILE], 2);
  dress('toyjunk', 6, [150, 15, 162, 23], [T.TILE], 2);
  dress('icespike', 90, [60, 35, 132, 66], [T.ICE], 1);
  dress('deadtree', 70, [62, 9, 130, 30], [T.ASH], 1);
  dress('boulder', 30, [62, 9, 130, 30], [T.ASH], 1);
  dress('snowman', 5, [76, 104, 116, 119], [T.SNOW], 4);
  dress('candycane', 10, [74, 112, 118, 152], [T.SNOW], 4);
  dress('bush', 60, [60, 74, 124, 160], [T.SNOW], 2, { soft: true });
  dress('stump', 14, [62, 108, 76, 150], [T.SNOW], 2);
  dress('snowpile', 80, [10, 72, 182, 160], [T.SNOW, T.DEEP], 2);
  dress('boulder', 24, [10, 8, 56, 66], [T.SNOW, T.DEEP], 2);

  // ---------------------------------------------------------------- heights
  const HW = W + 1;
  const height = new Float32Array(HW * (H + 1));
  const cliffD = new Uint8Array(N), waterD = new Uint8Array(N);
  const distanceField = (out, isSrc, max) => {
    // out[i] = steps (4-neighbour) to the nearest tile that is NOT isSrc, capped at max; 0 outside
    const q = [];
    for (let i = 0; i < N; i++) {
      if (!isSrc(i)) { out[i] = 0; continue; }
      out[i] = 255;
      const x = i % W, y = (i / W) | 0;
      if ((x > 0 && !isSrc(i - 1)) || (x < W - 1 && !isSrc(i + 1)) || (y > 0 && !isSrc(i - W)) || (y < H - 1 && !isSrc(i + W))) { out[i] = 1; q.push(i); }
    }
    for (let h = 0; h < q.length; h++) {
      const i = q[h], d = out[i];
      if (d >= max) continue;
      const x = i % W, y = (i / W) | 0;
      for (const j of [x > 0 ? i - 1 : -1, x < W - 1 ? i + 1 : -1, y > 0 ? i - W : -1, y < H - 1 ? i + W : -1]) {
        if (j >= 0 && out[j] === 255) { out[j] = d + 1; q.push(j); }
      }
    }
    for (let i = 0; i < N; i++) if (out[i] === 255) out[i] = max;
  };
  distanceField(cliffD, (i) => terrain[i] === T.CLIFF, 6);
  const wet = (i) => terrain[i] === T.WATER || terrain[i] === T.BRIDGE || terrain[i] === T.PIER;
  distanceField(waterD, wet, 3);
  // how far dry land is from water, for easing banks down to the shoreline
  const bank = new Uint8Array(N);
  distanceField(bank, (i) => !wet(i), 5);

  const tileMin = (arr, vx, vy) => {
    let m = 255;
    for (const [dx, dy] of [[-1, -1], [0, -1], [-1, 0], [0, 0]]) {
      const x = vx + dx, y = vy + dy;
      m = Math.min(m, inb(x, y) ? arr[idx(x, y)] : arr === cliffD ? 6 : 0);
    }
    return m;
  };
  for (let vy = 0; vy <= H; vy++) for (let vx = 0; vx <= W; vx++) {
    let h = 0.25 + fbm(vx / 26, vy / 26, 7, 3) * 1.7;
    // Observatory hill and the Pole's mound
    const od = dist(vx, vy, 40.5, 46.5);
    if (od < 16) h += 2.2 * (1 - od / 16) * (1 - od / 16) * 1.6;
    const pd = dist(vx, vy, POLE.x + 0.5, POLE.y + 0.5);
    if (pd < VEIL_RADIUS) h += 1.3 * (1 - pd / VEIL_RADIUS);
    // ease down to water
    let b = 255;
    for (const [dx, dy] of [[-1, -1], [0, -1], [-1, 0], [0, 0]]) { const x = vx + dx, y = vy + dy; if (inb(x, y)) b = Math.min(b, bank[idx(x, y)]); }
    if (b < 5) h = 0.06 + (h - 0.06) * Math.max(0, (b - 1) / 4);
    // frozen lake is flat
    if (dist(vx, vy, LAKE.x, LAKE.y) < LAKE.r + 2) { const k = Math.min(1, Math.max(0, (LAKE.r + 2 - dist(vx, vy, LAKE.x, LAKE.y)) / 3)); h = h * (1 - k) + 0.04 * k; }
    const wd = tileMin(waterD, vx, vy);
    if (wd > 0) h = -0.35 - wd * 0.3;
    const cd = tileMin(cliffD, vx, vy);
    if (cd > 0) h += cd * 1.25 + cd * (0.4 + noise2(vx / 2.3, vy / 2.3, 99) * 1.3);
    height[vy * HW + vx] = h;
  }
  // level the ground under buildings and the village square
  flat.push([86, 121, 106, 143]);
  for (const [x0, y0, x1, y1] of flat) {
    let sum = 0, n = 0;
    for (let vy = y0 + 1; vy <= y1; vy++) for (let vx = x0 + 1; vx <= x1; vx++) { sum += height[vy * HW + vx]; n++; }
    const lvl = sum / n;
    for (let vy = y0; vy <= y1 + 1; vy++) for (let vx = x0; vx <= x1 + 1; vx++) {
      const edge = vx === x0 || vy === y0 || vx === x1 + 1 || vy === y1 + 1;
      height[vy * HW + vx] = edge ? (height[vy * HW + vx] + lvl) / 2 : lvl;
    }
  }
  // bridges and the pier sit on the water at deck height
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const t = terrain[idx(x, y)];
    if (t !== T.BRIDGE && t !== T.PIER) continue;
    for (const [dx, dy] of [[0, 0], [1, 0], [0, 1], [1, 1]]) height[(y + dy) * HW + x + dx] = 0.18;
  }

  // ---------------------------------------------------------------- final blocking map
  for (let i = 0; i < N; i++) {
    const t = terrain[i];
    if (t === T.CLIFF) block[i] = 2;
    else if (t === T.WATER || t === T.VEIL) block[i] = Math.max(block[i], 1);
  }

  // ---------------------------------------------------------------- prune what nobody can reach
  // (the Hollow and the Assembly Hall sit behind doors that are passed by
  // using them, so they are flooded from the inside as well)
  const reach = new Uint8Array(N);
  for (const [sx, sy] of [[SPAWN.x, SPAWN.y], [96, 24], [156, 20]]) {
    for (const [x, y] of floodWithin({ block }, sx, sy, N)) reach[idx(x, y)] = 1;
  }
  const touches = (o) => {
    for (let y = o.y - 1; y <= o.y + o.h; y++) for (let x = o.x - 1; x <= o.x + o.w; x++) {
      const side = (x === o.x - 1 || x === o.x + o.w) !== (y === o.y - 1 || y === o.y + o.h);
      if (side && inb(x, y) && reach[idx(x, y)]) return true;
    }
    return false;
  };
  objects = objects.filter((o) => {
    if (!o.res || touches(o)) return true;
    for (let j = 0; j < o.h; j++) for (let i2 = 0; i2 < o.w; i2++) { const i = idx(o.x + i2, o.y + j); objAt[i] = 0; if (terrain[i] !== T.WATER) block[i] = 0; }
    return false;
  });
  objects.forEach((o, i) => { o.id = i; for (let j = 0; j < o.h; j++) for (let i2 = 0; i2 < o.w; i2++) objAt[idx(o.x + i2, o.y + j)] = i + 1; });
  npcs = npcs.filter((n) => n.type === 'santa' || reach[idx(n.x, n.y)]);
  npcs.forEach((n, i) => { n.id = i; });

  const world = {
    w: W, h: H, terrain, block, area, objAt, height, objects, decor, buildings, npcs,
    idx,
    blocked: (x, y) => x < 0 || y < 0 || x >= W || y >= H || block[y * W + x] > 0,
    tall: (x, y) => x < 0 || y < 0 || x >= W || y >= H || block[y * W + x] === 2,
    areaAt: (x, y) => AREAS[area[y * W + x]] || AREAS[0],
    objectAt: (x, y) => (x < 0 || y < 0 || x >= W || y >= H ? null : objects[objAt[y * W + x] - 1] || null),
    heightAt: (fx, fy) => { // bilinear, fx/fy in tile units
      const x = Math.max(0, Math.min(W - 0.001, fx)), y = Math.max(0, Math.min(H - 0.001, fy));
      const x0 = Math.floor(x), y0 = Math.floor(y), u = x - x0, v = y - y0;
      const a = height[y0 * HW + x0], b = height[y0 * HW + x0 + 1], c = height[(y0 + 1) * HW + x0], d = height[(y0 + 1) * HW + x0 + 1];
      return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
    },
    buildingAt: (x, y) => buildings.find((b) => x >= b.x && y >= b.y && x < b.x + b.w && y < b.y + b.h) || null,
  };
  return world;
}

export const isVeil = (world, x, y) => x >= 0 && y >= 0 && x < W && y < H && world.terrain[y * W + x] === T.VEIL;
