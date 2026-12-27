// Things in the world you can gather from, and the stations you craft at.
//
// Resource fields
//   skill, lvl, xp    what it trains and what it takes
//   item              what you get
//   tool              tool kind required (hatchet | pickaxe | rod | null)
//   deplete           chance per success that the node is used up
//   respawn           ticks until a used-up node returns
//   verb              shown as the action ("Chop Pine tree")

export const RESOURCES = {
  // trees
  pine_tree:      { name: 'Pine tree',      skill: 'woodcutting', lvl: 1,  xp: 20,  item: 'pine_logs',      tool: 'hatchet', deplete: 0.18, respawn: 60,  verb: 'Chop', model: 'tree', tier: 0, examine: 'A snow-laden pine.' },
  fir_tree:       { name: 'Fir tree',       skill: 'woodcutting', lvl: 10, xp: 35,  item: 'fir_logs',       tool: 'hatchet', deplete: 0.16, respawn: 80,  verb: 'Chop', model: 'tree', tier: 1, examine: 'A tall, dark fir.' },
  spruce_tree:    { name: 'Spruce tree',    skill: 'woodcutting', lvl: 20, xp: 55,  item: 'spruce_logs',    tool: 'hatchet', deplete: 0.14, respawn: 100, verb: 'Chop', model: 'tree', tier: 2, examine: 'A silver-blue spruce.' },
  cedar_tree:     { name: 'Cedar tree',     skill: 'woodcutting', lvl: 30, xp: 80,  item: 'cedar_logs',     tool: 'hatchet', deplete: 0.12, respawn: 130, verb: 'Chop', model: 'tree', tier: 3, examine: 'Red-barked and sweet-smelling.' },
  frostwood_tree: { name: 'Frostwood tree', skill: 'woodcutting', lvl: 40, xp: 110, item: 'frostwood_logs', tool: 'hatchet', deplete: 0.10, respawn: 170, verb: 'Chop', model: 'tree', tier: 4, examine: 'Its needles are rimed with ice that never melts.' },

  // rocks
  tin_rock:    { name: 'Tin rock',       skill: 'mining', lvl: 1,  xp: 20,  item: 'tin_ore',    tool: 'pickaxe', deplete: 0.30, respawn: 40,  verb: 'Mine', model: 'rock', tier: 0, examine: 'Dull grey flecks of tin.' },
  coal_rock:   { name: 'Coal seam',      skill: 'mining', lvl: 5,  xp: 26,  item: 'coal',       tool: 'pickaxe', deplete: 0.25, respawn: 50,  verb: 'Mine', model: 'rock', tier: 5, examine: 'Black as a naughty stocking.' },
  iron_rock:   { name: 'Iron rock',      skill: 'mining', lvl: 10, xp: 35,  item: 'iron_ore',   tool: 'pickaxe', deplete: 0.30, respawn: 60,  verb: 'Mine', model: 'rock', tier: 1, examine: 'Rust-streaked iron ore.' },
  silver_rock: { name: 'Silver rock',    skill: 'mining', lvl: 20, xp: 55,  item: 'silver_ore', tool: 'pickaxe', deplete: 0.30, respawn: 90,  verb: 'Mine', model: 'rock', tier: 2, examine: 'Threads of bright silver.' },
  gold_rock:   { name: 'Gold rock',      skill: 'mining', lvl: 30, xp: 80,  item: 'gold_ore',   tool: 'pickaxe', deplete: 0.30, respawn: 120, verb: 'Mine', model: 'rock', tier: 3, examine: 'It glitters. This time it is gold.' },
  star_rock:   { name: 'Starmetal rock', skill: 'mining', lvl: 40, xp: 110, item: 'star_ore',   tool: 'pickaxe', deplete: 0.30, respawn: 170, verb: 'Mine', model: 'rock', tier: 4, examine: 'A piece of fallen star, still faintly glowing.' },

  // fishing
  herring_spot: { name: 'Herring shoal',   skill: 'fishing', lvl: 1,  xp: 20,  item: 'raw_herring', tool: 'rod', deplete: 0, respawn: 0, verb: 'Fish', model: 'fish', tier: 0, examine: 'Silver flickers under the surface.' },
  char_spot:    { name: 'Char run',        skill: 'fishing', lvl: 10, xp: 35,  item: 'raw_char',    tool: 'rod', deplete: 0, respawn: 0, verb: 'Fish', model: 'fish', tier: 1, examine: 'Arctic char, nosing along the shore.' },
  cod_spot:     { name: 'Cod hole',        skill: 'fishing', lvl: 20, xp: 55,  item: 'raw_cod',     tool: 'rod', deplete: 0, respawn: 0, verb: 'Fish', model: 'icehole', tier: 2, examine: 'A hole cut through the lake ice.' },
  salmon_spot:  { name: 'Salmon pool',     skill: 'fishing', lvl: 30, xp: 80,  item: 'raw_salmon',  tool: 'rod', deplete: 0, respawn: 0, verb: 'Fish', model: 'fish', tier: 3, examine: 'Salmon hold in the deep, slow water.' },
  halibut_spot: { name: 'Halibut hole',    skill: 'fishing', lvl: 40, xp: 110, item: 'raw_halibut', tool: 'rod', deplete: 0, respawn: 0, verb: 'Fish', model: 'icehole', tier: 4, examine: 'Something very large is down there.' },

  // foraging
  snowdrop_patch:  { name: 'Snowdrops',      skill: 'foraging', lvl: 1,  xp: 18,  item: 'snowdrop',    tool: null, deplete: 0.35, respawn: 50,  verb: 'Pick', model: 'forage', tier: 0, examine: 'Little white flowers nodding in the snow.' },
  cranberry_bush:  { name: 'Cranberry bush', skill: 'foraging', lvl: 4,  xp: 24,  item: 'cranberries', tool: null, deplete: 0.30, respawn: 60,  verb: 'Pick', model: 'forage', tier: 1, examine: 'Heavy with red berries.' },
  wintermint_patch:{ name: 'Wintermint',     skill: 'foraging', lvl: 8,  xp: 30,  item: 'wintermint',  tool: null, deplete: 0.30, respawn: 60,  verb: 'Pick', model: 'forage', tier: 2, examine: 'A cool green patch of mint.' },
  holly_bush:      { name: 'Holly bush',     skill: 'foraging', lvl: 10, xp: 35,  item: 'holly',       tool: null, deplete: 0.30, respawn: 70,  verb: 'Pick', model: 'forage', tier: 3, examine: 'Glossy, prickly and bright with berries.' },
  chestnut_tree:   { name: 'Chestnut tree',  skill: 'foraging', lvl: 15, xp: 42,  item: 'chestnuts',   tool: null, deplete: 0.25, respawn: 80,  verb: 'Pick', model: 'forage', tier: 4, examine: 'Spiny husks litter the snow beneath it.' },
  frostcap_ring:   { name: 'Frostcaps',      skill: 'foraging', lvl: 20, xp: 55,  item: 'frostcap',    tool: null, deplete: 0.30, respawn: 90,  verb: 'Pick', model: 'forage', tier: 5, examine: 'A ring of pale blue mushrooms.' },
  ginger_patch:    { name: 'Gingerroot',     skill: 'foraging', lvl: 25, xp: 66,  item: 'gingerroot',  tool: null, deplete: 0.30, respawn: 100, verb: 'Dig',  model: 'forage', tier: 6, examine: 'Green shoots; the good part is underneath.' },
  mistletoe_bough: { name: 'Mistletoe',      skill: 'foraging', lvl: 30, xp: 80,  item: 'mistletoe',   tool: null, deplete: 0.30, respawn: 120, verb: 'Pick', model: 'forage', tier: 7, examine: 'A bare tree hung with mistletoe.' },
  starbloom_patch: { name: 'Starbloom',      skill: 'foraging', lvl: 40, xp: 110, item: 'starbloom',   tool: null, deplete: 0.35, respawn: 170, verb: 'Pick', model: 'forage', tier: 8, examine: 'It glows softly, like the sky above the Pole.' },
};

// Stations and other fixed things you can click on.
//   use: what the default action does (handled by the server)
export const OBJECTS = {
  furnace:   { name: 'Furnace',          verb: 'Smelt',   use: 'make:furnace',  size: [2, 2], examine: 'It roars day and night. Ore goes in, bars come out.' },
  anvil:     { name: 'Anvil',            verb: 'Smith',   use: 'make:anvil',    size: [1, 1], examine: 'Dented by ten thousand toy trains.' },
  range:     { name: 'Kitchen range',    verb: 'Cook',    use: 'make:range',    size: [2, 1], examine: "Mrs. Claus's stove. Always hot." },
  campfire:  { name: 'Campfire',         verb: 'Cook',    use: 'make:range',    size: [1, 1], examine: 'A cheerful little fire.' },
  cauldron:  { name: 'Cauldron',         verb: 'Brew',    use: 'make:cauldron', size: [1, 1], examine: 'It bubbles. It smells of cloves and something sharper.' },
  loom:      { name: "Tailor's bench",   verb: 'Tailor',  use: 'make:loom',     size: [2, 1], examine: 'Shears, needles and a great many pins.' },
  stone:     { name: 'Northlight stone', verb: 'Enchant', use: 'make:altar',    size: [1, 1], examine: 'A standing stone, lit from inside by the same light as the Veil.' },
  bank:      { name: 'Depot chest',      verb: 'Open',    use: 'bank',          size: [1, 1], examine: 'A Gift Depot chest. What goes in one comes out of any other.' },
  great_tree:{ name: 'The Great Tree',   verb: 'Admire',  use: 'great_tree',    size: [3, 3], examine: 'The heart of Hollyhearth, strung with a thousand lights. The top bough, where the bell should hang, is bare.' },
  telescope: { name: 'Telescope',        verb: 'Look through', use: 'telescope', size: [1, 1], examine: "Professor Snowbell's telescope. It is pointed at the Pole, not the sky." },
  pole:      { name: 'The North Pole',   verb: 'Look at', use: 'flag',          size: [1, 1], examine: 'A tall striped pole with a golden ball on top and a great banner streaming from it. The top of the world.',
               // a piece of it that is clicked on in its own right, and is what gets used
               part: { flag: { name: 'Flag', verb: 'Capture', examine: 'A great crimson banner edged in gold, with the North Star at its heart.' } } },
  present:   { name: 'Present',          verb: 'Look at', use: 'examine',       size: [1, 1], examine: 'One present, neatly wrapped, with a tag you cannot read from here.',
               close: "Up close you can see the tag, but it's tucked face-down under the ribbon." },
  veil:      { name: 'The Northlight Veil', verb: 'Touch', use: 'veil',         size: [1, 1], examine: 'A curtain of green and rose light that came down around the Pole at first snow.' },
  hollow_gate:{ name: 'Hollow gate',     verb: 'Open',    use: 'hollow_gate',   size: [3, 1], examine: 'Black iron bars, cold enough to burn.' },
  toy_door:  { name: 'Assembly hall door', verb: 'Open',  use: 'toy_door',      size: [2, 1], examine: 'A heavy door with a keyhole shaped like a gear.' },
  signpost:  { name: 'Signpost',         verb: 'Read',    use: 'sign',          size: [1, 1], examine: 'Painted arrows, pointing every which way.' },
  sleigh:    { name: "Santa's sleigh",   verb: 'Look at', use: 'examine',       size: [3, 2], examine: 'Polished, packed and waiting. There is a fine dusting of snow on the seat.' },
  well:      { name: 'Wishing well',     verb: 'Make a wish', use: 'well',      size: [1, 1], examine: 'Frozen over, but elves still drop a coin on the ice.' },
};

export const resDef = (type) => RESOURCES[type];
export const objDef = (type) => OBJECTS[type] || RESOURCES[type];
