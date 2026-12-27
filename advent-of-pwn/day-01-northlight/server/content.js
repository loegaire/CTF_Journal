// Quests and conversations.
//
// Conversations are generator functions. They yield
//   ['say', who, text]     a line of speech ('me' = the player)
//   ['note', text]         narration
//   ['ask', [options]]     and receive the chosen index back
// and the server steps them one click at a time.
//
// `s` is the script API the server hands in (see GameServer.scriptApi).

import { itemName } from '../shared/data/items.js';

export const DONE = 100;

function* say(who, ...lines) { for (const text of lines) yield ['say', who, text]; }
function* me(...lines) { for (const text of lines) yield ['say', 'me', text]; }
function* note(...lines) { for (const text of lines) yield ['note', text]; }
function* ask(...options) { return yield ['ask', options]; }

// ---------------------------------------------------------------- quest list
export const QUESTS = [
  {
    key: 'first_snow', name: 'First Snow', giver: 'Elder Tannen', where: 'the village square',
    journal: (st, s) => st === 1 ? ['Elder Tannen wants three pine logs for the hearth under the Great Tree.', 'Pines grow just west of the square. He gave me a hatchet.']
      : st === 2 ? [`The Elder asked me to thump three snowlings on the north road. (${Math.min(3, s.p.qv.snowlings || 0)}/3)`]
      : ['I fetched wood for the hearth, chose my trade and saw off the snowlings.', 'The Elder gave me a Homeward bell.'],
  },
  {
    key: 'runaway_batch', name: 'The Runaway Batch', giver: 'Mrs. Claus', where: 'the bakery',
    hint: 'A good first errand. Runaway gingerbread are level 4.',
    journal: (st) => st === 1 ? ['A whole tray of gingerbread got up and ran off north-east of the village.', 'Mrs. Claus wants six gumdrop buttons back.']
      : st === 2 ? ['The Workshop crew still need lunch: four cooked herring.', 'Old Finn at Frostfin Bay can lend a rod. Herring shoal by the pier. Cook them on any range or campfire.']
      : ['I rounded up the gumdrop buttons and cooked lunch for the Workshop.'],
  },
  {
    key: 'wrong_pole', name: 'Wrong Pole', giver: 'Pip', where: 'Frostfin Bay',
    hint: 'Needs Fishing 10 and Cooking 10. The road to the Observatory passes wolf country.',
    journal: (st) => st === 1 ? ['There is a penguin on the beach. He is hungry and lost.', 'Pip would like three cooked Arctic char. Char run along the shore east of the pier (Fishing 10).']
      : st === 2 ? ['Pip wants to know which way is south. He suggested asking someone clever.', 'Professor Snowbell keeps the Observatory, north through Tinselwood.']
      : st === 3 ? ['Professor Snowbell says that from the North Pole, every direction is south.', 'I should break it to Pip.']
      : ['Pip the penguin has decided that he quite likes it here.'],
  },
  {
    key: 'naughty_list', name: 'Naughty or Nice', giver: 'Coalbert', where: 'the Coalpit Hills',
    hint: 'Coal imps are level 8 and throw embers: arrows suit them. Needs Mining 5.',
    journal: (st) => st === 1 ? ["Coal imps made off with Coalbert's copy of the Naughty List.", 'He needs the List back, and eight lumps of coal for the first batch (Mining 5).']
      : ['I got the Naughty List back from the imps.', "There was a note at the bottom in Santa's hand: \"K. has the bell. Do not fret.\""],
  },
  {
    key: 'wound_up', name: 'Wound Up', giver: 'Foreman Tinker', where: 'the Workshop',
    hint: 'Wind-up soldiers are level 16. The Nutcracker General is level 36.',
    journal: (st) => st === 1 ? ['The toys in the Old Toyworks have wound themselves up.', 'Foreman Tinker needs eight brass cogs from wind-up soldiers to cut a key. The Toyworks is north of the Coalpit Hills.']
      : st === 2 ? ['Tinker cut me a key to the Assembly Hall.', 'The Nutcracker General carries the master winding key. I need to take it from him.']
      : ['I brought the master winding key back to Foreman Tinker.'],
  },
  {
    key: 'through_glass', name: 'Through the Glass', giver: 'Professor Snowbell', where: 'the Observatory',
    hint: 'Frost wisps are level 23, ice golems level 32. The glacier is freezing: take cocoa.',
    journal: (st) => st === 1 ? ['Professor Snowbell wants to look through the Veil, and needs a lens that can stand the light.', 'She asked for three glimmer dust (frost wisps), a silver bar and a frost shard (ice golems, on the glacier).']
      : st === 2 ? ['The Professor made a star lens. I should look through the telescope.']
      : st === 3 ? ['I saw Santa through the telescope. I should tell the Professor what I saw.']
      : ['I looked through the Veil. Santa is waiting for something.', 'The Professor says the Veil came down when the bell stopped.'],
  },
  {
    key: 'silent_night', name: 'Silent Night', giver: 'Elder Tannen', where: 'the village square',
    hint: 'Krampus is level 60. Bring a full pack of your best food, something warm, and a friend if you can.',
    needs: ['naughty_list', 'wound_up', 'through_glass'],
    journal: (st) => st === 1 ? ['Krampus stole the Yule Bell from the top of the Great Tree.', 'Warden Rime holds the gate to the Hollow, at Frostfang Pass north of the Pole Circle.']
      : st === 2 ? ["The Hollow gate is open to me. Krampus is beyond the glacier, at the far end of his Hollow.", 'The glacier is bitterly cold: I need cocoa, tea or a hearthfire tonic. And food.', 'When I have the bell, it belongs at the top of the Great Tree.']
      : st === 3 ? ['I rang the Yule Bell from the top of the Great Tree. Santa turned, and waved.', 'I should speak to the Elder.']
      : ['I brought the Yule Bell home and rang it. The Veil still stands, but he heard us.'],
  },
];
export const QUEST = Object.fromEntries(QUESTS.map((q) => [q.key, q]));

// What killing things means for quests. Returns extra drops.
export function onKill(s, type) {
  const drops = [];
  if (type === 'snowling' && s.q('first_snow') === 2) {
    s.p.qv.snowlings = (s.p.qv.snowlings || 0) + 1;
    if (s.p.qv.snowlings === 3) s.msg('That makes three snowlings. The Elder will be pleased.', 'quest');
    s.questsChanged();
  }
  if (type === 'coal_imp' && s.q('naughty_list') === 1 && !s.has('naughty_list') && s.roll(0.3)) drops.push(['naughty_list', 1]);
  if (type === 'nutcracker_general' && s.q('wound_up') === 2 && !s.has('winding_key')) drops.push(['winding_key', 1]);
  if (type === 'krampus' && s.q('silent_night') === 2 && !s.has('yule_bell')) drops.push(['yule_bell', 1]);
  return drops;
}

// ---------------------------------------------------------------- conversations
export const TALK = {};

TALK.elder = function* (s) {
  const E = 'Elder Tannen', name = s.p.name;
  const st = s.q('first_snow');
  if (st === 0) {
    yield* say(E, `Ah, ${name}. Good, you're up. Half the village slept late. It's been that sort of year.`,
      "You'll have seen it, of course. The light around the Pole.");
    yield* me('The Veil.');
    yield* say(E, 'It came down on the night of first snow. Santa is inside it, standing by the Pole with one present at his feet.',
      "He hasn't come down to open the season. He hasn't come down at all.",
      "He doesn't look worried. He waves, sometimes. So we carry on, and we keep the fires lit.",
      'Which brings me to you. The hearth under the Great Tree is burning low.',
      'Take this hatchet and bring me three pine logs. The pines grow thick just west of the square.');
    if (!s.hasTool('hatchet')) s.give('tin_hatchet');
    s.setQ('first_snow', 1);
    return;
  }
  if (st === 1) {
    if (!s.has('pine_logs', 3)) {
      yield* say(E, `Three pine logs, ${name}. West of the square. Click a pine to chop it; keep the hatchet in your pack.`);
      if (!s.hasTool('hatchet')) { yield* say(E, "Lost the hatchet already? Here. I've a drawer full."); s.give('tin_hatchet'); }
      return;
    }
    s.take('pine_logs', 3);
    s.xp('woodcutting', 60);
    yield* say(E, "Good wood, cleanly cut. You'll do.",
      'Now. With Santa away, the wild things have grown bold. Every elf in Hollyhearth learns to look after themselves.',
      'Red for the sword, green for the bow, blue for the staff. Which will it be?');
    const c = yield* ask('The sword. (Melee)', 'The bow. (Ranged)', 'The staff. (Magic)');
    if (c === 0) { s.give('tin_sword'); s.give('tin_shield'); }
    else if (c === 1) { s.give('pine_bow'); s.give('elfcloth_hood'); }
    else { s.give('flurry_staff'); s.give('flurry_hat'); }
    yield* say(E, ['A soldier of the old school. Keep the shield up.', 'A ranger! Juniper will be pleased. Stand back and let fly.', 'A spellbinder. Mind where you point it.'][c],
      'You can take up the others whenever you like. The Workshop, the woods and the Northlight stones will see to that.',
      'Open your pack and put it on. Then: snowlings have been pestering the north road. Go and thump three of them.',
      "Gently. They're only snow.");
    s.p.qv.snowlings = 0;
    s.setQ('first_snow', 2);
    return;
  }
  if (st === 2) {
    const n = s.p.qv.snowlings || 0;
    if (n < 3) { yield* say(E, n ? `${n} down. Keep at it. They gather along the road north of the square.` : 'Snowlings. North road, between here and the Pole. Three of them, if you please.'); return; }
    yield* say(E, 'Ha! Well thumped.');
    s.give('coins', 40);
    s.give('homeward_bell');
    yield* say(E, 'Take this bell. Ring it anywhere, and the hearth will call you home.',
      'Now go and be useful. Mrs. Claus has lost a batch of gingerbread. It ran away.',
      'Foreman Tinker frets about the Old Toyworks. Coalbert, east in the hills, has mislaid his List.',
      "And if you see a penguin down by the bay... I'm told there is a penguin.",
      `One more thing, ${name}. If you pass the Pole, give him a wave from all of us.`);
    s.xp(s.bestStyle(), 100);
    s.setQ('first_snow', DONE);
    return;
  }

  // ---- Silent Night
  const sn = s.q('silent_night');
  if (sn === 0) {
    const missing = QUEST.silent_night.needs.filter((k) => s.q(k) !== DONE);
    if (missing.length) {
      yield* say(E, `The village is better for having you about, ${name}.`);
      const hints = { naughty_list: 'Coalbert in the Coalpit Hills is still fretting over his List.', wound_up: 'Foreman Tinker could use a brave elf at the Old Toyworks.', through_glass: 'Professor Snowbell, up at the Observatory, is trying to see through the Veil. She will want help.' };
      yield* say(E, hints[missing[0]], 'I have a feeling these troubles are all one trouble. Come back to me when you know more.');
      return;
    }
    yield* me("Elder. Coalbert's List had a note at the bottom in Santa's own hand. \"K. has the bell.\"",
      'And the Professor says the Veil came down when the bell stopped.');
    yield* say(E, 'The Yule Bell. Yes.',
      'It hangs at the top of the Great Tree. Hung. We ring it at first snow, and he walks down from the Pole to the sound of it.',
      'This year, the night before first snow, the top bough was bare. I told the village it was away being polished.');
    yield* me('Krampus took it.');
    yield* say(E, 'He has always hated it. That bell is what keeps him in his Hollow. Without it... well. You have seen the toys. You have seen the imps.',
      'Someone has to go north over the Frostfang and bring it home. I am asking you.',
      'Speak to Warden Rime at the pass, north of the Pole Circle. He holds the Hollow gate.');
    s.setQ('silent_night', 1);
    return;
  }
  if (sn === 1) { yield* say(E, 'Warden Rime, at Frostfang Pass, north of the Pole Circle. Go warm, and go well fed.'); return; }
  if (sn === 2) {
    if (s.has('yule_bell')) yield* say(E, "You have it! Don't hand it to me. Hang it! Top of the Great Tree, where it belongs.");
    else yield* say(E, "The bell, " + name + ". He'll not give it up politely.");
    return;
  }
  if (sn === 3) {
    yield* say(E, 'I heard it. The whole Pole heard it.', 'And he heard it. Did you see? He turned. He waved.');
    yield* me('But the Veil is still there.');
    yield* say(E, 'It is. I had hoped... well.',
      "The Professor calls it a held breath. Perhaps he isn't ready. Perhaps we aren't. Perhaps that present is still waiting for whoever it is for.",
      'But the bell is home, the Hollow is quiet, and the season can open. That was your doing.',
      'Hollyhearth names you Bellringer. Wear this.');
    s.give('bellringer_cap');
    s.give('coins', 1000);
    s.xp(s.bestStyle(), 5000);
    s.xp('defense', 2500);
    yield* say(E, 'And keep waving at him, would you? I think he likes it.');
    s.setQ('silent_night', DONE);
    return;
  }
  yield* say(E, s.pick([`Bellringer ${name}. The tree looks right again.`, 'He is still up there. Still waiting. I find I mind it less, now the bell is home.', 'A good first snow, in the end.']));
};

TALK.mrs_claus = function* (s) {
  const M = 'Mrs. Claus', st = s.q('runaway_batch');
  if (st === 0) {
    yield* say(M, 'Oh, thank goodness, a pair of hands. You have hands? Good.',
      'I turned my back for one minute to check the pudding and the whole tray of gingerbread got up and ran out of the door.',
      "They've gone north-east, past the east road. I don't want them hurt, exactly, but I do want my gumdrop buttons back.");
    const c = yield* ask("I'll fetch your buttons.", 'Does that happen often?', 'Not just now.');
    if (c === 1) yield* say(M, "Only since the Veil came down. Everything's a bit livelier than it ought to be. The dough practically kneads itself.", 'Will you help?');
    if (c === 2) { yield* say(M, 'Then mind the oven on your way out, dear.'); return; }
    yield* say(M, 'Six gumdrop buttons. And if any gingerbread should happen to come back with you, well. Waste not.');
    s.setQ('runaway_batch', 1);
    return;
  }
  if (st === 1) {
    if (!s.has('gumdrop', 6)) { yield* say(M, `Six gumdrop buttons, dear. You have ${s.count('gumdrop')}. The runaways are north-east of the village.`); return; }
    s.take('gumdrop', 6);
    s.xp('cooking', 100);
    yield* say(M, "Every one of them. You're a treasure.",
      'Now, I hate to ask twice, but the Workshop crew have had no lunch and Nicholas usually does the fish.',
      'He is... busy. Standing. You know.',
      'Could you catch four herring and cook them? Old Finn at the bay will lend you a rod, and you may use my range. Mind you take them off before they blacken.');
    s.setQ('runaway_batch', 2);
    return;
  }
  if (st === 2) {
    if (!s.has('herring', 4)) { yield* say(M, `Four cooked herring, dear. You have ${s.count('herring')}. The shoal is by the pier, due south. Raw fish cook on my range.`); return; }
    s.take('herring', 4);
    yield* say(M, 'Lovely. Golden right through. You have a cook\'s hands.',
      "Here. Cocoa for the road, and a few packets to make your own. Cocoa keeps the cold off, and you'll want that if you ever go north of the Pole.");
    s.give('hot_cocoa', 3); s.give('cocoa_mix', 4); s.give('coins', 60);
    s.xp('cooking', 250); s.xp('fishing', 150);
    s.setQ('runaway_batch', DONE);
    return;
  }
  // a cup of kindness, now and then
  if (s.cooldown('cocoa', 1000) && s.count('hot_cocoa') === 0) {
    yield* say(M, 'You look perished. Here, drink this while it is hot.');
    s.give('hot_cocoa');
    return;
  }
  yield* say(M, s.pick(['He will come down when he is ready, dear. He always has.', 'The trick with fish is to take it off the heat a moment before you think you should.', 'Figgy pudding wants cranberries, chestnuts and patience. Mostly patience.',
    'Forty years I have watched that man leave on time. I can wait a little while he is late.']));
};

TALK.tinker = function* (s) {
  const F = 'Foreman Tinker', st = s.q('wound_up');
  if (st === 0) {
    yield* say(F, "Mind the sparks. You're the Elder's new favourite, aren't you?");
    const c = yield* ask('How does smithing work?', 'Is something wrong at the Old Toyworks?', 'Just looking.');
    if (c === 0) {
      yield* say(F, 'Ore goes in the furnace and comes out as bars. Bars go on the anvil and come out as whatever you like.',
        'Tin first. Then iron, silver, gold and starmetal, and all but tin want coal in the furnace.',
        'Hatchets and pickaxes too. A better tool bites faster.');
      return;
    }
    if (c === 2) { yield* say(F, "Look all you like. Touch the furnace and you'll know about it."); return; }
    yield* say(F, 'Wrong? The whole place is wrong.',
      'We shut the Old Toyworks years back. Since the Veil came down, every toy we left on the shelves has wound itself up.',
      "Soldiers marching about the yard. Teddies gone feral. And nutcrackers. Don't ask me about the nutcrackers.",
      "I can't get in to wind it down: the Assembly Hall's locked, and the key was inside. But the lock is a gear lock. Bring me eight brass cogs off those wind-up soldiers and I'll cut a new one.",
      'North of the Coalpit Hills. Follow the east road and keep going. Bring a friend, or a lot of fish.');
    s.setQ('wound_up', 1);
    return;
  }
  if (st === 1) {
    if (!s.has('cog', 8)) { yield* say(F, `Eight brass cogs. You've ${s.count('cog')}. The wind-up soldiers in the Toyworks yard are full of them.`); return; }
    s.take('cog', 8);
    yield* say(F, "That's the stuff. Give me a moment.");
    yield* note('Tinker files, hammers and swears. Presently there is a key.');
    s.give('toyworks_key');
    yield* say(F, 'There. That opens the Assembly Hall, north end of the main floor.',
      'In there is the Nutcracker General. Tallest toy we ever built. He wears the master winding key on a chain.',
      'One turn of that key winds every toy in the works. Or unwinds them. Get it for me.');
    s.setQ('wound_up', 2);
    return;
  }
  if (st === 2) {
    if (!s.has('winding_key')) {
      yield* say(F, 'The General has the master winding key. Assembly Hall, through the big door at the back of the main floor.');
      if (!s.has('toyworks_key')) { yield* say(F, 'Lost the door key? Lucky I kept the offcuts.'); s.give('toyworks_key'); }
      return;
    }
    s.take('winding_key'); s.take('toyworks_key');
    yield* say(F, "You got it. You actually got it. I'd have bet my apron against.",
      "It'll take me a good while to wind the whole works down, mind. There's a lot of toys. So don't go thinking it's safe up there.",
      'But it will stop getting worse. Here. Workshop rates, plus a bit.');
    s.give('coins', 250); s.give('gold_bar', 2);
    s.xp('smithing', 1500); s.xp(s.bestStyle(), 2000);
    yield* say(F, "Funny thing. They only woke up when the bell stopped. Toys like a routine, same as elves.");
    s.setQ('wound_up', DONE);
    return;
  }
  yield* say(F, s.pick(['Furnace for bars, anvil for the rest. Coal for anything better than tin.', "I'm winding them down a shelf at a time. Slow work.", 'Starmetal. Fell out of the sky onto the glacier, they say. Hammers like a dream, if you can get it.']));
};

TALK.bauble = function* (s) {
  yield* say('Bauble', s.pick(["Bauble's Baubles! Everything an elf needs and several things an elf doesn't.", 'Buying or selling? I take nearly anything. I have a very large cupboard.', 'Hatchets, pickaxes, knives, rods! Start a trade today!']));
  s.openShop('general');
};

TALK.thimble = function* (s) {
  const T = 'Thimble';
  const c = yield* ask('Show me what you have.', 'What can you make from hides?', 'Never mind.');
  if (c === 0) { s.openShop('tailor'); return; }
  if (c === 1) {
    yield* say(T, "Ranger's garb, dear. Hood, tunic, leggings. Green, of course.",
      'Elfcloth I sell off the shelf. For better, bring me hides and a little thread and use my bench: wolf pelts, plush hide, yeti fur, and... the other one. The dark one.',
      'Snow-silk is for the spellbinders. They take it to a Northlight stone and do something unsettling to it.');
  }
};

TALK.nutmeg = function* (s) {
  const N = 'Nutmeg';
  const c = yield* ask('Show me what you have.', 'How do I brew?', 'Never mind.');
  if (c === 0) { s.openShop('herbs'); return; }
  if (c === 1) {
    yield* say(N, 'A vial of snowmelt, something foraged, and my cauldron. That is all brewing is.',
      'Snowdrops make a tea that keeps the cold off. Cranberries, mint and frostcaps sharpen the sword arm, the bow arm and the wits, in that order.',
      'The better brews want something extra. An imp ember. A wolf fang. A shard of frost. The woods provide; so do the things in the woods.');
  }
};

TALK.ledger = function* (s) {
  yield* say('Miss Ledger', s.pick(['Welcome to the Gift Depot. Everything you leave is logged, labelled and shelved.', 'There are Depot chests at every outpost. What goes into one comes out of any other. Do not ask how.']));
  s.openBank();
};

TALK.juniper = function* (s) {
  const J = 'Juniper';
  if (!s.p.qv.juniperKnife && !s.hasTool('knife')) {
    yield* say(J, "You walk loud. Village elf? Here, take a knife. Can't whittle with your teeth.");
    s.give('knife'); s.p.qv.juniperKnife = 1;
  }
  const c = yield* ask('How do I make a bow?', 'What lives in these woods?', 'Never mind.');
  if (c === 0) {
    yield* say(J, 'Two logs and a knife. Click the knife. Pine first, then fir, spruce, cedar, and frostwood if you can find it.',
      'A knife will also carve a staff blank for the spellbinders, and a fishing rod.',
      'Better trees want a better hatchet and a steadier hand. Firs are west of here. Spruce further north. Cedar where the wood is oldest.');
  } else if (c === 1) {
    yield* say(J, "Wolves, north and west of here. They don't wait to be introduced.",
      'Past the mountains, in Whisperwood, there are wisps. Bits of the Northlight that got loose. Pretty. They bite.',
      'Arrows do well against anything that flings magic. Swords do well against archers. Magic does well against swords. Round and round.');
  }
};

TALK.finn = function* (s) {
  const F = 'Old Finn';
  if (s.q('runaway_batch') === 2 && !s.hasTool('rod')) {
    yield* say(F, "Mrs. Claus sent you? Then you'll need a rod. Take this one. It knows the water.");
    s.give('fishing_rod');
    return;
  }
  const c = yield* ask('Show me what you have.', "Where's the fishing?", 'Never mind.');
  if (c === 0) { s.openShop('fish'); return; }
  if (c === 1) {
    yield* say(F, 'Herring off the pier, for anyone with a rod. Char along the shore to the east, when your hands are steadier.',
      'Cod under the ice of Mirror Lake, out west. Salmon in the Silverrun, the river you cross going to Tinselwood.',
      "And there's halibut up on the glacier, under the ice. Big as a door. I'm too old for the cold.");
  }
};

TALK.pip = function* (s) {
  const P = 'Pip', st = s.q('wrong_pole');
  if (st === 0) {
    yield* say(P, 'Excuse me. Sorry. Is this the South Pole?');
    yield* me('This is the North Pole.');
    yield* say(P, 'Oh.', 'Oh dear.', 'I thought the bears were a funny colour.',
      "I took a left at the equator. I'm almost sure it was a left. I've been swimming for weeks and I'm ever so hungry.");
    const c = yield* ask("I'll get you something to eat.", 'Good luck with that.');
    if (c === 1) { yield* say(P, "Thank you. I'll just stand here, then. I'm good at that."); return; }
    yield* say(P, "Would you? Arctic char, if there's any going. Three would be lovely. Cooked, please. I've gone off raw. It's been a long trip.");
    s.setQ('wrong_pole', 1);
    return;
  }
  if (st === 1) {
    if (!s.has('char', 3)) { yield* say(P, `Three cooked Arctic char, if it's no trouble. ${s.count('char') ? `You've got ${s.count('char')}! Nearly.` : 'They run along the shore, east of the pier.'}`); return; }
    s.take('char', 3);
    s.xp('fishing', 200);
    yield* note('Pip eats all three in the time it takes you to blink.');
    yield* say(P, "Oh, that's better. That's much better.",
      "Now I just need to know which way is south and I'll be off. You wouldn't happen to know?");
    yield* me('...South?');
    yield* say(P, "It's all right. Ask someone clever. I'll wait.");
    s.setQ('wrong_pole', 2);
    return;
  }
  if (st === 2) { yield* say(P, 'Which way is south? Did you ask someone clever? I hear there is a Professor.'); return; }
  if (st === 3) {
    yield* me('Pip. I asked the Professor. From the North Pole, every direction is south.');
    yield* say(P, 'Every direction?');
    yield* me('Every single one.');
    yield* say(P, "That's...", 'That\'s the nicest thing anyone has ever told me. I can\'t get it wrong!',
      "Do you know, I think I might stay a bit. The fish are good and nobody here has tried to eat me.",
      "Here. It came loose on the way up. They're lucky, penguin feathers. For fishing, mostly.");
    s.give('pips_feather');
    s.xp('fishing', 500); s.xp('cooking', 200);
    s.setQ('wrong_pole', DONE);
    return;
  }
  yield* say(P, s.pick(['Every direction is south! I keep checking. Still true.', "I've been watching the man by the big stripy pole. He stands very well. Professional standard.", 'The elves gave me a scarf. I do not have a neck. I am wearing it anyway.']));
};

TALK.coalbert = function* (s) {
  const C = 'Coalbert', st = s.q('naughty_list');
  if (st === 0) {
    yield* say(C, "If you've come for coal, join the queue. If you've come to complain about coal, the queue's longer.");
    const c = yield* ask("What's the matter?", 'Show me what you have.', 'How does mining work?');
    if (c === 1) { s.openShop('mine'); return; }
    if (c === 2) { yield* say(C, 'Pickaxe in your pack, click the rock. Tin by my hut. Coal further east, iron north, silver south, gold up in the far corner.', "Rocks give out for a while once they're mined. Go and hit a different one."); return; }
    yield* say(C, "I dig the coal for the Naughty List. One lump a name. It's honest work and nobody thanks you.",
      "Only I can't dig the right amount, because the imps have had my copy of the List. Little soot-stains crept in and took it off the nail.",
      'Get it back for me. One of the imps east of here will have it. And while you are up there, eight lumps of coal would give me a start on the first page.');
    s.setQ('naughty_list', 1);
    return;
  }
  if (st === 1) {
    const list = s.has('naughty_list'), coal = s.count('coal');
    if (!list || coal < 8) {
      yield* say(C, !list ? 'No List yet? Keep thumping imps. One of them has it.' : `That's the List! Now the coal. Eight lumps. You've ${coal}.`);
      const c = yield* ask('Right.', 'Show me what you have.');
      if (c === 1) s.openShop('mine');
      return;
    }
    s.take('naughty_list'); s.take('coal', 8);
    yield* say(C, "There she is. Bit singed. Let's see how bad it is this year...");
    yield* note('Coalbert unrolls the List. It is a good deal shorter than you expected.');
    yield* say(C, "Huh. Light year. Mostly it's just the one name, over and over, with different crimes.",
      "And what's this at the bottom? That's his writing. That's the boss's own hand.");
    yield* note('"K. has the bell. Do not fret. Back when it rings. S."');
    yield* say(C, "I don't know what that means and I'm not paid to. You might show your face to the Elder some time, though.",
      "Here. You've earned a proper pick.");
    s.give('iron_pickaxe'); s.give('coins', 80);
    s.xp('mining', 600); s.xp('smithing', 300);
    s.setQ('naughty_list', DONE);
    return;
  }
  const c = yield* ask('Show me what you have.', 'Any advice?');
  if (c === 0) { s.openShop('mine'); return; }
  yield* say(C, s.pick(["Gold's in the far north-east corner of the hills. Don't tell everyone.", 'My furnace and anvil are out the back. Save your legs.', "One name. Hundreds of lines. You'd think he'd learn."]));
};

TALK.snowbell = function* (s) {
  const P = 'Professor Snowbell', st = s.q('through_glass');
  if (s.q('wrong_pole') === 2) {
    yield* me("Professor, there's a penguin at the bay who needs to know which way is south.");
    yield* say(P, 'From here? All of them. We are at the top of the world. Every step you take from the Pole is a step south.',
      'Tell him he may pick any direction he likes and be perfectly correct. It is one of the few comforts of the latitude.');
    s.setQ('wrong_pole', 3);
    return;
  }
  if (st === 0) {
    yield* say(P, "Don't touch the telescope. Everyone wants to touch the telescope.",
      "I'm not looking at the stars. I haven't looked at the stars since first snow. I'm looking at the Pole.",
      'The Veil is Northlight: the same stuff that hangs in the sky, pulled down to the ground like a blind. It is far too bright to see through. All my lenses wash out.',
      'But I have a theory about a lens made of the Northlight itself.');
    const c = yield* ask('What do you need?', 'What are the standing stones?', "I'll leave you to it.");
    if (c === 2) return;
    if (c === 1) {
      yield* say(P, 'The Northlight stones? Old. Older than the village. They drink the light and hold it.',
        'Bring a carved staff and something foraged to one and you can bind the light into the wood. Snow-silk takes it too.',
        'There are three around the Pole Circle and one just down the hill from here.');
      return;
    }
    yield* say(P, 'Three pinches of glimmer dust. The wisps in the woods west of here shed it.',
      'A bar of silver for the frame. And a frost shard: clear ice that will not melt. The golems on the glacier are made of it.',
      "It's cold out there. Don't go without something warm in you.");
    s.setQ('through_glass', 1);
    return;
  }
  if (st === 1) {
    if (!(s.has('glimmer_dust', 3) && s.has('silver_bar') && s.has('frost_shard'))) {
      yield* say(P, `Three glimmer dust (you have ${s.count('glimmer_dust')}), one silver bar (${s.count('silver_bar')}), one frost shard (${s.count('frost_shard')}).`,
        'Wisps in Whisperwood. Silver from the Coalpit Hills. Shards from the ice golems, through the gap east of here.');
      return;
    }
    s.take('glimmer_dust', 3); s.take('silver_bar'); s.take('frost_shard');
    yield* note('The Professor grinds, polishes and mutters. The lens she holds up is the colour of the sky above the Pole.');
    s.give('star_lens');
    yield* say(P, "There. A star lens. Go on, then. You fetched the pieces; you look first. I'll take notes.");
    s.setQ('through_glass', 2);
    return;
  }
  if (st === 2) { yield* say(P, 'The telescope, in the corner. Fit the lens and look. And then tell me everything.'); if (!s.has('star_lens')) s.give('star_lens'); return; }
  if (st === 3) {
    yield* me('I saw him. He is just standing there, by the Pole. He looks... patient.',
      'There is a tag on the present. I could not read it. But he looked right at me. I think he winked.');
    yield* say(P, 'Patient. Yes. That fits.',
      "I've measured it every night. The Veil is not a wall, you see. Nothing is pushing on it and it is not pushing back.",
      "It's a held breath. It came down the moment the bell did not ring, and I think it is waiting to be let out.",
      'Tell the Elder what you saw. He knows more about that bell than he has told the rest of us.',
      'And keep this. It is made from what was left over.');
    s.take('star_lens');
    s.give('glimmer_charm');
    s.xp('enchanting', 2000); s.xp('magic', 1000);
    s.setQ('through_glass', DONE);
    return;
  }
  yield* say(P, s.pick(['Still there. Still waiting. I have stopped expecting it to change and started expecting it to mean something.', 'The tag on that present. I can very nearly read it now. It is a short name.', 'Every direction is south. I did not expect to be thanked by a penguin.']));
};

TALK.warden = function* (s) {
  const W = 'Warden Rime', sn = s.q('silent_night');
  if (sn === 1) {
    yield* me('The Elder sent me. I need to get into the Hollow.');
    yield* say(W, 'Did he. Then he has finally said it out loud.',
      "I heard the bell go over the pass that night. Not ringing. Rattling, in a sack. I'd have followed, but one old elf doesn't follow that.",
      'The gate is at the north end of the glacier. It will open to you now.',
      'Go warm. Go fed. He hits like a rockslide and he does not get tired. If you have a friend with a bow or a staff, bring them: he can only chase one of you.');
    s.setQ('silent_night', 2);
    return;
  }
  const c = yield* ask('What is out there?', 'How do I keep warm?', 'Never mind.');
  if (c === 0) {
    yield* say(W, "The Frostfang Glacier. Golems on the near ice: slow, hard as anvils, and they hate a spell. Yetis further north. They don't hate anything, they're just hungry.",
      'There is a crater to the west where a star came down. Starmetal, if you can mine it with frozen fingers.',
      sn >= 2 ? 'And past the gate, the Hollow. You know what is in there.' : 'And at the far end there is a gate, and I keep it shut.');
  } else if (c === 1) {
    yield* say(W, 'Hot cocoa. Snowdrop tea. Hearthfire tonic, if you know a herbalist. Drink before you go through and again when it wears off.',
      'Without it, the cold takes a bite out of you every few breaths. I have carried elves back down this pass. I did not enjoy it.');
  }
};

TALK.hazel = function* (s) {
  yield* say('Hazel', s.pick(["They know he hasn't come. Dancer's off her oats and Blitzen keeps looking north.", "The sleigh's packed and polished. Has been since first snow. I dust the seat every morning.", "Don't feed Comet candy canes. I mean it. He gets ideas.", "Vixen got out last week and went straight to the Veil. Stood there an hour with her nose an inch from it."]));
};

TALK.villager = function* (s) {
  yield* say('Workshop elf', s.pick(['Did you see him wave this morning? I waved back. I think he saw.', 'We are ahead on dolls and behind on trains. We are always behind on trains.', 'My nan says the Veil came down once before, in her nan\'s time. She says a lot of things.',
    "If you're heading north of the Pole, take cocoa. My cousin went without and came back blue.", 'Depot chests are all joined up. Put your logs in here, take them out at the bay. Marvellous.', 'Red beats green, green beats blue, blue beats red. That is how I remember it.',
    'The top of the Great Tree looks bare this year, don\'t you think?', 'One present. Just the one. Who do you suppose it is for?']));
};

TALK.santa = function* (s) {
  const name = s.p.name;
  yield* say('Santa', s.pick(['Ho ho ho!', `Ho ho ho! Why, if it isn't ${name}!`, `Well, hello there, ${name}. Ho ho ho!`]));
  yield* say('Santa', s.pick([
    'Keep your mittens dry and your cocoa warm.',
    `${name}... yes, I have you written down. The nice side, I should think.`,
    'Give my love to everyone in Hollyhearth.',
    'A merry Christmas to you, little one.',
    'Have you been helping out around the village? Good, good.',
  ]));
};

TALK.reindeer = function* (s, npc) {
  yield* note(s.pick([`${npc.name || 'The reindeer'} snorts warmly and looks north.`, `${npc.name || 'The reindeer'} noses your pockets for candy canes.`, `${npc.name || 'The reindeer'} stamps a hoof. The harness bells jingle.`]));
};

// ---------------------------------------------------------------- set pieces
export function* telescope(s) {
  const st = s.q('through_glass');
  if (st < 2) { yield* note('You put your eye to the telescope. It is pointed at the Pole, and all you can see is light: green and rose, too bright to look into.'); return; }
  if (st === 2 && !s.has('star_lens')) { yield* note('You need the star lens.'); return; }
  yield* note('You fit the star lens to the eyepiece and look.',
    'The glare folds away like a curtain. There is the Pole, striped red and white, with the golden ball on top.',
    'There is Santa. He is standing quite still in the snow with his hands folded, like someone waiting for a kettle.',
    'At his feet is one present, neatly wrapped. There is a tag on it. The name is too small to read, but it is short. About as long as yours.');
  if (st === 2) {
    yield* note('As you watch, he turns his head and looks straight down the telescope at you.', 'He winks.');
    s.setQ('through_glass', 3);
  } else {
    yield* note('He does not look lonely. He looks like he knows exactly how long he has to wait.');
  }
}

export function* greatTree(s) {
  const sn = s.q('silent_night');
  if (sn === 2 && s.has('yule_bell')) {
    yield* note('You climb the Great Tree, bough by bough, with the Yule Bell under one arm.', 'At the top, the bare branch is waiting. You hang the bell. You ring it.');
    s.take('yule_bell');
    s.finale();
    yield* note('The sound rolls out over Hollyhearth, over the woods and the hills and the ice. In the square, every elf has stopped to listen.',
      'Around the Pole, the Veil shivers from top to bottom, like a curtain in a draught.',
      'Through it, for one clear moment, you see Santa turn towards the village. He lifts a hand, and waves.',
      'Then the light settles. The Veil holds.', 'But the bell is home.');
    s.setQ('silent_night', 3);
    return;
  }
  if (sn >= 3) { yield* note('The Yule Bell hangs at the top of the Great Tree, where it belongs. When the wind catches it, it hums.'); return; }
  yield* note('The Great Tree of Hollyhearth, strung with a thousand lights.', 'The top bough, where something ought to hang, is bare.');
}

export const VEIL_LINES = [
  'You reach out. The Veil hums against your fingers, like a glass rung with a spoon, and gently turns you around.',
  'The light is cool and very slightly ticklish. You find yourself facing the way you came.',
  'For a moment you think you can walk through. Then you are standing where you started, and the Veil is humming to itself.',
  'Not yet, the light seems to say. It is not unkind about it.',
];

export const WELL_LINES = [
  'You drop a coin on the ice and wish for a white Christmas. A safe bet.',
  'You drop a coin and make a wish. The ice creaks, which you choose to take as a yes.',
  'You make a wish. Somewhere north, very faintly, you think you hear someone chuckle.',
  'Your coin skitters across the ice and stops, heads up. Probably lucky.',
];

export const questItemName = itemName;
