(() => {
  'use strict';

  const { make, INK } = window.Room;
  const { snowflake } = window.Art;
  const board = document.getElementById('keyboard');
  const layer = document.getElementById('hands');

  /* ---------- the keyboard: every key has a place, and a finger that owns it ---------- */

  const CENTRE = 1236, UNIT = 57;
  const ROW_Y = [846, 886, 927, 969, 1012], ROW_SCALE = [0.94, 0.97, 1, 1.03, 1.06], ROW_HIGH = [27, 28, 29, 30, 31];
  const letters = (text, finger) => [...text].map((char, i) => ['Key' + char, 1, char, finger[i]]);
  const ROWS = [
    [['Escape', 1, 'esc', 'L5'], ...[...'1234567890'].map((char, i) => ['Digit' + char, 1, char, ['L5', 'L4', 'L3', 'L2', 'L2', 'R2', 'R2', 'R3', 'R4', 'R5'][i]]),
      ['Minus', 1, '-', 'R5'], ['Equal', 1, '=', 'R5'], ['Backspace', 2, '<--', 'R5'], ['Delete', 1, 'del', 'R5']],
    [['Tab', 1.5, 'tab', 'L5'], ...letters('QWERTYUIOP', ['L5', 'L4', 'L3', 'L2', 'L2', 'R2', 'R2', 'R3', 'R4', 'R5']),
      ['BracketLeft', 1, '[', 'R5'], ['BracketRight', 1, ']', 'R5'], ['Backslash', 1.5, '\\', 'R5'], ['PageUp', 1, 'pg', 'R5']],
    [['CapsLock', 1.75, 'caps', 'L5'], ...letters('ASDFGHJKL', ['L5', 'L4', 'L3', 'L2', 'L2', 'R2', 'R2', 'R3', 'R4']),
      ['Semicolon', 1, ';', 'R5'], ['Quote', 1, "'", 'R5'], ['Enter', 2.25, 'enter', 'R5'], ['PageDown', 1, 'pg', 'R5']],
    [['ShiftLeft', 2.25, 'shift', 'L5'], ...letters('ZXCVBNM', ['L5', 'L4', 'L3', 'L2', 'L2', 'R2', 'R2']),
      ['Comma', 1, ',', 'R3'], ['Period', 1, '.', 'R4'], ['Slash', 1, '/', 'R5'], ['ShiftRight', 1.75, 'shift', 'R5'], ['ArrowUp', 1, '^', 'R3'], ['End', 1, 'end', 'R5']],
    [['ControlLeft', 1.25, 'ctrl', 'L5'], ['AltLeft', 1.25, 'alt', 'L1'], ['MetaLeft', 1.25, '*', 'L1'], ['Space', 6.25, '', 'R1'],
      ['AltRight', 1, 'alt', 'R1'], ['MetaRight', 1, '*', 'R4'], ['ControlRight', 1, 'ctl', 'R5'], ['ArrowLeft', 1, '<', 'R2'], ['ArrowDown', 1, 'v', 'R3'], ['ArrowRight', 1, '>', 'R4']],
  ];
  const ALIAS = { Backquote: 'Escape', IntlBackslash: 'ShiftLeft', Home: 'PageUp', Insert: 'Delete', NumpadEnter: 'Enter', ContextMenu: 'MetaRight',
    OSLeft: 'MetaLeft', OSRight: 'MetaRight', NumpadAdd: 'Equal', NumpadSubtract: 'Minus', NumpadDecimal: 'Period', NumpadDivide: 'Slash' };
  for (let i = 0; i < 10; i++) ALIAS['Numpad' + i] = 'Digit' + i;
  ['Digit1', 'Digit2', 'Digit3', 'Digit4', 'Digit5', 'Digit6', 'Digit7', 'Digit8', 'Digit9', 'Digit0', 'Minus', 'Equal'].forEach((code, i) => { ALIAS['F' + (i + 1)] = code; });
  const BY_CHAR = { ' ': 'Space', '-': 'Minus', '=': 'Equal', '[': 'BracketLeft', ']': 'BracketRight', '\\': 'Backslash', ';': 'Semicolon', "'": 'Quote',
    ',': 'Comma', '.': 'Period', '/': 'Slash', '!': 'Digit1', '?': 'Slash', '\n': 'Enter', '\t': 'Tab' };

  /* A key is a cap on a skirt: seen from the chair, the skirt shows below the cap, and a pressed cap sinks into it. */
  const keys = {};
  let body = '';
  ROWS.forEach((row, r) => {
    const unit = UNIT * ROW_SCALE[r], high = ROW_HIGH[r];
    let x = CENTRE - 8 * unit;
    for (const [code, width, legend, finger] of row) {
      const w = width * unit - 6, cx = x + (width * unit) / 2, cy = ROW_Y[r];
      keys[code] = { code, x: cx, y: cy - 1, half: w / 2, finger, row: r };
      const left = cx - w / 2, top = cy - high / 2;
      body += `<g class="key" data-code="${code}">
        <rect x="${left.toFixed(1)}" y="${(top + 2).toFixed(1)}" width="${w.toFixed(1)}" height="${high + 8}" rx="7" fill="#a67f58" stroke="${INK}" stroke-width="3"/>
        <g class="key__cap"><rect class="key__top" x="${(left + 2).toFixed(1)}" y="${top.toFixed(1)}" width="${(w - 4).toFixed(1)}" height="${high}" rx="6" fill="#f4e2c5" stroke="#bd9b74" stroke-width="1.5"/>
        <path d="M${(left + 9).toFixed(1)} ${(top + 5).toFixed(1)}h${(w - 18).toFixed(1)}" stroke="#fffaf0" stroke-width="3" stroke-linecap="round" opacity=".85"/>
        <text x="${(left + 8).toFixed(1)}" y="${(top + high - 6).toFixed(1)}" font-family="VT323, monospace" font-size="${legend.length > 1 ? 15 : 21}" fill="#94714f">${legend.replace('<', '&lt;')}</text></g></g>`;
      x += width * unit;
    }
  });
  board.innerHTML = `<ellipse cx="${CENTRE}" cy="1084" rx="660" ry="52" fill="url(#g-shadow)"/>
    <path d="M704 1050q-30 6-34 30l32 6z" fill="#1d0b04" opacity=".25"/>
    <path d="M719 1044H1753L1758 1078Q1758 1093 1741 1093H731Q714 1093 714 1078Z" fill="#b99468" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M722 1070H1750" stroke="#8f6d48" stroke-width="5" opacity=".5" stroke-linecap="round"/>
    <path d="M787 816H1685Q1697 816 1700 828L1753 1038Q1755 1052 1741 1052H731Q717 1052 719 1038L772 828Q775 816 787 816Z" fill="url(#g-keys)" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M790 824H1682" stroke="#fffaf0" stroke-width="5" stroke-linecap="round" opacity=".8"/>
    <path d="M803 829H1669L1722 1040H750Z" fill="#b08a62" opacity=".55"/>
    <path d="M803 829H1669" stroke="#6b4a2a" stroke-width="5" opacity=".35" stroke-linecap="round"/>` + body;
  for (const node of board.querySelectorAll('.key')) keys[node.dataset.code].node = node;

  /* ---------- two hands ---------- */

  /* The hands are those of the picture this room comes from: seen from the chair and turned inward, the last three
     fingers curled so that only their knuckles show, the index finger arched towards the middle of the keyboard and
     the thumb under it. The numbers are for the right hand, measured from the middle of its back; the left hand is
     the mirror image. A finger runs from where it leaves the back (hidden under it) to its tip: "touch" is the spot
     of it that sits on a key, "free" how far the tip strays from its place before the whole hand has to follow. */
  const SKIN = '#fdbe98', SIZE = 1.1, LINE = 4, SHARE = 0.3;
  const FINGERS = [
    { base: [-80, 53], tip: [-127, 3], touch: [-129, 1], wide: [46, 24], bend: 14, free: 14, blush: [0, 0] },
    { base: [-27, -18], tip: [-125, -36], touch: [-128, -34], wide: [30, 30], bones: [75.8, 45.8], free: 20 },
    { base: [-15, -25], tip: [-47, -66], touch: [-51, -83], wide: [54, 54], bend: 0, free: 16, blush: [-8, 0] },
    { base: [25, -28], tip: [-3, -64], touch: [-6, -75], wide: [42, 42], bend: 0, free: 16, blush: [-3, -2] },
    { base: [58, -19], tip: [41, -49], touch: [39, -56], wide: [34, 34], bend: 0, free: 16, blush: [-2, -2] },
  ];
  const WRIST = [24, 76];
  const BACK = 'M-89-48L-60-45L-35-41L2-48L42-41L64-41C72-24 84 0 90 25L97 50L72 106L-16 128L-48 106L-101 63L-102 57L-65 36C-64 24-64 12-67 0C-72-16-84-34-89-48Z';
  const EDGES = 'M62-47L73-28C80-12 86 6 90 25L97 50M-101 63L-48 106M-89-48C-84-34-72-16-67 0C-64 12-64 24-65 36';
  const SHADE = 'M-79-36C-74-24-63-10-58 4C-56 12-56 20-57 28M-91 61L-50 93';

  function hand(side) {
    const flip = side === 'left' ? -1 : 1;
    const group = make('g', { class: 'hand hand--' + side }, layer);
    const shadow = make('ellipse', { rx: 168, ry: 110, fill: 'url(#g-shadow)', opacity: 0.8 }, group);
    const pose = make('g', {}, group);
    const parts = [];
    /* The thumb first, then the little finger, the ring finger, the middle one and the index: each over the one
       before, so that one line shows where two of them touch. The back comes last and hides where they start. */
    for (const i of [0, 4, 3, 2, 1]) {
      const finger = FINGERS[i], part = {};
      if (finger.bones) {
        const line = { fill: 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' };
        part.under = make('path', { ...line, stroke: INK, 'stroke-width': finger.wide[0] + 2 * LINE }, pose);
        part.edge = make('path', { ...line, stroke: SKIN, 'stroke-width': finger.wide[0] }, pose);
        part.rosy = make('circle', { r: finger.wide[0] / 2, fill: 'url(#g-blush)', opacity: 0.7 }, pose);
        part.pink = make('circle', { r: finger.wide[0] / 2, fill: 'url(#g-blush)' }, pose);
      } else {
        part.edge = make('path', { fill: SKIN, stroke: INK, 'stroke-width': LINE, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }, pose);
        part.pink = make('circle', { r: finger.wide[1] / 2 - 2, fill: 'url(#g-blush)' }, pose);
      }
      parts[i] = part;
    }
    make('path', { d: BACK, fill: SKIN }, pose);
    make('path', { d: SHADE, fill: 'none', stroke: '#f98f6c', 'stroke-width': 15, 'stroke-linecap': 'round', opacity: 0.24 }, pose);
    make('path', { d: EDGES, fill: 'none', stroke: INK, 'stroke-width': LINE, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, pose);
    const sleeve = make('g', {}, group);
    /* The sleeve is 152 wide under the cuff and widens down to the elbow: the knitted rows stop short of its edges. */
    const half = y => 76 + ((y - 20) * 58) / 580 - 11;
    const zigzag = y => { const teeth = Math.floor(half(y) / 13), step = (half(y) / teeth).toFixed(1); return `M${-half(y).toFixed(1)} ${y}${[...Array(teeth)].map(() => `l${step}-16 ${step} 16`).join('')}`; };
    const dots = y => `<path d="M${-half(y).toFixed(1)} ${y}h${(2 * half(y)).toFixed(1)}" stroke="#fff6ee" stroke-width="4.5" stroke-dasharray="3 13" stroke-linecap="round"/>`;
    sleeve.innerHTML = `<path d="M-76 20H76L134 600H-134Z" fill="#c8281f" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>
      <path d="M-76 20H76L134 600H-134Z" fill="url(#g-side)" opacity=".5"/>
      ${snowflake(-36, 80, 19, '#fff6ee', 4.5)}${snowflake(34, 76, 21, '#fff6ee', 4.5)}${snowflake(-2, 118, 10, '#fff6ee', 3.2)}${snowflake(66, 124, 10, '#fff6ee', 3.2)}${snowflake(-68, 126, 10, '#fff6ee', 3.2)}
      <path d="${zigzag(176)}" fill="none" stroke="#fff6ee" stroke-width="5.5" stroke-linejoin="round" stroke-linecap="round"/>${dots(193)}
      ${snowflake(-50, 244, 19, '#fff6ee', 4.5)}${snowflake(46, 252, 21, '#fff6ee', 4.5)}${snowflake(-2, 306, 11, '#fff6ee', 3.2)}
      <path d="${zigzag(362)}" fill="none" stroke="#fff6ee" stroke-width="5.5" stroke-linejoin="round" stroke-linecap="round"/>${dots(379)}
      <rect x="-88" y="-18" width="176" height="56" rx="22" fill="#a81f18" stroke="${INK}" stroke-width="5"/>
      <path d="${[...Array(10)].map((_, i) => `M${-72 + i * 16}-8v36`).join('')}" stroke="#74110d" stroke-width="4.5" stroke-linecap="round" opacity=".75"/>
      <path d="M-72-8h144" stroke="#e6564c" stroke-width="4.5" stroke-linecap="round" opacity=".8"/>`;
    /* At rest the three knuckles lie on the home row (D, S, A or K, L, semicolon), the index finger on the row below
       (V or N) and the thumb on the space bar. */
    const home = side === 'left' ? { x: 968, y: 1015, turn: 0 } : { x: 1361, y: 1015, turn: 0 };
    return {
      side, flip, group, sleeve, shadow, pose, parts, home,
      x: home.x + 60 * flip, y: home.y + 330, turn: 6 * flip,
      elbow: side === 'left' ? [560, 1900] : [1770, 1900],
      errand: null,
      fingers: FINGERS.map((finger, i) => ({ ...finger, key: null, held: false, since: 0, ox: 0, oy: 0, down: 0, index: i })),
    };
  }

  const rotate = (x, y, degrees) => {
    const a = (degrees * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a);
    return [x * c - y * s, x * s + y * c];
  };
  const toStage = (one, x, y, at = one) => { const [rx, ry] = rotate(x * one.flip * SIZE, y * SIZE, at.turn); return [at.x + rx, at.y + ry]; };
  const toLocal = (one, x, y, at = one) => { const [rx, ry] = rotate(x - at.x, y - at.y, -at.turn); return [(rx * one.flip) / SIZE, ry / SIZE]; };

  const hands = { L: hand('left'), R: hand('right') };
  let lastSide = 'L', now = 0, away = true, lastKey = -10, stirred = 0, frames = 0;

  function finger(code) {
    const key = keys[code];
    if (!key) return null;
    let name = key.finger;
    if (code === 'Space') name = lastSide === 'R' ? 'L1' : 'R1';
    const one = hands[name[0]], own = +name[1] - 1;
    const free = [0, 1, -1, 2, -2, 3, -3].map(step => one.fingers[own + step]).find(digit => digit && digit.index && (!digit.held || digit.key === key));
    return { key, one, digit: own && free ? free : one.fingers[own] };
  }

  function press(code, char) {
    code = ALIAS[code] || code;
    if (!keys[code] && char && char.length === 1) code = BY_CHAR[char] || (/[a-z]/i.test(char) ? 'Key' + char.toUpperCase() : /[0-9]/.test(char) ? 'Digit' + char : code);
    const hit = finger(code);
    if (!hit) return;
    lastKey = stirred = now;
    hit.key.node.classList.add('is-down');
    hit.key.down = true;
    if (char && char.length === 1 && char !== ' ' && /^(Key|Digit|Minus|Equal|Bracket|Backslash|Semicolon|Quote|Comma|Period|Slash)/.test(code)) {
      const label = hit.key.node.querySelector('text');
      if (label.textContent.toLowerCase() !== char.toLowerCase() && !/shift|alt|ctrl/i.test(label.textContent)) label.textContent = char.toUpperCase();
    }
    if (hit.one.errand) hit.one.errand = null;
    Object.assign(hit.digit, { key: hit.key, held: true, since: now });
    if (code !== 'Space' && !/^(Shift|Control|Alt|Meta)/.test(code)) lastSide = hit.one === hands.L ? 'L' : 'R';
  }

  function release(code, char) {
    code = ALIAS[code] || code;
    if (!keys[code] && char && char.length === 1) code = BY_CHAR[char] || (/[a-z]/i.test(char) ? 'Key' + char.toUpperCase() : /[0-9]/.test(char) ? 'Digit' + char : code);
    const key = keys[code];
    if (!key) return;
    key.node.classList.remove('is-down');
    key.down = false;
    for (const one of [hands.L, hands.R]) for (const digit of one.fingers) if (digit.key === key) { digit.held = false; digit.since = now; }
    stirred = now;
  }

  function rest() {
    for (const code in keys) if (keys[code].down) release(code);
  }

  function tap(code, ms = 70) {
    press(code);
    setTimeout(() => release(code), ms);
  }

  function flurry(text) {
    const codes = [...text.slice(0, 40)].map(char => BY_CHAR[char] || (/[a-z]/i.test(char) ? 'Key' + char.toUpperCase() : /[0-9]/.test(char) ? 'Digit' + char : null)).filter(Boolean);
    codes.slice(0, 14).forEach((code, i) => setTimeout(() => tap(code, 45), i * 38));
  }

  /* Sends a hand to something on the desk and lets it come back: x, y is the spot its index finger and thumb close on. */
  function reach(side, x, y) {
    const one = side === 'left' ? hands.L : hands.R;
    one.errand = { x: x + 140 * one.flip, y: y + 18, until: now + 1.15 };
    stirred = now + 1.2;
  }

  /* ---------- drawing ---------- */

  /* A curled finger or the thumb: a rounded shape from its base to its tip, left open where it joins the back. */
  function outline(bone, tip) {
    const [bx, by] = bone.base, [tx, ty] = tip;
    const dx = tx - bx, dy = ty - by, length = Math.hypot(dx, dy) || 1, nx = -dy / length, ny = dx / length;
    const cx = (bx + tx) / 2 + nx * bone.bend * (length / 90), cy = (by + ty) / 2 + ny * bone.bend * (length / 90);
    const left = [], right = [];
    for (let i = 0; i <= 5; i++) {
      const t = i / 5, u = 1 - t;
      const x = u * u * bx + 2 * u * t * cx + t * t * tx, y = u * u * by + 2 * u * t * cy + t * t * ty;
      let px = 2 * u * (cx - bx) + 2 * t * (tx - cx), py = 2 * u * (cy - by) + 2 * t * (ty - cy);
      const far = Math.hypot(px, py) || 1;
      px /= far; py /= far;
      const half = (bone.wide[0] + (bone.wide[1] - bone.wide[0]) * t) / 2;
      left.push([x - py * half, y + px * half]);
      right.push([x + py * half, y - px * half]);
    }
    const point = ([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`, cap = bone.wide[1] / 2;
    return `M${point(left[0])}L${left.slice(1).map(point).join('L')}A${cap} ${cap} 0 0 0 ${point(right[5])}L${right.slice(0, 5).reverse().map(point).join('L')}`;
  }

  /* The index finger has a joint: from where it starts and where its tip should be, this is where the knuckle goes
     (and where the tip ends up, when it was asked to go further than the finger is long). */
  function knuckle(bone, tx, ty) {
    const [bx, by] = bone.base, [first, second] = bone.bones;
    let dx = tx - bx, dy = ty - by;
    const far = Math.hypot(dx, dy) || 1, span = Math.max(first - second + 8, Math.min(first + second - 3, far));
    dx /= far; dy /= far;
    const along = (first * first - second * second + span * span) / (2 * span), up = Math.sqrt(Math.max(0, first * first - along * along));
    return [[bx + dx * along - dy * up, by + dy * along + dx * up], [bx + dx * span, by + dy * span]];
  }

  function settle(one, dt, t) {
    const busy = one.fingers.filter(digit => digit.key && (digit.held || now - digit.since < 0.28));
    let goal = { x: one.home.x, y: one.home.y + Math.sin(t * 1.3 + one.flip) * 1.6, turn: Math.sin(t * 0.7 + one.flip * 2) * 0.4 };
    if (away) goal = { x: one.home.x + 60 * one.flip, y: one.home.y + 330, turn: 6 * one.flip };
    else if (one.errand && now < one.errand.until) goal = { x: one.errand.x, y: one.errand.y, turn: 0 };
    else if (busy.length) {
      /* A finger covers a small part of the way to its key by itself; the hand carries it the rest of the way. */
      let dx = 0, dy = 0, weight = 0;
      for (const digit of busy) {
        const [hx, hy] = toStage(one, digit.touch[0], digit.touch[1], one.home), w = digit.held ? 1 : 0.5;
        const gx = digit.aim - hx, gy = digit.key.y - hy, far = Math.hypot(gx, gy) || 1;
        const rest = 1 - Math.min(far * SHARE, digit.free * SIZE) / far;
        dx += gx * rest * w; dy += gy * rest * w; weight += w;
      }
      goal = { x: one.home.x + dx / weight, y: one.home.y + dy / weight, turn: Math.max(-5, Math.min(5, (dx / weight) * 0.03)) };
    } else if (one.errand) one.errand = null;
    const ease = 1 - Math.exp(-dt * (away || one.errand ? 7 : 30));
    one.x += (goal.x - one.x) * ease;
    one.y += (goal.y - one.y) * ease;
    one.turn += (goal.turn - one.turn) * ease;

    const [wx, wy] = toStage(one, WRIST[0], WRIST[1]);
    const lean = (Math.atan2(one.elbow[0] - wx, one.elbow[1] - wy) * -180) / Math.PI;
    one.pose.setAttribute('transform', `translate(${one.x.toFixed(1)} ${one.y.toFixed(1)}) rotate(${one.turn.toFixed(2)}) scale(${one.flip * SIZE} ${SIZE})`);
    one.sleeve.setAttribute('transform', `translate(${wx.toFixed(1)} ${wy.toFixed(1)}) rotate(${lean.toFixed(2)}) scale(${SIZE})`);
    const [sx, sy] = toStage(one, -14, 26);
    one.shadow.setAttribute('cx', (sx + 12).toFixed(1));
    one.shadow.setAttribute('cy', (sy + 18).toFixed(1));

    const quick = 1 - Math.exp(-dt * 46), slow = 1 - Math.exp(-dt * 16);
    for (const digit of one.fingers) {
      const active = digit.key && (digit.held || now - digit.since < 0.16);
      const [bx, by] = digit.base, ax = digit.tip[0] - bx, ay = digit.tip[1] - by, reach = Math.hypot(ax, ay);
      let ox, oy;
      if (active) {
        const [kx, ky] = toLocal(one, digit.aim, digit.key.y + 1);
        ox = kx - digit.touch[0]; oy = ky - digit.touch[1];
        const far = Math.hypot(ox, oy), most = digit.free * 1.5;
        if (far > most) { ox *= most / far; oy *= most / far; }
        if (digit.index > 1) {
          /* a curled finger stretches out to a key; it does not pull back into the hand */
          const back = -(ox * ax + oy * ay) / reach - 4;
          if (back > 0) { ox += (ax / reach) * back; oy += (ay / reach) * back; }
        }
      } else {
        const idle = Math.sin(t * 0.9 + digit.index * 1.7 + one.flip) * 1.2;
        ox = (ax / reach) * idle; oy = (ay / reach) * idle;
        if (!digit.held && digit.key && now - digit.since > 0.16) digit.key = null;
      }
      const speed = active ? quick : slow;
      digit.ox += (ox - digit.ox) * speed;
      digit.oy += (oy - digit.oy) * speed;
      digit.down += ((digit.held ? 1 : 0) - digit.down) * quick;
      const sink = digit.down * 2.5;
      const tx = digit.tip[0] + digit.ox - (ax / reach) * sink, ty = digit.tip[1] + digit.oy - (ay / reach) * sink;
      const part = one.parts[digit.index];
      if (digit.bones) {
        const [joint, end] = knuckle(digit, tx, ty);
        const line = `M${bx} ${by}L${joint[0].toFixed(1)} ${joint[1].toFixed(1)}L${end[0].toFixed(1)} ${end[1].toFixed(1)}`;
        part.under.setAttribute('d', line);
        part.edge.setAttribute('d', line);
        part.rosy.setAttribute('cx', (joint[0] + (end[0] - joint[0]) * 0.5).toFixed(1));
        part.rosy.setAttribute('cy', (joint[1] + (end[1] - joint[1]) * 0.5).toFixed(1));
        part.pink.setAttribute('cx', end[0].toFixed(1));
        part.pink.setAttribute('cy', end[1].toFixed(1));
        part.pink.setAttribute('opacity', (0.8 + digit.down * 0.2).toFixed(2));
      } else {
        part.edge.setAttribute('d', outline(digit, [tx, ty]));
        part.pink.setAttribute('cx', (tx + digit.blush[0]).toFixed(1));
        part.pink.setAttribute('cy', (ty + digit.blush[1]).toFixed(1));
        part.pink.setAttribute('opacity', (0.5 + digit.down * 0.5).toFixed(2));
      }
    }
  }

  /* A wide key (the space bar, Enter) is pressed where the finger already is, not in its middle. */
  function aim(one, digit) {
    const slack = Math.max(0, digit.key.half - 30);
    const [homeX] = toStage(one, digit.touch[0], digit.touch[1], one.home);
    return Math.max(digit.key.x - slack, Math.min(digit.key.x + slack, homeX));
  }

  function tick(dt, t) {
    now = t;
    frames++;
    for (const one of [hands.L, hands.R]) for (const digit of one.fingers) if (digit.key) digit.aim = aim(one, digit);
    const lively = t - stirred < 1.2 || [hands.L, hands.R].some(one => one.errand || one.fingers.some(digit => digit.key));
    if (!lively && frames % 4) return;
    settle(hands.L, lively ? dt : dt * 4, t);
    settle(hands.R, lively ? dt : dt * 4, t);
  }

  window.Hands = {
    press, release, rest, tap, flurry, reach, tick,
    sit(value) { away = !value; stirred = now + 1.5; },
    idle: () => now - lastKey,
  };
})();
