(() => {
  'use strict';

  /* The picture on the board's first page, in the manner of the old boards: square dots in a handful of colours, a
     quarter of a character each. Santa at his mail desk, reading a letter; on his left the heap of letters, which
     grows when one comes down and shrinks when he takes the next; on his right an inkwell, a quill and a candle; a
     wire of lights above. */

  const INKS = {
    R: '#ff5a4d', r: '#a8261e', W: '#f1fff1', w: '#a3c0ae', S: '#ffcfa6', P: '#ff8f9a', K: '#08170c',
    G: '#46c862', g: '#1c7032', L: '#b6ffc0', Y: '#ffd75e', y: '#b97f24', B: '#7cc4ff', b: '#3672b8', M: '#ff8fd0', m: '#a04a84',
    O: '#d9a465', o: '#9c6a3c', d: '#5e3c20', C: '#fff0c2', c: '#c4b382',
  };
  const BULBS = ['R', 'Y', 'L', 'B', 'M'];
  const UNLIT = { R: 'r', Y: 'y', L: 'g', B: 'b', M: 'm' };
  const HOLLY = [
    '.g.......g.',
    'gGg.....gGg',
    'GGGg...gGGG',
    '.GGGRRRGGG.',
    '..GGRRRGG..',
    '...g.R.g...',
  ];
  const ENVELOPE = [
    'WWWWWWWWWWW',
    'WwWWWWWWWwW',
    'WWwwWWWwwWW',
    'WWWWwRwWWWW',
    'WWWWWWWWWWW',
    'wwwwwwwwwww',
  ];
  /* the hat, row by row from its tip: the first and the last dot of the red */
  const HAT = [[61, 66], [58, 70], [56, 74], [54, 77], [53, 79], [52, 80], [51, 74], [50, 73], [49, 73], [48, 73]];
  /* where each letter of the heap lies, from the first on the desk to the one on top, and how many there are as time goes by */
  const HEAP = [[5, 44], [17, 44], [11, 40], [21, 40], [6, 36], [15, 35], [10, 31], [18, 30]];
  const PILE = [4, 5, 6, 7, 8, 7, 6, 5];

  let node = null, ctx = null, w = 0, h = 0, frame = 0, timer = 0, flakes = [], sparks = [];
  const effects = {};
  const on = name => (effects[name] || 0) > Date.now();
  const moss = colour => {
    const value = parseInt(colour.slice(1), 16), light = ((value >> 16) * 0.3 + ((value >> 8) & 255) * 0.59 + (value & 255) * 0.11) / 255;
    return `rgb(${Math.round(26 * light)},${Math.round(34 + 86 * light)},${Math.round(22 * light)})`;
  };
  const MOSS = Object.fromEntries(Object.keys(INKS).map(ink => [ink, moss(INKS[ink])]));

  function draw() {
    if (!ctx || w < 40) return;
    frame++;
    const inks = on('grinch') ? MOSS : INKS, storm = on('snow');
    const box = (x, y, wide, high, ink) => {
      ctx.fillStyle = inks[ink];
      ctx.fillRect(Math.round(x), Math.round(y), wide, high);
    };
    const dot = (x, y, ink) => box(x, y, 1, 1, ink);
    const blob = (cx, cy, rx, ry, ink) => {
      for (let y = Math.ceil(cy - ry); y <= Math.floor(cy + ry); y++) {
        const half = rx * Math.sqrt(Math.max(0, 1 - ((y - cy) / ry) ** 2));
        box(Math.round(cx - half), y, Math.max(1, Math.round(cx + half) - Math.round(cx - half)), 1, ink);
      }
    };
    const stamp = (art, x, y, size = 1) => art.forEach((row, dy) => {
      for (let dx = 0; dx < row.length; dx++) if (row[dx] !== '.') box(x + dx * size, y + dy * size, size, size, row[dx]);
    });
    ctx.clearRect(0, 0, w, h);

    /* the air: a twinkle here and there, and a little snow that has no business indoors */
    if (Math.random() < 0.6) sparks.push({ x: 3 + Math.floor(Math.random() * (w - 6)), y: 9 + Math.floor(Math.random() * Math.max(1, h - 30)), age: 0, ink: Math.random() < 0.5 ? 'Y' : 'B' });
    sparks = sparks.filter(spark => ++spark.age < 7);
    for (const spark of sparks) {
      dot(spark.x, spark.y, 'W');
      if (spark.age > 1 && spark.age < 5) for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) dot(spark.x + dx, spark.y + dy, spark.ink);
    }
    const wanted = Math.floor((w * h) / (storm ? 40 : 160));
    while (flakes.length < wanted) flakes.push({ x: Math.random() * w, y: Math.random() * h, speed: 0.5 + Math.random() * 0.9, ink: Math.random() < 0.6 ? 'W' : 'w' });
    flakes.length = wanted;
    for (const flake of flakes) {
      flake.y += flake.speed * (storm ? 2 : 1);
      flake.x += storm ? 0.9 : Math.sin(frame * 0.3 + flake.speed * 20) * 0.35;
      if (flake.y >= h - 13) { flake.y = 0; flake.x = Math.random() * w; }
      dot(Math.floor((flake.x + w) % w), Math.floor(flake.y), flake.ink);
    }

    /* the wire of lights across the top, with holly where it is hooked to the corners */
    const span = Math.round(w / Math.max(2, Math.round(w / 30))), step = Math.floor(frame / (on('lights') ? 1 : 4));
    for (let x = 0; x < w; x++) {
      const along = (x % span) / span, y = Math.round(10 * along * (1 - along));
      dot(x, y, 'g');
      if (x % 8 !== 4) continue;
      const bulb = BULBS[Math.floor(x / 8) % BULBS.length], ink = (Math.floor(x / 8) + step) % 3 ? bulb : UNLIT[bulb];
      box(x, y + 1, 2, 3, ink);
    }
    stamp(HOLLY, 0, 0, 2);
    stamp(HOLLY, w - HOLLY[0].length * 2, 0, 2);

    /* the rest is laid out on 120 by 60 dots, set in the middle of the picture and standing on its lower edge;
       only the desk runs from one side of the picture to the other */
    const edge = -Math.floor((w - 120) / 2);
    ctx.save();
    ctx.translate(-edge, h - 60);

    /* Santa: coat, hair, face, hat */
    blob(62, 59, 30, 19, 'r');
    blob(59.5, 59, 29, 19, 'R');
    blob(60.5, 31, 15, 11, 'W');
    blob(60.5, 28.5, 11.5, 7.5, 'S');
    HAT.forEach(([left, right], i) => box(left, 9 + i, right - left + 1, 1, 'R'));
    box(72, 15, 3, 3, 'r');
    blob(81.5, 17, 3.2, 3.2, 'W');
    box(46, 19, 30, 3, 'W');
    box(45, 20, 32, 2, 'W');
    box(46, 22, 30, 1, 'w');
    /* his eyes are on the letter, now and then on you; he blinks */
    const reading = frame % 50 < 34, blink = frame % 23 === 0;
    for (const x of [54, 64]) {
      box(x - 1, 24, 5, 1, 'W');
      if (blink) box(x, 28, 3, 1, 'K');
      else {
        box(x, reading ? 27 : 26, 3, 3, 'K');
        dot(x, reading ? 27 : 26, 'W');
      }
    }
    blob(50.5, 31.5, 2, 1.4, 'P');
    blob(70.5, 31.5, 2, 1.4, 'P');
    blob(60.5, 42, 14.5, 9.5, 'W');
    blob(64.5, 48, 7, 2.5, 'w');
    blob(60.5, 46.5, 10, 3.6, 'W');
    blob(55, 35, 6, 2.2, 'W');
    blob(66, 35, 6, 2.2, 'W');
    blob(60.5, 32, 2.6, 2.2, 'P');
    box(59, 37, 3, 1, 'r');

    /* the desk */
    box(edge + 2, 50, w - 4, 1, 'Y');
    box(edge + 2, 51, w - 4, 2, 'O');
    box(edge + 4, 53, w - 8, 7, 'o');
    for (let x = 4 - 28 * Math.ceil(-edge / 28); x < w + edge - 4; x += 28) if (x >= edge + 4) box(x, 53, 1, 7, 'd');
    box(edge + 4, 59, w - 8, 1, 'd');
    box(47, 54, 26, 4, 'O');
    box(48, 55, 24, 2, 'o');
    box(59, 55, 2, 1, 'Y');

    /* the heap of letters; every eight seconds one comes down onto it, or Santa takes the one on top */
    const beat = Math.floor(frame / 40), pile = PILE[beat % PILE.length];
    HEAP.slice(0, pile).forEach(([x, y]) => stamp(ENVELOPE, x, y));
    if (PILE[(beat + 1) % PILE.length] > pile && frame % 40 > 29) {
      const far = (frame % 40 - 30) / 9, [x, y] = HEAP[pile];
      stamp(ENVELOPE, Math.round(-12 + (x + 12) * far), Math.round(11 + (y - 11) * far * far));
    }

    /* the inkwell and its quill, the candle and its flame */
    box(92, 45, 7, 5, 'b');
    box(93, 44, 5, 1, 'B');
    for (let i = 0; i < 16; i++) {
      const x = 95 + i * 0.5, y = 43 - i;
      box(x, y, i > 4 ? 3 : 1, 1, 'W');
      if (i > 4) dot(Math.round(x) + 2, y, 'w');
    }
    box(104, 48, 10, 2, 'Y');
    box(105, 49, 8, 1, 'y');
    box(107, 38, 4, 10, 'C');
    box(110, 38, 1, 10, 'c');
    dot(108, 37, 'K');
    const sway = [0, 0, 1, 0, -1][frame % 5];
    blob(108.5 + sway * 0.5, 34, 1.6, 2.6, 'Y');
    dot(108, 35, 'W');
    dot(108 + sway, 31, 'R');

    /* his arms, elbows on the desk, and the letter he is reading */
    for (const side of [-1, 1]) for (let i = 0; i <= 14; i++) blob(60.5 + side * (30 - i), 49 - i * 0.3, 3.4, 3.4, i > 11 ? 'W' : 'R');
    box(29, 52, 10, 1, 'r');
    box(83, 52, 10, 1, 'r');
    box(50, 37, 21, 12, 'C');
    box(50, 48, 21, 1, 'c');
    for (let i = 0; i < 4; i++) box(52, 40 + 2 * i, [13, 16, 12, 15][i], 1, 'c');
    box(67, 38, 2, 2, 'R');
    blob(48.5, 44.5, 3.2, 3, 'G');
    blob(72.5, 44.5, 3.2, 3, 'G');
    dot(50, 43, 'g');
    dot(70, 43, 'g');
    ctx.restore();
  }

  window.Scene = {
    mount(canvas) {
      node = canvas;
      ctx = canvas.getContext('2d');
    },
    /* So many characters wide and high; one character is so many pixels wide and high on the page. */
    size(columns, lines, wide, tall) {
      node.style.width = (columns * wide).toFixed(1) + 'px';
      node.style.height = (lines * tall).toFixed(1) + 'px';
      if (columns * 2 === w && lines * 4 === h) return;
      w = node.width = columns * 2;
      h = node.height = lines * 4;
      flakes = [];
      sparks = [];
      draw();
    },
    start() {
      if (timer) return;
      timer = setInterval(() => { if (!document.hidden) draw(); }, 200);
      draw();
    },
    stop() {
      clearInterval(timer);
      timer = 0;
    },
    /* Starts one of the shows (snow, lights, grinch) for so many milliseconds; 0 ends it. */
    effect(name, ms = 8000) { effects[name] = Date.now() + ms; },
  };
})();
