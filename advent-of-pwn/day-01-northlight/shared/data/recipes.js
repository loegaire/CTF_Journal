// Everything you can make, grouped by where you make it.
//
// station: furnace | anvil | range | cauldron | altar | loom | knife
//   ("knife" recipes are made anywhere, by using a whittling knife)
// skill/lvl/xp: null skill means no skill is involved (the tailor helps)
// in:  [[itemId, qty], ...]   out: [itemId, qty]
// burn: for cooking, the level at which you stop burning it

import { TIERS, METALS, WOODS, WEAVES, HIDES, FISH } from './items.js';

export const RECIPES = [];
const add = (r) => { r.id = RECIPES.length; r.ticks = r.ticks || 4; RECIPES.push(r); };

// ---------------------------------------------------------------- smithing
const COAL = [0, 1, 1, 2, 2];
const BAR_XP = [8, 16, 26, 40, 58];
const SMITH_XP = [10, 20, 32, 50, 72]; // per bar hammered
METALS.forEach((m, t) => {
  const L = TIERS[t];
  const ins = [[`${m.key}_ore`, 1]];
  if (COAL[t]) ins.push(['coal', COAL[t]]);
  add({ station: 'furnace', skill: 'smithing', lvl: L, xp: BAR_XP[t], in: ins, out: [`${m.key}_bar`, 1], group: 'Bars' });
});
METALS.forEach((m, t) => {
  const L = TIERS[t], bar = `${m.key}_bar`;
  const piece = (suffix, plus, bars) => add({ station: 'anvil', skill: 'smithing', lvl: Math.min(50, L + plus), xp: SMITH_XP[t] * bars, in: [[bar, bars]], out: [`${m.key}_${suffix}`, 1], group: m.name });
  piece('hatchet', 0, 1);
  piece('pickaxe', 1, 1);
  piece('sword', 2, 2);
  piece('helm', 3, 2);
  piece('shield', 5, 2);
  piece('greaves', 6, 3);
  piece('plate', 8, 4);
});

// ---------------------------------------------------------------- fletching
const LOG_XP = [10, 18, 30, 46, 66]; // per log whittled
add({ station: 'knife', skill: 'fletching', lvl: 3, xp: 14, in: [['pine_logs', 1]], out: ['fishing_rod', 1], group: 'Pine' });
WOODS.forEach((w, t) => {
  const L = TIERS[t], logs = `${w.key}_logs`;
  add({ station: 'knife', skill: 'fletching', lvl: L, xp: LOG_XP[t] * 2, in: [[logs, 2]], out: [`${w.key}_bow`, 1], group: w.name });
  add({ station: 'knife', skill: 'fletching', lvl: Math.min(50, L + 3), xp: LOG_XP[t] * 2, in: [[logs, 2]], out: [`${w.key}_staff_blank`, 1], group: w.name });
});

// ---------------------------------------------------------------- enchanting
const REAGENT_XP = [8, 15, 25, 38, 55]; // per reagent bound
WEAVES.forEach((w, t) => {
  const L = TIERS[t];
  const extra = t >= 4 ? [['frost_shard', 1]] : t >= 2 ? [['glimmer_dust', 1]] : [];
  add({ station: 'altar', skill: 'enchanting', lvl: L, xp: REAGENT_XP[t] * 4, in: [[`${WOODS[t].key}_staff_blank`, 1], [w.reagent, 3], ...extra], out: [`${w.key}_staff`, 1], group: w.name });
  add({ station: 'altar', skill: 'enchanting', lvl: Math.min(50, L + 2), xp: REAGENT_XP[t] * 2, in: [['silk', 1], [w.reagent, 2], ...extra], out: [`${w.key}_hat`, 1], group: w.name });
  add({ station: 'altar', skill: 'enchanting', lvl: Math.min(50, L + 4), xp: REAGENT_XP[t] * 3, in: [['silk', 2], [w.reagent, 3], ...extra], out: [`${w.key}_skirt`, 1], group: w.name });
  add({ station: 'altar', skill: 'enchanting', lvl: Math.min(50, L + 6), xp: REAGENT_XP[t] * 4, in: [['silk', 3], [w.reagent, 4], ...extra], out: [`${w.key}_robe`, 1], group: w.name });
});
add({ station: 'altar', skill: 'enchanting', lvl: 12, xp: 70,  in: [['holly', 3], ['thread', 1]], out: ['holly_charm', 1], group: 'Charms' });
add({ station: 'altar', skill: 'enchanting', lvl: 18, xp: 120, in: [['wolf_fang', 2], ['thread', 1]], out: ['fang_charm', 1], group: 'Charms' });
add({ station: 'altar', skill: 'enchanting', lvl: 28, xp: 260, in: [['glimmer_dust', 3], ['silver_bar', 1]], out: ['glimmer_charm', 1], group: 'Charms' });
add({ station: 'altar', skill: 'enchanting', lvl: 42, xp: 600, in: [['starbloom', 3], ['frost_shard', 2], ['gold_bar', 1]], out: ['star_charm', 1], group: 'Charms' });

// ---------------------------------------------------------------- cooking
const COOK_XP = [15, 30, 50, 75, 105];
FISH.forEach((f, t) => {
  add({ station: 'range', skill: 'cooking', lvl: TIERS[t], xp: COOK_XP[t], in: [[`raw_${f.key}`, 1]], out: [f.key, 1], burn: TIERS[t] + 14, burnt: 'burnt_fish', group: 'Fish' });
});
add({ station: 'range', skill: 'cooking', lvl: 5,  xp: 22,  in: [['cocoa_mix', 1]], out: ['hot_cocoa', 1], group: 'Treats' });
add({ station: 'range', skill: 'cooking', lvl: 15, xp: 30,  in: [['chestnuts', 1]], out: ['roast_chestnuts', 1], burn: 30, burnt: null, group: 'Treats' });
add({ station: 'range', skill: 'cooking', lvl: 35, xp: 130, in: [['flour', 1], ['cranberries', 2], ['chestnuts', 2]], out: ['figgy_pudding', 1], group: 'Treats', ticks: 6 });

// ---------------------------------------------------------------- herblore
const brew = (lvl, xp, out, ...ins) => add({ station: 'cauldron', skill: 'herblore', lvl, xp, in: [['vial', 1], ...ins], out: [out, 1], group: 'Brews' });
brew(1, 20, 'snowdrop_tea', ['snowdrop', 2]);
brew(5, 32, 'cranberry_cordial', ['cranberries', 2]);
brew(10, 45, 'mint_tonic', ['wintermint', 2]);
brew(15, 60, 'chestnut_stout', ['chestnuts', 2], ['ember', 1]);
brew(20, 78, 'frostcap_elixir', ['frostcap', 2]);
brew(25, 96, 'gatherers_glogg', ['gingerroot', 1], ['cranberries', 2]);
brew(28, 110, 'hearthfire_tonic', ['gingerroot', 1], ['ember', 2]);
brew(32, 130, 'mistletoe_mend', ['mistletoe', 2], ['wolf_fang', 1]);
brew(40, 180, 'starlight_draught', ['starbloom', 1], ['frost_shard', 1]);

// ---------------------------------------------------------------- tailoring (no skill; Thimble's bench)
HIDES.forEach((h, t) => {
  if (!h.hide) return;
  add({ station: 'loom', skill: null, lvl: 0, xp: 0, in: [[h.hide, 2], ['thread', 1]], out: [`${h.key}_hood`, 1], group: h.name });
  add({ station: 'loom', skill: null, lvl: 0, xp: 0, in: [[h.hide, 3], ['thread', 2]], out: [`${h.key}_leggings`, 1], group: h.name });
  add({ station: 'loom', skill: null, lvl: 0, xp: 0, in: [[h.hide, 4], ['thread', 2]], out: [`${h.key}_tunic`, 1], group: h.name });
});

export const recipesFor = (station) => RECIPES.filter((r) => r.station === station);

export const STATION_TITLES = {
  furnace: 'What would you like to smelt?',
  anvil: 'What would you like to smith?',
  range: 'What would you like to cook?',
  cauldron: 'What would you like to brew?',
  altar: 'What would you like to enchant?',
  loom: 'What would you like to tailor?',
  knife: 'What would you like to whittle?',
};

// The animation and sound an elf uses at each station.
export const STATION_FX = {
  furnace: ['craft', 'smelt'], anvil: ['craft', 'hammer'], range: ['craft', 'cook'], cauldron: ['craft', 'brew'],
  altar: ['cast', 'enchant'], loom: ['craft', 'sew'], knife: ['craft', 'fletch'],
};

// ---------------------------------------------------------------- shops
// stock: [itemId, price]. Every shop buys anything at 40% of value.
export const SHOPS = {
  general: {
    name: "Bauble's Baubles",
    stock: [['tin_hatchet', 16], ['tin_pickaxe', 16], ['knife', 8], ['fishing_rod', 12], ['vial', 2], ['cocoa_mix', 6], ['flour', 4], ['thread', 4], ['candy_cane', 5]],
  },
  tailor: {
    name: "Thimble's Needle & Thread",
    stock: [['thread', 4], ['silk', 10], ['elfcloth_hood', 18], ['elfcloth_tunic', 36], ['elfcloth_leggings', 27]],
  },
  fish: {
    name: "Finn's Tackle",
    stock: [['fishing_rod', 12], ['herring', 8], ['cocoa_mix', 6]],
  },
  mine: {
    name: "Coalbert's Diggings",
    stock: [['tin_pickaxe', 16], ['coal', 20], ['tin_ore', 12]],
  },
  herbs: {
    name: "Nutmeg's Apothecary",
    stock: [['vial', 2], ['snowdrop', 8], ['snowdrop_tea', 24]],
  },
};

export const SELL_RATE = 0.4;
