// Every item in the game. Built from tier tables so the three combat
// trades stay in step with each other.
//
// icon:  [template, primaryColor, secondaryColor?]  drawn by client/ui/icons.js
// vis:   [kind, color, accent?]                     how it looks worn on an elf
// equip: { slot, style, acc, pow, def, req:{skill:level}, two?, speed?, range? }

export const TIERS = [1, 10, 20, 30, 40];

export const METALS = [
  { key: 'tin',    name: 'Tin',       color: '#b9c6cf' },
  { key: 'iron',   name: 'Iron',      color: '#7b848f' },
  { key: 'silver', name: 'Silver',    color: '#e6eef4' },
  { key: 'gold',   name: 'Gold',      color: '#f0c330' },
  { key: 'star',   name: 'Starmetal', color: '#7fe3ea' },
];

export const WOODS = [
  { key: 'pine',      name: 'Pine',      color: '#c9a264' },
  { key: 'fir',       name: 'Fir',       color: '#a97c44' },
  { key: 'spruce',    name: 'Spruce',    color: '#dcc698' },
  { key: 'cedar',     name: 'Cedar',     color: '#a44e34' },
  { key: 'frostwood', name: 'Frostwood', color: '#a9d9f0' },
];

export const WEAVES = [ // magic tiers
  { key: 'flurry',   name: 'Flurry',   color: '#cfe6ff', reagent: 'snowdrop' },
  { key: 'sleet',    name: 'Sleet',    color: '#93bfe8', reagent: 'holly' },
  { key: 'frost',    name: 'Frost',    color: '#5a9ee6', reagent: 'frostcap' },
  { key: 'blizzard', name: 'Blizzard', color: '#3966d6', reagent: 'mistletoe' },
  { key: 'aurora',   name: 'Aurora',   color: '#62e8c0', reagent: 'starbloom' },
];

export const HIDES = [ // ranged tiers
  { key: 'elfcloth', name: 'Elfcloth',     color: '#4cae4c', hide: null },
  { key: 'wolfhide', name: 'Wolfhide',     color: '#6f9460', hide: 'wolf_pelt' },
  { key: 'plush',    name: 'Plush',        color: '#35a06a', hide: 'plush_hide' },
  { key: 'yeti',     name: 'Yeti-fur',     color: '#a5d8ae', hide: 'yeti_fur' },
  { key: 'krampus',  name: 'Krampus-hide', color: '#1f6b3c', hide: 'krampus_hide' },
];

const W_ACC = [8, 18, 30, 44, 60];
const W_POW = [6, 14, 24, 36, 50];
const PLATE = { helm: [4, 8, 13, 19, 26], plate: [10, 20, 32, 46, 62], greaves: [7, 14, 22, 32, 43], shield: [6, 12, 19, 27, 36] };

export const ITEMS = {};
const add = (id, def) => { ITEMS[id] = { id, value: 1, ...def }; return ITEMS[id]; };

// ---------------------------------------------------------------- basics
add('coins', { name: 'Coins', stack: true, value: 1, icon: ['coin', '#f2c230'], desc: 'Chocolate on the inside. Probably.' });
add('knife', { name: 'Whittling knife', value: 8, icon: ['knife', '#cfd6dc', '#8a5a34'], tool: 'knife', desc: 'For fletching bows and staff blanks out of logs.', act: 'Fletch' });
add('fishing_rod', { name: 'Fishing rod', value: 12, icon: ['rod', '#b98a50'], tool: 'rod', desc: 'A springy rod and a hopeful length of line.' });
add('vial', { name: 'Vial of snowmelt', value: 2, icon: ['potion', '#dff3ff'], desc: 'Clean meltwater. The start of every brew.' });
add('cocoa_mix', { name: 'Cocoa mix', value: 6, icon: ['sack', '#7a4a2a'], desc: 'Just add a stove.' });
add('flour', { name: 'Flour', value: 4, icon: ['sack', '#f2ead8'], desc: 'Finely milled and slightly everywhere.' });
add('silk', { name: 'Bolt of snow-silk', value: 10, icon: ['cloth', '#e8f2ff'], desc: 'Cool to the touch. Takes an enchantment well.' });
add('thread', { name: 'Spool of thread', value: 4, icon: ['thread', '#d8392b'], desc: 'Strong red thread.' });

// ---------------------------------------------------------------- raw materials
const LOG_VAL = [4, 9, 18, 34, 60];
WOODS.forEach((w, t) => {
  add(`${w.key}_logs`, { name: `${w.name} logs`, value: LOG_VAL[t], icon: ['log', w.color], desc: `Logs cut from a ${w.name.toLowerCase()} tree.` });
});

const ORE_VAL = [5, 12, 22, 40, 70];
METALS.forEach((m, t) => {
  add(`${m.key}_ore`, { name: `${m.name} ore`, value: ORE_VAL[t], icon: ['ore', m.color], desc: `A lump of ${m.name.toLowerCase()} ore. Needs smelting.` });
  add(`${m.key}_bar`, { name: `${m.name} bar`, value: Math.round(ORE_VAL[t] * 1.6 + (t ? 8 : 0)), icon: ['bar', m.color], desc: `A bar of ${m.name.toLowerCase()}, ready for the anvil.` });
});
add('coal', { name: 'Coal', value: 8, icon: ['ore', '#2b2b30'], desc: 'Fuel for the furnace. Also a traditional gift.' });

const FORAGE = [
  ['snowdrop', 'Snowdrop', 3, ['flower', '#ffffff', '#6fbf5f'], 'A small white flower that blooms through the snow.'],
  ['cranberries', 'Cranberries', 4, ['berries', '#c8253a', '#3f8f3f'], 'Tart, red and very festive.'],
  ['wintermint', 'Wintermint', 6, ['leaf', '#5fd0a0'], 'Smells like a cold morning.'],
  ['holly', 'Holly sprig', 9, ['berries', '#e02a2a', '#1f6b2f'], 'Prickly leaves, bright berries.'],
  ['chestnuts', 'Chestnuts', 8, ['nuts', '#7a4a2a'], 'Begging to be roasted.'],
  ['frostcap', 'Frostcap', 16, ['mushroom', '#7fc4ff', '#e8f4ff'], 'A pale blue mushroom, cold as an icicle.'],
  ['gingerroot', 'Gingerroot', 18, ['root', '#d8a05a'], 'Knobbly, warming and sharp.'],
  ['mistletoe', 'Mistletoe', 28, ['sprig', '#7fc46f', '#ffffff'], 'Hang it high.'],
  ['starbloom', 'Starbloom', 50, ['flower', '#fff2a0', '#62e8c0'], 'A flower that only opens under the Northlight.'],
];
for (const [id, name, value, icon, desc] of FORAGE) add(id, { name, value, icon, desc });

// ---------------------------------------------------------------- fish & food
export const FISH = [
  { key: 'herring', name: 'Herring', heal: 4,  color: '#a9c4d6' },
  { key: 'char',    name: 'Arctic char', heal: 7,  color: '#e89a7a' },
  { key: 'cod',     name: 'Cod',     heal: 10,  color: '#b8b890' },
  { key: 'salmon',  name: 'Salmon',  heal: 14, color: '#f08a70' },
  { key: 'halibut', name: 'Halibut', heal: 18, color: '#8a9a7a' },
];
const FISH_VAL = [4, 9, 18, 32, 55];
FISH.forEach((f, t) => {
  add(`raw_${f.key}`, { name: `Raw ${f.name.toLowerCase()}`, value: FISH_VAL[t], icon: ['fish', f.color, 'raw'], desc: 'It would be better cooked.' });
  add(f.key, { name: f.name, value: Math.round(FISH_VAL[t] * 1.5), icon: ['fish', f.color, 'cooked'], food: { heal: f.heal }, desc: `Cooked ${f.name.toLowerCase()}. Heals ${f.heal}.` });
});
add('burnt_fish', { name: 'Burnt fish', value: 0, icon: ['fish', '#2a2a2a', 'burnt'], desc: 'Oops.' });
add('roast_chestnuts', { name: 'Roast chestnuts', value: 14, icon: ['nuts', '#b06a3a'], food: { heal: 5 }, desc: 'Hot from the fire. Heals 5.' });
add('hot_cocoa', { name: 'Hot cocoa', value: 12, icon: ['mug', '#7a4a2a'], food: { heal: 5, warm: 800, drink: true }, desc: 'Heals 5 and keeps the cold off for a while.' });
add('figgy_pudding', { name: 'Figgy pudding', value: 70, icon: ['pudding', '#5a3020'], food: { heal: 22 }, desc: 'Dense, rich and worth singing about. Heals 22.' });
add('gingerbread', { name: 'Gingerbread', value: 5, icon: ['cookie', '#b9783a'], food: { heal: 4 }, desc: 'It stopped running. Heals 4.' });
add('candy_cane', { name: 'Candy cane', value: 5, icon: ['cane', '#e02a2a'], food: { heal: 2 }, desc: 'Minty. Heals 2.' });
add('sugar_plum', { name: 'Sugar plum', value: 12, icon: ['gumdrop', '#9a4ac8'], food: { heal: 6 }, desc: 'Visions of these may dance in your head. Heals 6.' });
add('walnut', { name: 'Walnut', value: 6, icon: ['nuts', '#9a7a4a'], food: { heal: 3 }, desc: 'Pre-cracked. Heals 3.' });

// ---------------------------------------------------------------- potions
// effect: [kind, magnitude, durationTicks]
const POTIONS = [
  ['snowdrop_tea', 'Snowdrop tea', 10, '#f4ffe8', ['warm', 0, 600], 'Keeps the cold off for a few minutes.'],
  ['cranberry_cordial', 'Cranberry cordial', 18, '#d8392b', ['melee', 0.12, 600], 'Sharpens your Melee for a while.'],
  ['mint_tonic', 'Mint tonic', 24, '#3fae4a', ['ranged', 0.12, 600], 'Steadies your Ranged for a while.'],
  ['chestnut_stout', 'Chestnut stout', 30, '#8a5a34', ['defense', 0.15, 600], 'Thickens your Defense for a while.'],
  ['frostcap_elixir', 'Frostcap elixir', 40, '#4a8fe0', ['magic', 0.12, 600], 'Clears your head for Magic for a while.'],
  ['gatherers_glogg', "Gatherer's glögg", 50, '#e0a03a', ['gather', 0.15, 1000], 'Makes gathering quicker for a while.'],
  ['hearthfire_tonic', 'Hearthfire tonic', 60, '#ff7a2a', ['warm', 0, 2400], 'Keeps the cold off for a good long time.'],
  ['mistletoe_mend', 'Mistletoe mend', 80, '#f2a0c0', ['regen', 1, 200], 'Slowly knits your wounds for a minute.'],
  ['starlight_draught', 'Starlight draught', 140, '#fff2a0', ['all', 0.12, 800], 'Lifts Melee, Ranged, Magic and Defense together.'],
];
for (const [id, name, value, color, effect, desc] of POTIONS) add(id, { name, value, icon: ['potion', color], potion: { effect }, desc });

// ---------------------------------------------------------------- monster drops
add('gumdrop', { name: 'Gumdrop button', value: 3, icon: ['gumdrop', '#3fae4a'], desc: 'Popped off a runaway gingerbread.' });
add('ember', { name: 'Imp ember', value: 10, icon: ['ember', '#ff7a2a'], desc: 'Still warm. Stays warm.' });
add('wolf_pelt', { name: 'Frost wolf pelt', value: 14, icon: ['pelt', '#c8d4dc'], desc: 'Thick and silver-grey. The tailor can use this.' });
add('wolf_fang', { name: 'Wolf fang', value: 12, icon: ['fang', '#f4f4ea'], desc: 'Sharp. Handle by the blunt end.' });
add('cog', { name: 'Brass cog', value: 9, icon: ['cog', '#c8a040'], desc: 'It still twitches a little.' });
add('plush_hide', { name: 'Plush hide', value: 24, icon: ['pelt', '#a9743a'], desc: 'Soft teddy-bear fur with one button eye still attached.' });
add('glimmer_dust', { name: 'Glimmer dust', value: 26, icon: ['dust', '#b9f2ff'], desc: 'What a wisp leaves behind.' });
add('frost_shard', { name: 'Frost shard', value: 40, icon: ['shard', '#9fe0ff'], desc: 'Ice that refuses to melt.' });
add('yeti_fur', { name: 'Yeti fur', value: 46, icon: ['pelt', '#f2f6fa'], desc: 'Extremely warm. Smells like a wet rug.' });
add('krampus_hide', { name: 'Krampling hide', value: 60, icon: ['pelt', '#3a2a2a'], desc: 'Coarse, dark and tough as bark.' });

// ---------------------------------------------------------------- tools
METALS.forEach((m, t) => {
  add(`${m.key}_hatchet`, { name: `${m.name} hatchet`, value: 16 + t * t * 40, icon: ['hatchet', m.color], tool: 'hatchet', tier: t, req: { woodcutting: TIERS[t] }, desc: `A ${m.name.toLowerCase()} hatchet for felling trees.` });
  add(`${m.key}_pickaxe`, { name: `${m.name} pickaxe`, value: 16 + t * t * 40, icon: ['pickaxe', m.color], tool: 'pickaxe', tier: t, req: { mining: TIERS[t] }, desc: `A ${m.name.toLowerCase()} pickaxe for mining.` });
});

// ---------------------------------------------------------------- melee (red): smithing
METALS.forEach((m, t) => {
  const L = TIERS[t], v = 20 + t * t * 55;
  add(`${m.key}_sword`, { name: `${m.name} sword`, value: v, icon: ['sword', m.color], vis: ['sword', m.color],
    equip: { slot: 'weapon', style: 'melee', acc: W_ACC[t], pow: W_POW[t], def: 0, speed: 6, range: 1, req: { melee: L } }, desc: `A ${m.name.toLowerCase()} shortsword.` });
  add(`${m.key}_shield`, { name: `${m.name} shield`, value: v, icon: ['shield', m.color, '#d8392b'], vis: ['shield', m.color, '#d8392b'],
    equip: { slot: 'shield', style: 'melee', acc: 0, pow: 0, def: PLATE.shield[t], req: { defense: L } }, desc: 'A round shield with a red boss.' });
  add(`${m.key}_helm`, { name: `${m.name} helm`, value: v, icon: ['helm', m.color, '#d8392b'], vis: ['helm', m.color, '#d8392b'],
    equip: { slot: 'head', style: 'melee', acc: 0, pow: 0, def: PLATE.helm[t], req: { defense: L } }, desc: 'A helm with a red plume.' });
  add(`${m.key}_plate`, { name: `${m.name} plate`, value: Math.round(v * 2), icon: ['plate', m.color, '#d8392b'], vis: ['plate', m.color, '#d8392b'],
    equip: { slot: 'body', style: 'melee', acc: 0, pow: [1, 2, 3, 4, 6][t], def: PLATE.plate[t], req: { defense: L } }, desc: 'A breastplate over a red gambeson.' });
  add(`${m.key}_greaves`, { name: `${m.name} greaves`, value: Math.round(v * 1.5), icon: ['greaves', m.color, '#d8392b'], vis: ['greaves', m.color, '#d8392b'],
    equip: { slot: 'legs', style: 'melee', acc: 0, pow: 0, def: PLATE.greaves[t], req: { defense: L } }, desc: 'Leg armour with red straps.' });
});

// ---------------------------------------------------------------- ranged (green): fletching + tailoring
WOODS.forEach((w, t) => {
  const L = TIERS[t], v = 18 + t * t * 50;
  add(`${w.key}_bow`, { name: `${w.name} bow`, value: v, icon: ['bow', w.color], vis: ['bow', w.color],
    equip: { slot: 'weapon', style: 'ranged', acc: W_ACC[t], pow: Math.round(W_POW[t] * 0.9), def: 0, speed: 7, range: 7, two: true, req: { ranged: L } }, desc: `A bow of ${w.name.toLowerCase()}. It never seems to run out of arrows.` });
  add(`${w.key}_staff_blank`, { name: `Carved ${w.name.toLowerCase()} staff`, value: Math.round(v * 0.6), icon: ['staff', w.color], desc: 'A staff blank, waiting for an enchantment at a Northlight stone.' });
});
HIDES.forEach((h, t) => {
  const L = TIERS[t], v = 18 + t * t * 45, d = (k) => Math.round(PLATE[k][t] * 0.6);
  add(`${h.key}_hood`, { name: `${h.name} hood`, value: v, icon: ['hood', h.color], vis: ['hood', h.color],
    equip: { slot: 'head', style: 'ranged', acc: [1, 2, 3, 4, 6][t], pow: 0, def: d('helm'), req: { ranged: L } }, desc: 'A pointed ranger hood.' });
  add(`${h.key}_tunic`, { name: `${h.name} tunic`, value: v * 2, icon: ['tunic', h.color], vis: ['tunic', h.color],
    equip: { slot: 'body', style: 'ranged', acc: [2, 4, 6, 9, 12][t], pow: 0, def: d('plate'), req: { ranged: L } }, desc: 'A belted green tunic.' });
  add(`${h.key}_leggings`, { name: `${h.name} leggings`, value: Math.round(v * 1.5), icon: ['leggings', h.color], vis: ['leggings', h.color],
    equip: { slot: 'legs', style: 'ranged', acc: [1, 3, 4, 6, 8][t], pow: 0, def: d('greaves'), req: { ranged: L } }, desc: 'Quiet in the snow.' });
});

// ---------------------------------------------------------------- magic (blue): enchanting
WEAVES.forEach((w, t) => {
  const L = TIERS[t], v = 22 + t * t * 55, d = (k) => Math.round(PLATE[k][t] * 0.35);
  add(`${w.key}_staff`, { name: `${w.name} staff`, value: v, icon: ['gemstaff', WOODS[t].color, w.color], vis: ['staff', WOODS[t].color, w.color],
    equip: { slot: 'weapon', style: 'magic', acc: W_ACC[t], pow: Math.round(W_POW[t] * 1.1), def: 0, speed: 8, range: 6, two: true, req: { magic: L } }, desc: `Casts ${w.name.toLowerCase()} bolts. No runes required.` });
  add(`${w.key}_hat`, { name: `${w.name} hat`, value: v, icon: ['wizhat', w.color], vis: ['wizhat', w.color],
    equip: { slot: 'head', style: 'magic', acc: [1, 2, 3, 5, 7][t], pow: 0, def: d('helm'), req: { magic: L } }, desc: 'Tall, pointed and faintly sparkling.' });
  add(`${w.key}_robe`, { name: `${w.name} robe`, value: v * 2, icon: ['robe', w.color], vis: ['robe', w.color],
    equip: { slot: 'body', style: 'magic', acc: [2, 4, 7, 10, 14][t], pow: [1, 2, 3, 5, 7][t], def: d('plate'), req: { magic: L } }, desc: 'A robe of enchanted snow-silk.' });
  add(`${w.key}_skirt`, { name: `${w.name} skirt`, value: Math.round(v * 1.5), icon: ['skirt', w.color], vis: ['skirt', w.color],
    equip: { slot: 'legs', style: 'magic', acc: [1, 3, 5, 7, 9][t], pow: 0, def: d('greaves'), req: { magic: L } }, desc: 'The bottom half of a robe.' });
});

// ---------------------------------------------------------------- charms and oddities
add('peppermint_stick', { name: 'Peppermint stick', value: 2, icon: ['cane', '#3fae4a'], vis: ['stick', '#f4f4f4', '#3fae4a'],
  equip: { slot: 'weapon', style: 'melee', acc: 3, pow: 2, def: 0, speed: 6, range: 1, req: {} }, desc: 'Surprisingly sturdy. Every elf starts somewhere.' });
add('holly_charm', { name: 'Holly charm', value: 60, icon: ['charm', '#e02a2a', '#1f6b2f'], vis: ['charm', '#e02a2a'],
  equip: { slot: 'neck', style: 'all', acc: 0, pow: 0, def: 5, req: {} }, desc: 'A sprig of holly that turns blows aside.' });
add('fang_charm', { name: 'Fang charm', value: 110, icon: ['charm', '#f4f4ea', '#8a5a34'], vis: ['charm', '#f4f4ea'],
  equip: { slot: 'neck', style: 'all', acc: 4, pow: 3, def: 0, req: {} }, desc: 'A wolf fang on a cord. You hit a little harder.' });
add('glimmer_charm', { name: 'Glimmer charm', value: 260, icon: ['charm', '#b9f2ff', '#e6eef4'], vis: ['charm', '#b9f2ff'],
  equip: { slot: 'neck', style: 'all', acc: 7, pow: 5, def: 3, req: {} }, desc: 'Wisp-light caught in silver.' });
add('star_charm', { name: 'Star charm', value: 700, icon: ['charm', '#fff2a0', '#f0c330'], vis: ['charm', '#fff2a0'],
  equip: { slot: 'neck', style: 'all', acc: 11, pow: 8, def: 7, req: {} }, desc: 'A starbloom sealed in gold. It hums near the Veil.' });
add('pips_feather', { name: "Pip's feather", value: 1, icon: ['feather', '#2a2f3a'], vis: ['charm', '#2a2f3a'],
  equip: { slot: 'neck', style: 'all', acc: 0, pow: 0, def: 1, req: {}, perk: 'fishing' }, desc: 'A lucky penguin feather. Fish seem to bite more often.' });
add('birch_switch', { name: "Krampus' birch switch", value: 900, icon: ['switch', '#6a4a3a'], vis: ['stick', '#6a4a3a', '#3a2a2a'],
  equip: { slot: 'weapon', style: 'melee', acc: 66, pow: 54, def: 0, speed: 5, range: 1, req: { melee: 40 } }, desc: 'A bundle of birch twigs. It stings like a guilty conscience.' });
add('bellringer_cap', { name: "Bellringer's cap", value: 1, icon: ['santahat', '#d8392b'], vis: ['santahat', '#d8392b'],
  equip: { slot: 'head', style: 'all', acc: 3, pow: 3, def: 12, req: {} }, desc: 'Red, with a white trim and a bell on the end. You earned this.' });
add('homeward_bell', { name: 'Homeward bell', value: 1, icon: ['bell', '#f0c330'], act: 'Ring', desc: 'Ring it and the village hearth calls you home.' });

// ---------------------------------------------------------------- quest items
add('naughty_list', { name: 'The Naughty List', value: 0, quest: true, icon: ['scroll', '#f2ead8', '#d8392b'], desc: 'It is longer than you expected, and a bit singed.' });
add('toyworks_key', { name: 'Toyworks key', value: 0, quest: true, icon: ['key', '#c8a040'], desc: 'Opens the assembly hall of the Old Toyworks.' });
add('winding_key', { name: 'Master winding key', value: 0, quest: true, icon: ['key', '#f0c330'], desc: 'One turn winds every toy in the works. Or unwinds them.' });
add('star_lens', { name: 'Star lens', value: 0, quest: true, icon: ['lens', '#b9f2ff', '#e6eef4'], desc: 'Glimmer dust and clear ice in a silver frame.' });
add('yule_bell', { name: 'The Yule Bell', value: 0, quest: true, icon: ['bell', '#f6d860'], desc: 'The great bell of Hollyhearth. Heavier than it looks.' });

// ---------------------------------------------------------------- helpers
export const item = (id) => ITEMS[id];
export const itemName = (id) => (ITEMS[id] ? ITEMS[id].name : id);

export function itemActions(id) {
  const it = ITEMS[id];
  if (!it) return [];
  const acts = [];
  if (it.equip) acts.push(it.equip.slot === 'weapon' || it.equip.slot === 'shield' ? 'Wield' : 'Wear');
  if (it.food) acts.push(it.food.drink ? 'Drink' : 'Eat');
  if (it.potion) acts.push('Drink');
  if (it.act) acts.push(it.act);
  return acts;
}

export const SLOTS = ['head', 'neck', 'body', 'weapon', 'shield', 'legs'];
export const SLOT_NAMES = { head: 'Head', neck: 'Charm', body: 'Body', weapon: 'Weapon', shield: 'Shield', legs: 'Legs' };
