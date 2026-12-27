(() => {
  'use strict';

  /* The room comes alive here: art.js drew it, this file makes it snow, burn, blink, fidget and answer to clicks. */

  const { W, H, INK, GLASS, BULBS } = window.Art;
  const room = document.getElementById('room');
  const bubbles = document.getElementById('bubbles');
  const NS = 'http://www.w3.org/2000/svg';
  const $ = id => document.getElementById(id);
  const make = (tag, attrs, parent) => {
    const node = document.createElementNS(NS, tag);
    for (const name in attrs) node.setAttribute(name, attrs[name]);
    if (parent) parent.appendChild(node);
    return node;
  };
  const pick = list => list[Math.floor(Math.random() * list.length)];
  const NOTES = [
    'cat: /flag: Permission denied. The sack is tied shut.',
    'Nice try. That goes on the naughty list.',
    'Santa never gave the flag to anybody. Yet.',
  ];

  room.innerHTML = window.Art.picture();

  /* ---------- small helpers for the living parts ---------- */

  const sound = name => window.Sound && window.Sound.play(name);
  const effects = {};
  const on = name => (effects[name] || 0) > performance.now();
  const stageRect = () => document.getElementById('stage').getBoundingClientRect();

  /* One bubble at a time, and only for as long as it takes to read it: a new one sends the old one away. */
  function say(x, y, text, ms = Math.max(650, Math.min(1500, 380 + 26 * text.length))) {
    for (const old of bubbles.children) old.classList.add('is-leaving');
    const bubble = document.createElement('p');
    bubble.className = 'bubble';
    bubble.textContent = text;
    bubble.style.left = x + 'px';
    bubble.style.top = y + 'px';
    bubbles.appendChild(bubble);
    setTimeout(() => bubble.classList.add('is-leaving'), ms);
    setTimeout(() => bubble.remove(), ms + 300);
  }

  function nudge(node, name, ms) {
    node.classList.remove(name);
    void node.getBoundingClientRect();
    node.classList.add(name);
    setTimeout(() => node.classList.remove(name), ms);
  }

  /* ---------- snow outside ---------- */

  const snowfall = $('snowfall');
  const flakes = [];
  const LEFT = GLASS.x, RIGHT = GLASS.x + GLASS.w, TOP = GLASS.y, LOW = GLASS.y + GLASS.h;
  function flake(anywhere) {
    const depth = Math.random(), big = depth > 0.74;
    return { node: make('circle', { r: (big ? 4 + depth * 6 : 1.8 + depth * 3).toFixed(1), fill: big ? 'url(#g-flake)' : '#fff', opacity: (big ? 0.9 : 0.5 + depth * 0.5).toFixed(2) }, snowfall),
      x: LEFT + Math.random() * GLASS.w, y: anywhere ? TOP + Math.random() * GLASS.h : TOP - 12, speed: 24 + depth * 62, drift: -12 + Math.random() * 24, phase: Math.random() * 6.3 };
  }
  for (let i = 0; i < 64; i++) flakes.push(flake(true));

  function snow(dt, t) {
    const storm = on('snow'), wanted = storm ? 180 : 64;
    while (flakes.length < wanted) flakes.push(flake(false));
    while (flakes.length > wanted && flakes[flakes.length - 1].y > LOW - 8) flakes.pop().node.remove();
    for (const one of flakes) {
      one.y += one.speed * dt * (storm ? 2.4 : 1);
      one.x += (one.drift + Math.sin(t * 1.3 + one.phase) * 14 + (storm ? 110 : 0)) * dt;
      if (one.y > LOW + 10) { one.y = TOP - 12; one.x = LEFT + Math.random() * GLASS.w; }
      if (one.x > RIGHT + 10) one.x -= GLASS.w + 20;
      one.node.setAttribute('cx', one.x.toFixed(1));
      one.node.setAttribute('cy', one.y.toFixed(1));
    }
  }

  /* ---------- fire and candle ---------- */

  const flames = [$('flame1'), $('flame2'), $('flame3')], firelight = $('firelight');
  const sparkBox = $('sparks');
  const sparks = [];
  let poke = 0, lit = true, night = null, burn = 1;

  function tongues(t, left, right, base, height, count, shift) {
    const width = (right - left) / count;
    let d = `M${left} ${base + 30}L${left} ${base}`;
    for (let k = 0; k < count; k++) {
      const x = left + k * width, mid = (k + 0.5) / count;
      const lift = height * (0.45 + 0.55 * Math.sin(Math.PI * mid)) * (0.62 + 0.38 * Math.sin(t * (3.3 + ((k * 7 + shift) % 5) * 0.9) + k * 1.9 + shift));
      const tip = x + width / 2 + Math.sin(t * 2.6 + k * 2.1 + shift) * width * 0.28;
      d += `Q${(x + width * 0.05).toFixed(1)} ${(base - lift * 0.55).toFixed(1)} ${tip.toFixed(1)} ${(base - lift).toFixed(1)}Q${(x + width * 0.95).toFixed(1)} ${(base - lift * 0.5).toFixed(1)} ${(x + width).toFixed(1)} ${base}`;
    }
    return d + `L${right} ${base + 30}z`;
  }

  function fire(dt, t) {
    poke = Math.max(0, poke - dt * 0.7);
    burn += ((night ? 0.2 : 1) - burn) * Math.min(1, dt * 3);
    const boost = (1 + poke * 0.6) * burn;
    flames[2].setAttribute('d', tongues(t, 62, 250, 722, 156 * boost, 5, 0));
    flames[1].setAttribute('d', tongues(t * 1.15, 82, 232, 724, 112 * boost, 4, 3));
    flames[0].setAttribute('d', tongues(t * 1.3, 106, 210, 726, 64 * boost, 3, 5));
    const flicker = 0.6 + 0.12 * Math.sin(t * 7.3) + 0.08 * Math.sin(t * 13.1 + 1) + 0.06 * Math.sin(t * 23.7) + poke * 0.25;
    firelight.style.opacity = (flicker * burn * burn).toFixed(2);
    if (Math.random() < dt * (1.3 + poke * 16) * burn) {
      const strength = Math.random() * Math.random() + poke * 0.4;
      sparks.push({ node: make('circle', { r: (1.5 + Math.random() * 2.5).toFixed(1), fill: Math.random() < 0.5 ? '#ffd98a' : '#ff9a2e' }, sparkBox),
        x: 90 + Math.random() * 130, y: 700, vx: (Math.random() - 0.5) * 60, vy: -90 - Math.random() * 160, life: 0.7 + Math.random() * 0.9 });
      if (window.Sound) window.Sound.crackle(Math.min(1, strength));
    }
    for (let i = sparks.length - 1; i >= 0; i--) {
      const one = sparks[i];
      one.life -= dt;
      one.x += one.vx * dt;
      one.y += one.vy * dt;
      one.vx += Math.sin(t * 9 + i) * 80 * dt;
      if (one.life <= 0) { one.node.remove(); sparks.splice(i, 1); continue; }
      one.node.setAttribute('cx', one.x.toFixed(1));
      one.node.setAttribute('cy', one.y.toFixed(1));
      one.node.setAttribute('opacity', Math.min(1, one.life * 1.6).toFixed(2));
    }
    const alight = lit && (!night || night.lifted);
    $('candleflame').style.transform = alight ? `scale(${(0.92 + 0.08 * Math.sin(t * 9.1)).toFixed(3)}, ${(1 + 0.08 * Math.sin(t * 11) + 0.06 * Math.sin(t * 17.3)).toFixed(3)}) rotate(${(Math.sin(t * 5.3) * 4).toFixed(1)}deg)` : 'scale(0)';
    $('candleglow').setAttribute('opacity', alight ? (0.5 + 0.1 * Math.sin(t * 11)).toFixed(2) : '0');
  }

  /* ---------- string lights ---------- */

  const bulbs = [...room.querySelectorAll('.bulb')].map(node => ({ node, glow: node.querySelector('.bulb__glow'), glass: node.querySelector('.bulb__glass'),
    shine: node.querySelector('.bulb__shine'), out: false, phase: Math.random() * 6.3, level: -1, hue: -1 }));
  const PATTERNS = ['twinkle', 'chase', 'swap', 'breathe'];
  const tree = $('tree');
  let pattern = 0, disco = false;

  function glowing(dt, t) {
    const party = on('lights') || on('party');
    if (party !== disco) tree.classList.toggle('is-disco', (disco = party));
    const dusk = night ? (performance.now() - night.start) / 1000 : -1;
    bulbs.forEach((bulb, i) => {
      let level;
      if (bulb.out) level = 0;
      else if (night && dusk < 0.5) level = Math.random() < 0.5 ? 0.9 : 0.08;
      else if (night && dusk < NIGHT.dawn) level = 0;
      else if (night) level = i / bulbs.length < (dusk - NIGHT.dawn) / 0.5 ? (Math.random() < 0.8 ? 1 : 0.2) : 0;
      else if (party) level = Math.sin(t * 14 + i * 2.4) > 0 ? 1 : 0.2;
      else if (PATTERNS[pattern] === 'chase') level = (i + Math.floor(t * 5)) % 5 === 0 ? 1 : 0.3;
      else if (PATTERNS[pattern] === 'swap') level = (i + Math.floor(t * 1.4)) % 2 ? 1 : 0.25;
      else if (PATTERNS[pattern] === 'breathe') level = 0.62 + 0.38 * Math.sin(t * 1.6);
      else level = 0.88 + 0.12 * Math.sin(t * (1.1 + (i % 4) * 0.23) + bulb.phase) - (Math.sin(t * 0.37 + bulb.phase * 3) > 0.985 ? 0.6 : 0);
      level = Math.max(0, Math.min(1, level));
      const hue = party ? (i + Math.floor(t * 6)) % BULBS.length : i % BULBS.length;
      if (Math.abs(level - bulb.level) > 0.03) {
        bulb.level = level;
        bulb.glow.setAttribute('opacity', level.toFixed(2));
        bulb.glass.setAttribute('opacity', level.toFixed(2));
        bulb.shine.setAttribute('opacity', (0.3 + level * 0.55).toFixed(2));
      }
      if (hue !== bulb.hue) {
        bulb.hue = hue;
        bulb.glass.setAttribute('fill', `url(#g-lit${hue})`);
        bulb.glow.setAttribute('fill', `url(#g-halo${hue})`);
      }
    });
  }

  /* ---------- the penguin ---------- */

  const penguin = $('penguin');
  const HEAD = { x: 1900, y: 622 };
  const pupils = [...penguin.querySelectorAll('.pg-eye')];
  const wide = [...room.querySelectorAll('.pg-pupil')].map(node => ({ node, x: +node.getAttribute('cx'), y: +node.getAttribute('cy') }));
  const SCREEN = [1200, 340], KEYS = [1230, 990];
  const SIGHTS = [[522, 700], [452, 1070], [150, 650], [510, 300], [2340, 90], [2224, 780], [2262, 1000]];
  const gaze = { x: 1200, y: 400, to: SCREEN, spot: SCREEN, shown: '', drawn: '', glance: 0, wander: 0, held: 0, follow: 0, rest: 0, pointer: null };
  const MOVES = { 'is-wiggling': 1700, 'is-swaying': 2100, 'is-flapping': 1300, 'is-nodding': 1500, 'is-hopping': 900, 'is-flipping': 900, 'is-dancing': 3200, 'is-aloof': 2600, 'is-startled': 500 };
  let blink = 3, happy = 0, hops = 0, scared = false, restless = 5, moving = 0, encore = 0;

  function move(name, then) {
    clearTimeout(moving);
    for (const other in MOVES) penguin.classList.remove(other);
    void penguin.getBoundingClientRect();
    penguin.classList.add(name);
    moving = setTimeout(() => { penguin.classList.remove(name); moving = 0; if (then) then(); }, MOVES[name]);
  }

  /* Where the penguin looks. In the dark, at the thief. While the hands type, at the hands, with a glance at the screen
     now and then. While the line hums, at the screen. When the pointer starts to move it follows it for a moment and
     then lets it be. With nothing going on its eyes wander: the screen, you, something in the room. */
  function sight(now) {
    if (night || now < gaze.held) return;
    if (window.Hands && window.Hands.idle() < 1.1) {
      if (now > gaze.glance + 0.8) gaze.glance = now + 1.8 + Math.random() * 2.6;
      gaze.to = now >= gaze.glance ? SCREEN : KEYS;
    } else if (traffic > 0) gaze.to = SCREEN;
    else if (now < gaze.follow && gaze.pointer) gaze.to = gaze.pointer;
    else {
      if (now > gaze.wander) {
        const roll = Math.random();
        gaze.wander = now + 2.2 + Math.random() * 3.8;
        gaze.spot = roll < 0.35 ? [HEAD.x, HEAD.y] : roll < 0.6 ? SCREEN : pick(SIGHTS);
      }
      gaze.to = gaze.spot;
    }
  }

  function face(dt) {
    blink -= dt;
    happy -= dt;
    const shut = !scared && (happy > 0 || blink < 0.13);
    if (blink < 0) blink = 2 + Math.random() * 4;
    const shown = scared ? 'wide' : shut ? 'shut' : 'open';
    if (shown !== gaze.shown) {
      gaze.shown = shown;
      $('eyes-open').setAttribute('opacity', shown === 'open' ? 1 : 0);
      $('eyes-shut').setAttribute('opacity', shown === 'shut' ? 1 : 0);
      $('eyes-wide').setAttribute('opacity', shown === 'wide' ? 1 : 0);
      $('pg-sweat').setAttribute('opacity', scared ? 1 : 0);
    }
    sight(performance.now() / 1000);
    const ease = Math.min(1, dt * 9);
    gaze.x += (gaze.to[0] - gaze.x) * ease;
    gaze.y += (gaze.to[1] - gaze.y) * ease;
    const dx = gaze.x - HEAD.x, dy = gaze.y - HEAD.y, far = Math.hypot(dx, dy) || 1, reach = Math.min(1, far / 320);
    const ux = +((dx / far) * reach).toFixed(2), uy = +((dy / far) * reach).toFixed(2), drawn = ux + ' ' + uy;
    if (drawn === gaze.drawn) return;
    gaze.drawn = drawn;
    for (const eye of pupils) eye.setAttribute('transform', `translate(${(ux * 5).toFixed(1)} ${(uy * 4).toFixed(1)})`);
    for (const one of wide) {
      one.node.setAttribute('cx', (one.x + ux * 11).toFixed(1));
      one.node.setAttribute('cy', (one.y + uy * 9).toFixed(1));
    }
  }

  /* Left alone, the penguin does not sit still: now and then it wiggles its feet, rocks, flaps or nods. */
  function fidget(dt) {
    restless -= dt;
    if (restless > 0) return;
    restless = 5 + Math.random() * 8;
    if (moving || scared) return;
    if (gift && !gift.open && ++encore % 2) return move('is-hopping');
    move(pick(['is-wiggling', 'is-wiggling', 'is-swaying', 'is-flapping', 'is-nodding']));
  }

  function dance() {
    happy = 4.4;
    sound('dance');
    move('is-dancing', () => { happy = 1.2; sound('squeak'); move('is-flipping'); });
  }

  document.addEventListener('pointermove', event => {
    const rect = stageRect(), now = performance.now() / 1000;
    gaze.pointer = [((event.clientX - rect.left) / rect.width) * W, ((event.clientY - rect.top) / rect.height) * H];
    if (now < gaze.rest) return;
    gaze.follow = now + 1.6 + Math.random() * 1.2;
    gaze.rest = gaze.follow + 4 + Math.random() * 4;
  });

  /* ---------- the night the lights went out ---------- */

  const thief = $('grinch'), thiefEyes = $('grinch-eyes');
  thiefEyes.innerHTML = window.Art.thiefEyes();
  const FACES = { side: [$('thief-side'), $('eyes-side')], front: [$('thief-front'), $('eyes-front')] };
  const show = (node, shown) => node.setAttribute('display', shown ? 'inline' : 'none');
  /* The night, in seconds since the lights went out. The thief comes in from the right (enter) and stops in front of
     the window (stop). It turns its face to you (turn; a turn of the head takes swing), stares (stare), turns away
     again (back, away), walks off to the left (go, gone). Then the lights come back (dawn, over). */
  const NIGHT = { enter: 1.1, stop: 4.5, turn: 4.8, stare: 5.02, back: 6.82, away: 7.04, go: 7.34, gone: 9.24, dawn: 9.64, over: 10.84, swing: 0.22 };
  /* It stops where its body hides the candle on the sill, with its hand over the stockings. */
  const HALT = 436;
  let embers = '';

  function smoulder(level) {
    const shown = level.toFixed(2);
    if (shown === embers) return;
    embers = shown;
    $('embers').setAttribute('opacity', shown);
  }

  function blackout() {
    if (night) return NIGHT.over * 1000 - (performance.now() - night.start);
    /* It comes from beyond the right edge of what the screen shows of the room and leaves beyond the left one. */
    const rect = stageRect(), edge = side => ((side - rect.left) / rect.width) * W;
    night = { start: performance.now(), lifted: false, peeked: false, left: false, look: '', from: Math.max(W, edge(innerWidth)) + 350, to: Math.min(0, edge(0)) - 370 };
    room.classList.remove('is-dawn');
    room.classList.add('is-night');
    sound('blackout');
    if (window.Sound) window.Sound.hush(NIGHT.over);
    scared = true;
    penguin.classList.add('is-scared');
    move('is-startled');
    flee();
    setTimeout(() => { if (night) { sound('eep'); say(HEAD.x, 400, '!!', 600); } }, 350);
    setTimeout(() => { if (night) sound('sneak'); }, NIGHT.enter * 1000);
    return NIGHT.over * 1000;
  }

  function prowl(now) {
    const passed = (now - night.start) / 1000;
    if (passed >= NIGHT.enter && passed <= NIGHT.gone) {
      const coming = Math.min(1, (passed - NIGHT.enter) / (NIGHT.stop - NIGHT.enter)), going = Math.max(0, (passed - NIGHT.go) / (NIGHT.gone - NIGHT.go));
      const x = going ? HALT - going ** 1.5 * (HALT - night.to) : night.from - (1 - (1 - coming) ** 1.6) * (night.from - HALT);
      const gait = going ? Math.min(1, going * 6) : Math.min(1, (1 - coming) * 5);
      const bob = -Math.abs(Math.sin(passed * 7.5)) * 13 * gait, lean = Math.sin(passed * 7.5) * 2.2 * gait - 3 * (1 - gait);
      const place = `translate(${x.toFixed(1)} ${(806 + bob).toFixed(1)}) rotate(${lean.toFixed(1)}) scale(1.25)`;
      show(thief, true);
      thief.setAttribute('transform', place);
      thiefEyes.setAttribute('transform', place);
      /* The head turns in a blink: the face it shows gets narrow, the other one takes its place and widens. While it
         stares it blinks once, slowly, and then narrows its eyes. */
      const turn = Math.min((passed - NIGHT.turn) / NIGHT.swing, (NIGHT.away - passed) / NIGHT.swing);
      const front = turn > 0.5, squash = turn <= 0 || turn >= 1 ? 1 : Math.max(0.1, Math.abs(turn * 2 - 1));
      const since = passed - NIGHT.stare, lids = since > 0.8 && since < 0.95 ? 0.1 : since >= 0.95 && passed < NIGHT.back ? 0.62 : 1;
      const look = `${front} ${squash.toFixed(2)} ${lids}`;
      if (look !== night.look) {
        night.look = look;
        const narrow = `translate(${(60 * squash - 60).toFixed(1)} 0) scale(${squash.toFixed(2)} 1)`;
        for (const name in FACES) for (const node of FACES[name]) { show(node, (name === 'front') === front); node.setAttribute('transform', narrow); }
        $('eyes-lids').setAttribute('transform', `translate(0 ${(316 * lids - 316).toFixed(1)}) scale(1 ${lids})`);
      }
      /* What glows in the dark is drawn over everything. The thief's eyes are cut off where the monitor stands in front
         of them (c-beside); the embers fade for as much of them as the thief stands in front of. */
      show(thiefEyes, true);
      smoulder(Math.max(0, Math.min(1, 1 - (Math.min(226, x + 306) - Math.max(78, x - 140)) / 148)));
      if (passed > NIGHT.stare && !night.peeked) { night.peeked = true; sound('hohoho'); }
      if (going && !night.left) { night.left = true; sound('scurry'); }
      gaze.to = [x - 120, 420];
    } else {
      show(thief, false);
      show(thiefEyes, false);
      smoulder(1);
    }
    if (passed > NIGHT.dawn && !night.lifted) {
      night.lifted = true;
      room.classList.remove('is-night');
      room.classList.add('is-dawn');
      sound('chime');
      scared = false;
      penguin.classList.remove('is-scared');
      happy = 0.8;
      move('is-hopping');
      say(HEAD.x, 400, 'Phew.', 700);
      comeBack();
    }
    if (passed > NIGHT.over) {
      room.classList.remove('is-dawn');
      for (const bulb of bulbs) bulb.level = -1;
      night = null;
    }
  }

  /* ---------- the elves outside ---------- */

  /* Three elves live in the cottage out of the window. They come out of its door, throw snowballs at each other, jump,
     wave and go back in. When the lights of the room go out they run home and switch off their own. */
  const DOOR = { x: 482, y: 520 }, FIELD = { left: 432, right: 664, far: 536, near: 549 };
  /* Two legs, the arm behind the body and the arm in front of it, for an elf that looks to the right. */
  const POSES = {
    rest: ['M-3-9V0', 'M3-9V0', 'M4.5-20L8-11', 'M-4.5-20L-8-11'],
    stepA: ['M-3-9L-6 0', 'M3-9L6 0', 'M4.5-20L10-13', 'M-4.5-20L-9-12'],
    stepB: ['M-2-9L1 0', 'M2-9L-1 0', 'M4.5-20L5-11', 'M-4.5-20L-5-11'],
    wind: ['M-3-9L-5 0', 'M3-9L5 0', 'M4.5-20L-2-31', 'M-4.5-20L-9-13'],
    cast: ['M-3-9L-6 0', 'M3-9L4 0', 'M4.5-20L14-23', 'M-4.5-20L-9-12'],
    up: ['M-3-9L-5 0', 'M3-9L5 0', 'M4.5-20L10-31', 'M-4.5-20L-10-31'],
    hello: ['M-3-9V0', 'M3-9V0', 'M4.5-20L8-11', 'M-4.5-20L-12-27'],
    hit: ['M-3-9L-7 0', 'M3-9L2 0', 'M4.5-20L13-17', 'M-4.5-20L-13-21'],
  };
  const snowplay = $('snowplay'), cottage = $('cottage');
  snowplay.innerHTML = ['#d5302a', '#3f8fd8', '#e9a23a'].map(hat => window.Art.tinyElf(hat)).join('');
  const troupe = [...snowplay.children].map((node, i) => ({
    node, turn: node.firstElementChild, limbs: [...node.querySelectorAll('.telf__leg'), ...node.querySelectorAll('.telf__arm')],
    x: DOOR.x, y: DOOR.y, goal: DOOR, mode: 'inside', wait: 2 + i * 4 + Math.random() * 3, clock: 0, face: 1, faced: 0, pose: '', hop: 0, lean: 0, foe: null, thrown: false,
  }));
  const balls = [];
  let hiding = false, cheering = 0, ajar = 0, wasAjar = false, lightsOut = 0;

  function pose(elf, name) {
    if (elf.pose === name) return;
    elf.pose = name;
    elf.limbs.forEach((limb, i) => limb.setAttribute('d', POSES[name][i]));
  }

  function somewhere(elf) {
    let spot = null;
    for (let tries = 0; tries < 8; tries++) {
      spot = { x: FIELD.left + Math.random() * (FIELD.right - FIELD.left), y: FIELD.far + Math.random() * (FIELD.near - FIELD.far) };
      if (troupe.every(mate => mate === elf || mate.mode === 'inside' || Math.abs(mate.goal.x - spot.x) > 30)) break;
    }
    return spot;
  }

  function puff(x, y) {
    for (let i = 0; i < 4; i++) {
      const dot = make('circle', { class: 'snowpuff', cx: (x + (Math.random() - 0.5) * 10).toFixed(1), cy: (y + (Math.random() - 0.5) * 8).toFixed(1), r: (1.6 + Math.random() * 1.8).toFixed(1), fill: '#fff' }, snowplay);
      setTimeout(() => dot.remove(), 450);
    }
  }

  function aim(elf, foe) {
    Object.assign(elf, { mode: 'throw', wait: 0.7, foe, face: foe.x > elf.x ? 1 : -1 });
  }

  function toss(elf) {
    const foe = elf.foe, from = [elf.x + elf.face * 9, elf.y - 22], to = [foe.x, foe.y - 15], far = Math.hypot(to[0] - from[0], to[1] - from[1]);
    balls.push({ node: make('circle', { r: 2.8, fill: '#fff', stroke: '#8f98cf', 'stroke-width': 1.2 }, snowplay), from, to, far, at: 0, takes: Math.max(0.3, Math.min(0.9, far / 170)), foe, by: elf });
  }

  /* What an elf does next, once it has got where it was going or has finished what it was doing. */
  function next(elf) {
    const grudge = elf.mode === 'hit' && elf.foe && !['inside', 'flee'].includes(elf.foe.mode) ? elf.foe : null;
    const mates = troupe.filter(mate => mate !== elf && !['inside', 'flee'].includes(mate.mode) && Math.abs(mate.x - elf.x) > 34);
    /* One at a time goes back in to warm up, and only while the other two are out playing. */
    const everybody = troupe.every(mate => mate.mode !== 'inside' && (mate.mode !== 'walk' || mate.goal !== DOOR));
    const roll = Math.random();
    Object.assign(elf, { clock: 0, hop: 0, lean: 0, thrown: false });
    if (hiding) Object.assign(elf, { mode: 'flee', goal: DOOR });
    else if (performance.now() < cheering) Object.assign(elf, { mode: 'wave', wait: 1.2 });
    else if (grudge && roll < 0.7) aim(elf, grudge);
    else if (roll < 0.36 && mates.length) aim(elf, pick(mates));
    else if (roll < 0.5) Object.assign(elf, { mode: 'jump', wait: 0.9 });
    else if (roll < 0.6) Object.assign(elf, { mode: 'wave', wait: 1.1 });
    else if (roll < 0.68 && everybody) Object.assign(elf, { mode: 'walk', goal: DOOR });
    else Object.assign(elf, { mode: 'walk', goal: somewhere(elf) });
  }

  function outdoors(dt) {
    ajar -= dt;
    if (ajar > 0 !== wasAjar) {
      wasAjar = ajar > 0;
      show($('doorway'), wasAjar);
      show($('doorlight'), wasAjar);
    }
    for (const elf of troupe) {
      elf.clock += dt;
      if (elf.mode === 'inside') {
        elf.wait -= dt;
        if (elf.wait > 0 || hiding) continue;
        Object.assign(elf, { mode: 'walk', x: DOOR.x, y: DOOR.y, goal: somewhere(elf), clock: 0 });
        show(elf.node, true);
        ajar = 0.9;
      }
      if (elf.mode === 'walk' || elf.mode === 'flee') {
        const speed = (elf.mode === 'flee' ? 130 : 36) * dt, dx = elf.goal.x - elf.x, dy = elf.goal.y - elf.y, far = Math.hypot(dx, dy);
        if (far > speed) {
          elf.x += (dx / far) * speed;
          elf.y += (dy / far) * speed;
          if (Math.abs(dx) > 1) elf.face = dx > 0 ? 1 : -1;
          pose(elf, Math.floor(elf.clock * (elf.mode === 'flee' ? 13 : 6)) % 2 ? 'stepA' : 'stepB');
          elf.hop = elf.pose === 'stepA' ? 1 : 0;
        } else if (elf.goal === DOOR) {
          Object.assign(elf, { mode: 'inside', wait: 3 + Math.random() * 6, x: DOOR.x, y: DOOR.y });
          show(elf.node, false);
          ajar = 0.7;
          continue;
        } else next(elf);
      } else {
        elf.wait -= dt;
        if (elf.mode === 'throw') {
          pose(elf, elf.clock < 0.3 ? 'wind' : 'cast');
          if (elf.clock >= 0.3 && !elf.thrown) {
            elf.thrown = true;
            toss(elf);
          }
        } else if (elf.mode === 'jump') {
          pose(elf, 'up');
          elf.hop = Math.abs(Math.sin((elf.clock / 0.45) * Math.PI)) * 7;
        } else if (elf.mode === 'wave') pose(elf, Math.floor(elf.clock * 5.5) % 2 ? 'hello' : 'up');
        else {
          pose(elf, 'hit');
          elf.lean = -elf.face * 16 * Math.max(0, 1 - elf.clock * 2.2);
          elf.hop = Math.max(0, 4 - elf.clock * 14);
        }
        if (elf.wait <= 0 || (hiding && elf.mode !== 'hit')) next(elf);
      }
      const size = 0.74 + 0.16 * Math.max(0, Math.min(1, (elf.y - DOOR.y) / (FIELD.near - DOOR.y)));
      elf.node.setAttribute('transform', `translate(${elf.x.toFixed(1)} ${(elf.y - elf.hop).toFixed(1)}) rotate(${elf.lean.toFixed(1)}) scale(${size.toFixed(2)})`);
      if (elf.face !== elf.faced) {
        elf.faced = elf.face;
        elf.turn.setAttribute('transform', `scale(${elf.face} 1)`);
      }
    }
    for (let i = balls.length - 1; i >= 0; i--) {
      const ball = balls[i], foe = ball.foe;
      ball.at += dt;
      const u = Math.min(1, ball.at / ball.takes);
      const x = ball.from[0] + (ball.to[0] - ball.from[0]) * u, y = ball.from[1] + (ball.to[1] - ball.from[1]) * u - (10 + ball.far * 0.07) * 4 * u * (1 - u);
      ball.node.setAttribute('cx', x.toFixed(1));
      ball.node.setAttribute('cy', y.toFixed(1));
      if (u < 1) continue;
      ball.node.remove();
      balls.splice(i, 1);
      puff(x, y);
      if (['inside', 'flee'].includes(foe.mode) || Math.abs(foe.x - x) > 9 || Math.abs(foe.y - 15 - y) > 12) continue;
      Object.assign(foe, { mode: 'hit', wait: 0.6, clock: 0, foe: ball.by, face: ball.by.x > foe.x ? 1 : -1 });
    }
  }

  /* The lights of the room went out: everybody runs home, and a moment later the cottage is dark too. */
  function flee() {
    hiding = true;
    for (const elf of troupe) if (elf.mode !== 'inside') Object.assign(elf, { mode: 'flee', goal: DOOR, clock: 0, hop: 0, lean: 0 });
    for (const ball of balls.splice(0)) ball.node.remove();
    clearTimeout(lightsOut);
    lightsOut = setTimeout(() => { if (hiding) cottage.classList.add('is-dark'); }, 2300);
  }

  function comeBack() {
    hiding = false;
    clearTimeout(lightsOut);
    cottage.classList.remove('is-dark');
    troupe.forEach((elf, i) => { if (elf.mode === 'inside') elf.wait = 1.4 + i * 1.1 + Math.random(); });
  }

  /* Everybody out, and wave at the window. */
  function cheer(seconds) {
    if (hiding) return;
    cheering = performance.now() + seconds * 1000;
    troupe.forEach((elf, i) => {
      if (elf.mode === 'inside') elf.wait = Math.min(elf.wait, 0.2 + i * 0.5);
      else if (elf.mode !== 'walk') Object.assign(elf, { mode: 'wave', wait: 1.2, clock: 0, hop: 0, lean: 0 });
    });
  }

  /* ---------- snow globe, radio notes, sleigh, modem, countdown ---------- */

  const GLOBE = { x: 2262, y: 1000, r: 64, floor: 1054 };
  const globeSnow = [...$('globesnow').children].map(node => ({ node, x: GLOBE.x - 60 + Math.random() * 120, y: GLOBE.floor - Math.random() * 10, vx: 0, vy: 0 }));
  let stirred = true;
  function shaken(dt) {
    if (!stirred) return;
    stirred = false;
    for (const one of globeSnow) {
      if (one.y < GLOBE.floor - 0.5 || Math.abs(one.vx) > 1 || one.vy < -1) stirred = true;
      one.vy += 46 * dt;
      one.vx *= 1 - 1.6 * dt;
      one.vy *= 1 - 1.6 * dt;
      one.x += one.vx * dt;
      one.y += one.vy * dt;
      const dx = one.x - GLOBE.x, dy = one.y - GLOBE.y, far = Math.hypot(dx, dy);
      if (far > GLOBE.r) { one.x = GLOBE.x + (dx / far) * GLOBE.r; one.y = GLOBE.y + (dy / far) * GLOBE.r; one.vx *= -0.3; one.vy *= -0.3; }
      if (one.y > GLOBE.floor) { one.y = GLOBE.floor; one.vy = 0; one.vx *= 0.6; }
      one.node.setAttribute('cx', one.x.toFixed(1));
      one.node.setAttribute('cy', one.y.toFixed(1));
    }
  }
  function shake() {
    for (const one of globeSnow) { one.vx = (Math.random() - 0.5) * 300; one.vy = -70 - Math.random() * 220; }
    stirred = true;
  }
  shaken(0);

  const tunes = $('tunes');
  let noteClock = 0;
  function tune(x, y, parent = tunes) {
    const node = make('g', { class: 'tune' }, parent);
    node.innerHTML = `<g transform="translate(${x.toFixed(0)} ${y})"><ellipse cx="0" cy="0" rx="10" ry="8" transform="rotate(-20)" fill="#fff6dc" stroke="${INK}" stroke-width="3"/><path d="M9-3v-32q13 2 15 13" fill="none" stroke="#fff6dc" stroke-width="4.5" stroke-linecap="round"/></g>`;
    setTimeout(() => node.remove(), 2600);
  }
  function notes(dt) {
    noteClock -= dt;
    if (noteClock > 0 || night || !window.Sound || !window.Sound.playing()) return;
    noteClock = 0.9 + Math.random() * 0.8;
    tune(2140 + Math.random() * 110, 712);
  }

  const sleigh = $('sleigh');
  let ride = null;
  function fly(dt) {
    if (!ride && (on('sleigh') || Math.random() < dt / 95)) {
      ride = { x: LEFT - 20, y: 270 + Math.random() * 70 };
      effects.sleigh = 0;
      sound('bells');
    }
    if (!ride) return;
    ride.x += 84 * dt;
    sleigh.setAttribute('opacity', 1);
    sleigh.setAttribute('transform', `translate(${ride.x.toFixed(1)} ${(ride.y - (ride.x - LEFT) * 0.34 + Math.sin(ride.x / 18) * 3).toFixed(1)}) rotate(-13) scale(.95)`);
    if (ride.x > RIGHT + 30) { ride = null; sleigh.setAttribute('opacity', 0); }
  }

  const modemLeds = [...room.querySelectorAll('.modemled')];
  let traffic = 0, carrier = false, drive = 0;
  function blinking(dt, t) {
    traffic = Math.max(0, traffic - dt);
    drive = Math.max(0, drive - dt);
    modemLeds.forEach((led, i) => {
      const glows = i === 0 || (i === 1 && carrier) || (i > 1 && i < 5 && traffic > 0 && Math.sin(t * (31 + i * 9)) > 0) || (i === 6 && carrier && Math.sin(t * 2) > 0.9);
      led.setAttribute('fill', glows ? '#ff4a3d' : '#5a1d14');
    });
    $('driveled').setAttribute('fill', drive > 0 && Math.sin(t * 40) > -0.3 ? '#ffb02e' : '#5a1d14');
  }

  const SEGMENTS = { 0: 'abcdef', 1: 'bc', 2: 'abdeg', 3: 'abcdg', 4: 'bcfg', 5: 'acdfg', 6: 'acdefg', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg', H: 'bcefg', O: 'abcdef', '-': 'g' };
  function digits(text) {
    const shapes = { a: 'M4 0h20l-4 5H8z', b: 'M26 2v19l-5-3V7z', c: 'M26 25v19l-5-5V28z', d: 'M4 46h20l-4-5H8z', e: 'M2 25v19l5-5V28z', f: 'M2 2v19l5-3V7z', g: 'M5 23l3-3h12l3 3-3 3H8z' };
    $('digits').innerHTML = [...text].map((char, i) => `<g transform="translate(${1359 + i * 46} 738)">${[...(SEGMENTS[char] || '')].map(name => `<path d="${shapes[name]}"/>`).join('')}</g>`).join('');
  }
  let turbo = false;
  digits('25');

  /* ---------- elves, mug, cookies ---------- */

  const elves = [$('elf1'), $('elf2')], waiter = $('elf3');
  let peeking = 0;
  function peek(count = 1) {
    elves.slice(0, count).forEach(elf => elf.classList.add('is-out'));
    sound('squeak');
    clearTimeout(peeking);
    peeking = setTimeout(() => elves.forEach(elf => elf.classList.remove('is-out')), 2400);
  }

  /* How far down the cocoa is after each sip, and how many marshmallows are left on it. */
  const MUG = { drop: [0, 9, 19, 30, 48], mallows: [5, 4, 2, 1, 0], says: ['Mmm.', 'Still hot.', 'Careful, last marshmallow.', 'Empty!'] };
  let sips = 0, serving = false;
  function pour(level, bare) {
    $('drink').style.transform = `translateY(${MUG.drop[level]}px)`;
    [...$('mallows').children].forEach((mallow, i) => mallow.setAttribute('display', !bare && i < MUG.mallows[level] ? 'inline' : 'none'));
    $('steam').setAttribute('opacity', bare || level > 2 ? 0 : 1);
  }

  /* The mug is empty: an elf leans out from behind the monitor with a pot, fills it up and drops the marshmallows in. */
  function refill() {
    const drink = $('drink'), plops = $('mallows');
    serving = true;
    waiter.classList.add('is-out');
    sound('squeak');
    setTimeout(() => waiter.classList.add('is-pouring'), 520);
    setTimeout(() => {
      show($('pouring'), true);
      drink.classList.add('is-rising');
      pour(0, true);
      sound('pour');
    }, 760);
    setTimeout(() => {
      show($('pouring'), false);
      waiter.classList.remove('is-pouring');
    }, 1700);
    setTimeout(() => {
      drink.classList.remove('is-rising');
      plops.classList.add('is-plopping');
      pour(0);
      sound('chime');
      say(610, 436, 'Refilled. Elf magic.');
    }, 1880);
    setTimeout(() => {
      plops.classList.remove('is-plopping');
      waiter.classList.remove('is-out');
      sips = 0;
      serving = false;
    }, 2900);
  }

  /* Four sips empty the mug; the next reach calls the elf with the pot. Returns what happened, in words. */
  function sip() {
    if (serving) return 'An elf is filling the mug.';
    if (sips === 4) {
      refill();
      return 'The mug was empty. An elf leans out with a pot and fills it up.';
    }
    if (window.Hands) window.Hands.reach('left', 500, 760);
    pour(++sips);
    sound('sip');
    say(522, 600, MUG.says[sips - 1]);
    return null;
  }

  const BITES = {
    ginger: { at: [376, 1060], bites: [[[34, -84], [54, -62], [58, -90]], [[-72, -34], [-56, -8], [-82, -8]], [[38, 70], [54, 46], [20, 86]]] },
    starcookie: { at: [566, 1096], bites: [[[40, -30], [56, -6], [30, -54]], [[-46, 30], [-28, 54], [-62, 8]], [[10, 62], [36, 44], [-14, 70]]] },
  };
  const eaten = { ginger: 0, starcookie: 0 };
  function crumble(x, y, count) {
    for (let i = 0; i < count; i++) make('circle', { cx: (x + (Math.random() - 0.5) * 150).toFixed(1), cy: (y + 18 + (Math.random() - 0.5) * 40).toFixed(1), r: (2 + Math.random() * 3.5).toFixed(1) }, $('crumbs'));
  }
  function bite(node) {
    const cookie = BITES[node.id], count = ++eaten[node.id];
    sound('crunch');
    if (window.Hands) window.Hands.reach('left', cookie.at[0] + 20, cookie.at[1] - 40);
    if (count > cookie.bites.length) {
      node.setAttribute('display', 'none');
      node.classList.remove('hot');
      crumble(cookie.at[0], cookie.at[1], 9);
      say(cookie.at[0], cookie.at[1] - 100, 'Crumbs. Only crumbs.');
      return;
    }
    for (const [x, y] of cookie.bites[count - 1]) make('circle', { cx: x, cy: y, r: 21, fill: '#000' }, $('m-' + node.id));
    crumble(cookie.at[0], cookie.at[1], 2);
  }
  /* Eats from the plate what is left on it. Returns what happened when there was nothing to eat. */
  function eat() {
    const node = [$('ginger'), $('starcookie')].find(one => one.classList.contains('hot'));
    if (!node) return 'You reach for the plate. Only crumbs are left.';
    bite(node);
    return null;
  }

  /* ---------- easter eggs you can click ---------- */

  let noteLine = 0, powered = true, letterLine = 0, nagged = -1e9;

  const eggs = {
    fire() { poke = 1; sound('poke'); },
    stocking(node) { nudge(node, 'is-swinging', 1600); sound('tink'); },
    wreath(node) { nudge(node, 'is-spinning', 1200); sound('bells'); },
    candle() { lit = !lit; sound(lit ? 'match' : 'puff'); },
    window() { effects.sleigh = performance.now() + 500; },
    wire() { pattern = (pattern + 1) % PATTERNS.length; sound('tink'); },
    bulb(node) { const bulb = bulbs[+node.dataset.index]; bulb.out = !bulb.out; bulb.level = -1; sound('tink'); },
    book(node) {
      const box = node.getBBox();
      nudge(node, 'is-pulled', 1700);
      say(Math.round(box.x + box.width / 2), Math.round(box.y - 12), node.dataset.title);
      sound('book');
    },
    ornament(node) { nudge(node, 'is-swinging', 1600); sound('tink'); },
    star(node) { nudge(node, 'is-spinning', 1200); effects.lights = performance.now() + 4000; sound('chime'); },
    floppy() {
      const disk = $('disk'), inside = disk.getAttribute('opacity') === '1';
      disk.setAttribute('opacity', inside ? 0 : 1);
      drive = inside ? 0 : 1.6;
      sound(inside ? 'eject' : 'floppy');
      if (!inside) say(990, 716, pick(['COAL.EXE - 1 of 4', 'NAUGHTY.DB (backup)', 'REINDEER GAMES, disk 2', 'DO NOT FORMAT - Mrs. C.']));
    },
    turbo() { turbo = !turbo; digits(turbo ? 'HO' : '25'); sound('click'); },
    knob(node) { node.dataset.turn = ((+node.dataset.turn || 0) + 40) % 360; node.style.transform = `rotate(${node.dataset.turn}deg)`; document.getElementById('crt').classList.toggle('is-dim'); sound('click'); },
    power() {
      powered = !powered;
      document.getElementById('crt').classList.toggle('is-unplugged', !powered);
      $('led').setAttribute('fill', powered ? '#5dff7a' : '#1d5a2b');
      $('ledglow').setAttribute('opacity', powered ? 1 : 0);
      $('phosphor').setAttribute('opacity', powered ? 1 : 0);
      sound(powered ? 'degauss' : 'off');
    },
    note() { say(764, 632, NOTES[noteLine++ % NOTES.length]); sound('paper'); },
    modem() { sound('dial'); traffic = 2.5; },
    mug() { sip(); },
    cookie(node) { bite(node); },
    penguin() {
      hops++;
      happy = 1.4;
      sound('squeak');
      if (hops % 6) return move('is-hopping');
      move('is-flipping');
      say(HEAD.x, 400, 'Wheee!');
    },
    radio() { if (window.Sound) { window.Sound.next(); nudge($('needle'), 'is-tuning', 700); } },
    globe(node) { shake(); nudge(node, 'is-shaking', 600); sound('tink'); },
    envelope(node) { nudge(node, 'is-lifted', 700); sound('paper'); say(1834, 950, ['To: Santa Claus, North Pole.', 'No stamp. It never left the desk.'][letterLine++ % 2]); },
    cane(node) { nudge(node, 'is-lifted', 700); sound('tink'); say(160, 990, 'Peppermint. Sticky fingers, sticky keys.'); },
  };

  room.addEventListener('click', event => {
    const node = event.target.closest('.hot');
    if (!node || !eggs[node.dataset.egg]) return;
    eggs[node.dataset.egg](node);
  });

  /* ---------- the gift ---------- */

  const fx = document.getElementById('fx');
  const SPOT = { x: 2000, y: 1050 };
  let gift = null;

  function confetti(x, y, count) {
    for (let i = 0; i < count; i++) {
      const angle = Math.random() * Math.PI * 2, far = 120 + Math.random() * 420;
      const piece = make('rect', { x: -6, y: -9, width: 12, height: 18, rx: 3, fill: pick(['#d5302a', '#ffd23e', '#3ddc6c', '#4aa8ff', '#fff', '#ff6fb5']), class: 'confetti' }, fx);
      piece.style.setProperty('--from', `translate(${x}px, ${y}px)`);
      piece.style.setProperty('--to', `translate(${x + Math.cos(angle) * far}px, ${y + Math.sin(angle) * far * 0.7 + 260}px) rotate(${Math.random() * 720 - 360}deg)`);
      piece.style.animationDuration = 1.4 + Math.random() * 1.4 + 's';
      setTimeout(() => piece.remove(), 3000);
    }
  }

  function give(flag) {
    if (gift) { gift.flag = flag; return; }
    fx.insertAdjacentHTML('beforeend', window.Art.present());
    const mine = gift = { node: $('gift'), flag, open: false, timers: [] };
    effects.party = performance.now() + 15000;
    effects.snow = performance.now() + 15000;
    cheer(12);
    sound('gift');
    requestAnimationFrame(() => mine.node.classList.add('is-landing'));
    mine.timers.push(setTimeout(() => {
      mine.node.classList.add('is-waiting');
      confetti(SPOT.x, SPOT.y - 110, 30);
      sound('thud');
      dance();
    }, 1150));
    mine.node.addEventListener('click', unwrap);
  }

  function unwrap() {
    if (!gift) return;
    const mine = gift, show = () => { if (gift === mine) window.dispatchEvent(new CustomEvent('gift-open', { detail: mine.flag })); };
    if (mine.open) return show();
    mine.open = true;
    mine.node.classList.remove('is-waiting');
    mine.node.classList.add('is-open');
    sound('unwrap');
    confetti(SPOT.x, SPOT.y - 150, 70);
    effects.party = performance.now() + 12000;
    happy = 2;
    if (!scared) move('is-hopping');
    mine.timers.push(setTimeout(show, 900));
  }

  function takeBack() {
    if (!gift) return;
    gift.timers.forEach(clearTimeout);
    gift.node.remove();
    gift = null;
  }

  /* ---------- one clock for everything ---------- */

  let last = performance.now(), frame = 0;
  function tick(now) {
    const dt = Math.min(0.05, (now - last) / 1000), t = now / 1000;
    last = now;
    frame++;
    if (!document.hidden) {
      if (window.Hands) window.Hands.tick(dt, t);
      if (night) prowl(now);
      if (frame % 2) {
        snow(dt * 2, t);
        fire(dt * 2, t);
        outdoors(dt * 2);
      } else {
        face(dt * 2);
        fidget(dt * 2);
        shaken(dt * 2);
        fly(dt * 2);
      }
      if (frame % 5 === 0) {
        glowing(dt * 5, t);
        notes(dt * 5);
        blinking(dt * 5, t);
      }
    }
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);

  window.Room = {
    W, H, INK, make, say, on,
    /* Starts one of the room's shows and returns how long it lasts, in milliseconds. */
    effect(name, ms = 8000) {
      if (name === 'grinch') return blackout();
      effects[name] = performance.now() + ms;
      if (name === 'elves') {
        peek(2);
        cheer(6);
      }
      if (name === 'lights') sound('chime');
      if (name === 'snow') sound('wind');
      return ms;
    },
    traffic(seconds = 1.2) { traffic = Math.max(traffic, seconds); },
    carrier(value) { carrier = value; },
    drive(seconds = 1.2) { drive = Math.max(drive, seconds); },
    powered: () => powered,
    /* Somebody types at a screen that is switched off. */
    dark() {
      if (performance.now() - nagged < 4000) return;
      nagged = performance.now();
      say(1618, 648, 'The monitor is off.');
    },
    give, takeBack,
    hasGift: () => Boolean(gift),
    eat, sip, peek,
    retune() { eggs.radio(); },
    soot() { poke = 1.4; sound('poke'); },
    /* The penguin heard its name and makes a show of not having heard it. */
    aloof() {
      if (scared) return;
      gaze.to = [2600, 200];
      gaze.held = performance.now() / 1000 + 2.6;
      move('is-aloof');
      setTimeout(() => { sound('tink'); tune(HEAD.x + 70, 600, fx); }, 500);
    },
  };
})();
