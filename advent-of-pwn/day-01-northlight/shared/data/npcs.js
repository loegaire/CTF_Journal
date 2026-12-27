// Monsters and townsfolk.
//
// Monster fields
//   lvl      combat level shown to players
//   hp       hitpoints
//   att/def  accuracy and defence levels, defBonus adds armour
//   maxHit   biggest hit
//   speed    ticks between its attacks
//   style    melee | ranged | magic  (the combat triangle keys off this)
//   range    attack reach in tiles
//   aggro    tiles at which it attacks unprovoked (0 = passive)
//   respawn  ticks before it comes back
//   wander   tiles it strays from home while idle
//   drops    [itemId, min, max, chance]
//
// Triangle: melee beats ranged, ranged beats magic, magic beats melee.

export const NPCS = {
  // ------------------------------------------------------------ monsters
  snowling: {
    name: 'Snowling', lvl: 2, hp: 6, att: 1, def: 1, maxHit: 1, speed: 7, style: 'melee', range: 1, aggro: 0, respawn: 50, wander: 4,
    model: 'snowling', examine: 'A snowball with opinions.',
    drops: [['coins', 1, 5, 0.7], ['candy_cane', 1, 1, 0.14], ['snowdrop', 1, 1, 0.12]],
  },
  gingerbread: {
    name: 'Runaway gingerbread', lvl: 4, hp: 10, att: 3, def: 2, maxHit: 2, speed: 6, style: 'melee', range: 1, aggro: 0, respawn: 60, wander: 5,
    model: 'gingerbread', examine: 'Run, run, as fast as you can. It did.',
    drops: [['gingerbread', 1, 1, 0.55], ['gumdrop', 1, 2, 0.45], ['coins', 2, 8, 0.6]],
  },
  coal_imp: {
    name: 'Coal imp', lvl: 8, hp: 17, att: 8, def: 5, maxHit: 3, speed: 7, style: 'magic', range: 4, aggro: 0, respawn: 70, wander: 4,
    model: 'imp', examine: 'Soot, spite and a pair of glowing eyes.',
    drops: [['coal', 1, 2, 0.5], ['ember', 1, 1, 0.4], ['coins', 4, 14, 0.6]],
  },
  frost_wolf: {
    name: 'Frost wolf', lvl: 12, hp: 26, att: 12, def: 9, maxHit: 4, speed: 5, style: 'melee', range: 1, aggro: 5, respawn: 80, wander: 6,
    model: 'wolf', examine: 'Lean, pale and not at all festive.',
    drops: [['wolf_pelt', 1, 1, 0.65], ['wolf_fang', 1, 1, 0.25]],
  },
  toy_soldier: {
    name: 'Wind-up soldier', lvl: 16, hp: 32, att: 15, def: 14, maxHit: 5, speed: 7, style: 'ranged', range: 5, aggro: 4, respawn: 80, wander: 4,
    model: 'soldier', examine: 'Somebody wound it up and nobody has wound it down.',
    drops: [['cog', 1, 1, 0.5], ['tin_bar', 1, 1, 0.2], ['iron_bar', 1, 1, 0.08], ['thread', 1, 2, 0.15], ['coins', 8, 24, 0.7]],
  },
  feral_teddy: {
    name: 'Feral teddy', lvl: 20, hp: 44, att: 19, def: 15, maxHit: 6, speed: 6, style: 'melee', range: 1, aggro: 4, respawn: 90, wander: 4,
    model: 'teddy', examine: 'Unloved for too long. One button eye, all teeth.',
    drops: [['plush_hide', 1, 1, 0.6], ['thread', 1, 2, 0.25], ['sugar_plum', 1, 1, 0.2], ['coins', 10, 30, 0.6]],
  },
  frost_wisp: {
    name: 'Frost wisp', lvl: 23, hp: 36, att: 24, def: 16, maxHit: 6, speed: 7, style: 'magic', range: 5, aggro: 0, respawn: 90, wander: 5,
    model: 'wisp', examine: 'A drifting scrap of Northlight that got loose.',
    drops: [['glimmer_dust', 1, 1, 0.55], ['frostcap', 1, 2, 0.2], ['silk', 1, 1, 0.15], ['coins', 10, 36, 0.5]],
  },
  nutcracker: {
    name: 'Nutcracker', lvl: 27, hp: 58, att: 25, def: 28, defBonus: 20, maxHit: 7, speed: 7, style: 'melee', range: 1, aggro: 4, respawn: 100, wander: 3,
    model: 'nutcracker', examine: 'It was built to crack walnuts. It has broadened its interests.',
    drops: [['walnut', 1, 3, 0.6], ['cog', 1, 2, 0.3], ['silver_bar', 1, 1, 0.1], ['coins', 15, 45, 0.7]],
  },
  nutcracker_general: {
    name: 'Nutcracker General', lvl: 36, hp: 120, att: 32, def: 32, defBonus: 30, maxHit: 10, speed: 7, style: 'melee', range: 1, aggro: 5, respawn: 200, wander: 2,
    model: 'general', scale: 1.35, boss: true, examine: 'The tallest toy in the works, with the master winding key on a chain.',
    drops: [['gold_bar', 1, 2, 1], ['walnut', 2, 5, 1], ['coins', 100, 200, 1]],
  },
  ice_golem: {
    name: 'Ice golem', lvl: 32, hp: 72, att: 28, def: 36, defBonus: 30, maxHit: 9, speed: 8, style: 'melee', range: 1, aggro: 0, respawn: 110, wander: 3,
    model: 'golem', examine: 'A slow, grinding heap of glacier that learned to walk.',
    drops: [['frost_shard', 1, 2, 0.55], ['coal', 1, 3, 0.3], ['silver_ore', 1, 2, 0.2], ['star_ore', 1, 1, 0.05]],
  },
  krampling: {
    name: 'Krampling', lvl: 37, hp: 62, att: 36, def: 30, maxHit: 9, speed: 6, style: 'ranged', range: 5, aggro: 6, respawn: 110, wander: 5,
    model: 'krampling', examine: 'A little horned thing with a sack of coal lumps and a good throwing arm.',
    drops: [['krampus_hide', 1, 1, 0.5], ['coal', 1, 3, 0.5], ['ember', 1, 2, 0.25], ['star_ore', 1, 1, 0.06], ['coins', 20, 70, 0.7]],
  },
  yeti: {
    name: 'Yeti', lvl: 40, hp: 98, att: 38, def: 34, maxHit: 11, speed: 6, style: 'melee', range: 1, aggro: 6, respawn: 120, wander: 5,
    model: 'yeti', scale: 1.25, examine: 'Abominable is a strong word. Accurate, though.',
    drops: [['yeti_fur', 1, 1, 0.6], ['frost_shard', 1, 1, 0.2], ['raw_halibut', 1, 2, 0.15], ['coins', 20, 60, 0.4]],
  },
  krampus: {
    name: 'Krampus', lvl: 60, hp: 260, att: 50, def: 46, defBonus: 40, maxHit: 17, speed: 7, style: 'melee', range: 1, aggro: 8, respawn: 400, wander: 2,
    model: 'krampus', scale: 1.6, boss: true, examine: 'Horns, chains and a long memory for who has been naughty.',
    drops: [['star_bar', 2, 3, 1], ['coins', 400, 600, 1], ['birch_switch', 1, 1, 0.25], ['frost_shard', 2, 4, 1]],
  },

  // ------------------------------------------------------------ townsfolk
  // look: elf appearance { skin, hair, hat, tunic, legs } as colours
  elder:    { name: 'Elder Tannen', model: 'elf', talk: 'elder', look: { skin: '#f1c9a5', hat: '#7a1f1f', tunic: '#7a1f1f', legs: '#3a2a22', beard: '#f4f4f4' }, examine: 'The oldest elf in Hollyhearth. He has seen a great many first snows.' },
  mrs_claus:{ name: 'Mrs. Claus', model: 'mrsclaus', talk: 'mrs_claus', examine: 'She runs the bakery, the kitchens and, some say, everything else.' },
  tinker:   { name: 'Foreman Tinker', model: 'elf', talk: 'tinker', look: { skin: '#e2b08a', hat: '#c9743a', tunic: '#5a4a3a', legs: '#3a3a44', apron: '#8a5a34' }, examine: 'Foreman of the Workshop. Soot to the elbows.' },
  bauble:   { name: 'Bauble', model: 'elf', talk: 'bauble', look: { skin: '#f1c9a5', hat: '#e0a03a', tunic: '#3a6ad8', legs: '#2a3a5a' }, examine: 'Keeper of the general store. Buys nearly anything.' },
  thimble:  { name: 'Thimble', model: 'elf', talk: 'thimble', look: { skin: '#c99a78', hat: '#a04ac8', tunic: '#d86aa8', legs: '#5a2a5a' }, examine: 'The village tailor. Never without a pin between the teeth.' },
  nutmeg:   { name: 'Nutmeg', model: 'elf', talk: 'nutmeg', look: { skin: '#a9764a', hat: '#4ac48a', tunic: '#2f7a5a', legs: '#3a2a22' }, examine: 'The herbalist. Smells of cloves.' },
  ledger:   { name: 'Miss Ledger', model: 'elf', talk: 'ledger', look: { skin: '#f1c9a5', hat: '#2a3a5a', tunic: '#2a3a5a', legs: '#1f2a44' }, examine: 'Keeper of the Gift Depot. Nothing is ever lost, only filed.' },
  juniper:  { name: 'Juniper', model: 'elf', talk: 'juniper', look: { skin: '#c99a78', hat: '#2f7a3a', tunic: '#3f8f3f', legs: '#5a4a2a' }, examine: 'A ranger of Tinselwood. Moves like the snow is not there.' },
  finn:     { name: 'Old Finn', model: 'elf', talk: 'finn', look: { skin: '#e2b08a', hat: '#e0c03a', tunic: '#e0c03a', legs: '#3a4a5a', beard: '#c8c8c8' }, examine: 'Has fished Frostfin Bay since before it had a name.' },
  pip:      { name: 'Pip', model: 'penguin', talk: 'pip', wander: 2, examine: 'A penguin. At the North Pole. Something has gone wrong for one of you.' },
  coalbert: { name: 'Coalbert', model: 'elf', talk: 'coalbert', look: { skin: '#e2b08a', hat: '#3a3a40', tunic: '#4a4a52', legs: '#2a2a30', beard: '#5a4a3a' }, examine: 'Digs the coal for the Naughty List. Somebody has to.' },
  snowbell: { name: 'Professor Snowbell', model: 'elf', talk: 'snowbell', look: { skin: '#f1c9a5', hat: '#3966d6', tunic: '#5a9ee6', legs: '#2a3a7a', wizard: true }, examine: 'Astronomer, enchanter, and the only elf who takes notes on the Veil.' },
  warden:   { name: 'Warden Rime', model: 'elf', talk: 'warden', look: { skin: '#c99a78', hat: '#cfe6ff', tunic: '#7a9ab8', legs: '#4a5a6a', beard: '#f4f4f4' }, examine: 'Keeps the pass to the glacier, and keeps elves from freezing in it.' },
  hazel:    { name: 'Hazel', model: 'elf', talk: 'hazel', look: { skin: '#a9764a', hat: '#8a5a34', tunic: '#a97c44', legs: '#3a2a22' }, examine: 'Stablehand. Knows every reindeer by its sneeze.' },
  villager: { name: 'Workshop elf', model: 'elf', talk: 'villager', wander: 3, look: {}, examine: 'Busy, cheerful and a little worried.' },
  reindeer: { name: 'Reindeer', model: 'reindeer', talk: 'reindeer', wander: 3, examine: 'Off duty until further notice.' },
  santa:    { name: 'Santa', model: 'santa', talk: 'santa', examine: 'He stands by the Pole with one present at his feet. He seems to be waiting for something.' },
};

export const npcDef = (type) => NPCS[type];
export const isMonster = (type) => NPCS[type] && NPCS[type].hp > 0;

// Names for the village reindeer, by spawn order.
export const REINDEER_NAMES = ['Dasher', 'Dancer', 'Prancer', 'Vixen', 'Comet', 'Cupid', 'Donner', 'Blitzen'];

export const TRIANGLE = { melee: 'ranged', ranged: 'magic', magic: 'melee' }; // key beats value
export const weaknessOf = (style) => Object.keys(TRIANGLE).find((k) => TRIANGLE[k] === style);
