(() => {
  'use strict';

  /* What the room looks like. Every function here returns SVG text and nothing moves: room.js puts the picture on the
     page and brings it to life. One light for the whole room: warm, from the upper left, so every shape gets a pale left
     side, a darker right side and a darker foot (see form). */

  const W = 2400, H = 1200, BLEED = 1400;
  const INK = '#3b1f10';
  const BULBS = ['#ff3b30', '#ffc21f', '#35e06a', '#3fa7ff', '#ff5fb0'];
  const BULBS_PALE = ['#ffc0b8', '#fff3b8', '#c4ffd3', '#cbe7ff', '#ffcde6'];
  const BULBS_DEEP = ['#b3160f', '#d07c00', '#108a38', '#1259b8', '#c21f74'];
  const BULBS_OFF = ['#571a16', '#55400f', '#153f1e', '#1a2c4f', '#521d3b'];
  const BOOKS = [
    ['TCP/IP for Reindeer', '#b13431'], ['The Art of Chimney Entry', '#1f5a2c'], ['Sleigh Maintenance, Vol. 3', '#27365f'],
    ['Naughty or Nice: A Statistical Approach', '#d39a2f'], ['640K Ought to Be Enough for Any Elf', '#8f2424'],
    ['Cookies: A Field Guide', '#e5d3b3'], ['Modems of the North: 300 to 2400 Baud', '#2f6b3a'],
    ['A Brief History of Snow', '#b13431'], ['Knots for Ribbons', '#27365f'], ['Who Moved My Coal?', '#1f5a2c'],
  ];
  const GLASS = { x: 342, y: 50, w: 338, h: 524 };

  let seed = 1987;
  const rand = () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const between = (low, high) => low + rand() * (high - low);
  const pick = list => list[Math.floor(rand() * list.length)];
  const n = value => Math.round(value * 10) / 10;

  const ink = (width = 6) => `stroke="${INK}" stroke-width="${width}" stroke-linejoin="round" stroke-linecap="round"`;
  const stops = list => list.map(([at, colour, opacity = 1]) => `<stop offset="${at}" stop-color="${colour}"${opacity < 1 ? ` stop-opacity="${opacity}"` : ''}/>`).join('');
  const grad = (id, list, x1, y1, x2, y2, user) => `<linearGradient id="${id}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"${user ? ' gradientUnits="userSpaceOnUse"' : ''}>${stops(list)}</linearGradient>`;
  const down = (id, list, from, to) => (from === undefined ? grad(id, list, 0, 0, 0, 1) : grad(id, list, 0, from, 0, to, true));
  const across = (id, list) => grad(id, list, 0, 0, 1, 0);
  const round = (id, list, more = '') => `<radialGradient id="${id}"${more ? ' ' + more : ''}>${stops(list)}</radialGradient>`;
  const box = (x, y, w, h, r = 0) => (r
    ? `M${x + r} ${y}h${w - 2 * r}a${r} ${r} 0 0 1 ${r} ${r}v${h - 2 * r}a${r} ${r} 0 0 1${-r} ${r}h${2 * r - w}a${r} ${r} 0 0 1${-r}${-r}v${2 * r - h}a${r} ${r} 0 0 1 ${r}${-r}z`
    : `M${x} ${y}h${w}v${h}h${-w}z`);
  const shadow = (cx, cy, rx, ry, opacity = 1) => `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="url(#g-shadow)" opacity="${opacity}"/>`;
  /* One shape with its shading: the colour, the light and dark sides, the dark foot, then the outline. */
  const form = (d, fill, { width = 6, side = 0.5, foot = 0.5 } = {}) =>
    `<path d="${d}" fill="${fill}"/>` +
    (side ? `<path d="${d}" fill="url(#g-side)" opacity="${side}"/>` : '') +
    (foot ? `<path d="${d}" fill="url(#g-foot)" opacity="${foot}"/>` : '') +
    (width ? `<path d="${d}" fill="none" ${ink(width)}/>` : '');
  const berry = (x, y, r = 7.5) => `<circle cx="${n(x)}" cy="${n(y)}" r="${r}" fill="#d5302a" stroke="#6d0c15" stroke-width="2.5"/><circle cx="${n(x - r * 0.3)}" cy="${n(y - r * 0.35)}" r="${n(r * 0.28)}" fill="#fff" opacity=".8"/>`;
  const snowflake = (x, y, r, colour = '#fff', width = 7) => `<g transform="translate(${x} ${y})" fill="none" stroke="${colour}" stroke-width="${width}" stroke-linecap="round">${
    [0, 60, 120, 180, 240, 300].map(turn => `<path transform="rotate(${turn})" d="M0 0V${-r}M0 ${n(-r * 0.56)}l${n(-r * 0.26)} ${n(-r * 0.22)}M0 ${n(-r * 0.56)}l${n(r * 0.26)} ${n(-r * 0.22)}"/>`).join('')}</g>`;

  function defs() {
    const bulbs = BULBS.map((colour, i) =>
      round('g-halo' + i, [[0, colour, 0.9], [0.18, colour, 0.5], [0.5, colour, 0.16], [1, colour, 0]]) +
      round('g-lit' + i, [[0, '#fff'], [0.3, BULBS_PALE[i]], [0.78, colour], [1, BULBS_DEEP[i]]], 'cx=".4" cy=".36" r=".75"')).join('');
    return `<defs>
      ${down('g-wall', [[0, '#3b170a'], [0.5, '#6b2f17'], [1, '#86411f']], -160, 780)}
      ${down('g-ceiling', [[0, '#1a0803', 0.7], [1, '#1a0803', 0]], -100, 280)}
      ${down('g-floor', [[0, '#1a0803', 0], [1, '#1a0803', 0.45]])}
      ${down('g-under', [[0, '#1c0a04', 0.55], [1, '#1c0a04', 0]])}
      ${across('g-right', [[0, '#1c0a04', 0.5], [1, '#1c0a04', 0]])}
      ${across('g-side', [[0, '#fff', 0.5], [0.28, '#fff', 0], [0.55, '#2a1206', 0], [1, '#2a1206', 0.55]])}
      ${down('g-foot', [[0, '#2a1206', 0], [0.5, '#2a1206', 0], [1, '#2a1206', 0.6]])}
      ${round('g-shadow', [[0, '#1d0b04', 0.62], [0.55, '#1d0b04', 0.3], [1, '#1d0b04', 0]])}
      ${round('g-blush', [[0, '#f8866a', 0.7], [0.5, '#f8866a', 0.38], [1, '#f8866a', 0]])}
      ${round('g-ember', [[0, '#ffab4a', 0.42], [0.45, '#ff8a2a', 0.16], [1, '#ff8a2a', 0]])}
      ${round('g-warm', [[0, '#ffd98a', 0.9], [0.4, '#ffc46a', 0.35], [1, '#ffc46a', 0]])}
      ${down('g-desk', [[0, '#a8683e'], [0.1, '#8f5231'], [0.6, '#7a4127'], [1, '#5d2f1b']], 770, 1200)}
      ${down('g-case', [[0, '#f8e6c9'], [0.55, '#ecd2ac'], [1, '#dcbd92']])}
      ${grad('g-bevel', [[0, '#a17d58'], [0.5, '#c9a67c'], [1, '#ecd3ad']], 0, 0, 1, 1)}
      ${down('g-base', [[0, '#f0d8b4'], [1, '#d3b187']])}
      ${down('g-keys', [[0, '#f1dbb9'], [1, '#e2c59d']])}
      ${round('g-glass', [[0, '#143018'], [1, '#06120a']], 'cx=".5" cy=".45" r=".75"')}
      ${down('g-night', [[0, '#0d1338'], [0.55, '#202a6c'], [1, '#4a51a0']], GLASS.y, GLASS.y + GLASS.h)}
      ${round('g-moon', [[0, '#fff8d8', 0.6], [1, '#fff8d8', 0]])}
      ${round('g-flake', [[0, '#fff', 1], [0.55, '#fff', 0.8], [1, '#fff', 0]])}
      ${round('g-firebox', [[0, '#ffa23a', 0.95], [0.55, '#8a2c10', 0.6], [1, '#1a0c08', 0]], 'cx=".5" cy="1" r="1"')}
      ${round('g-phosphor', [[0, '#6dff8a', 0.2], [1, '#6dff8a', 0]])}
      ${across('g-mug', [[0, '#9a1b16'], [0.16, '#dd3a31'], [0.5, '#c72c25'], [0.84, '#a11e19'], [1, '#78130f']])}
      ${grad('g-tree', [[0, '#3c8a4f'], [0.5, '#27673a'], [1, '#143c25']], 0, 0, 1, 1)}
      ${round('g-globe', [[0, '#f3fbff', 0.6], [0.6, '#a9d3ef', 0.26], [1, '#5d8fc0', 0.45]], 'cx=".35" cy=".3" r=".8"')}
      ${round('g-belly', [[0, '#fffaf2'], [0.7, '#fbeede'], [1, '#e6d2bd']], 'cx=".42" cy=".36" r=".75"')}
      ${round('g-coat', [[0, '#4a3c44'], [0.5, '#2e2329'], [1, '#1c1418']], 'cx=".36" cy=".28" r=".85"')}
      ${round('g-night-room', [[0, '#9fbfa6'], [0.3, '#5c6f9c'], [1, '#222a58']], 'gradientUnits="userSpaceOnUse" cx="1200" cy="760" r="1500"')}
      ${bulbs}
      <clipPath id="c-window"><rect x="${GLASS.x}" y="${GLASS.y}" width="${GLASS.w}" height="${GLASS.h}"/></clipPath>
      <clipPath id="c-chimney"><rect x="-30" y="-900" width="330" height="1680"/></clipPath>
      <clipPath id="c-firebox"><path d="M52 772V574q0-66 66-66h68q66 0 66 66v198z"/></clipPath>
      <clipPath id="c-globe"><circle cx="2262" cy="1000" r="71"/></clipPath>
      <clipPath id="c-mug"><path d="M409 671a113 26 0 0 0 226 0V480H409z"/></clipPath>
      <clipPath id="c-beside"><path d="M-3000-900H687V2100H-3000zM1713-900H6000V2100H1713z"/></clipPath>
      <mask id="m-ginger" maskUnits="userSpaceOnUse" x="-90" y="-104" width="180" height="200"><rect x="-90" y="-104" width="180" height="200" fill="#fff"/></mask>
      <mask id="m-starcookie" maskUnits="userSpaceOnUse" x="-70" y="-70" width="140" height="150"><rect x="-70" y="-70" width="140" height="150" fill="#fff"/></mask>
    </defs>`;
  }

  /* ---------- the back of the room ---------- */

  function wall() {
    let out = `<rect x="${-BLEED}" y="-900" width="${W + 2 * BLEED}" height="1700" fill="url(#g-wall)"/>`;
    for (let y = -806; y < 780; y += 118) {
      out += `<path d="M${-BLEED} ${y}H${W + BLEED}" stroke="#2e1208" stroke-width="6" opacity=".55"/><path d="M${-BLEED} ${y + 6}H${W + BLEED}" stroke="#d08650" stroke-width="2.5" opacity=".2"/>`;
      for (let x = between(60, 320) - BLEED; x < W + BLEED; x += between(380, 720)) out += `<path d="M${n(x)} ${y - 118}V${y}" stroke="#2e1208" stroke-width="4" opacity=".4"/>`;
    }
    for (let i = 0; i < 220; i++) {
      const x = between(-BLEED, W + BLEED), y = between(-100, 765), length = between(50, 230);
      out += `<path d="M${n(x)} ${n(y)}q${n(length / 2)} ${n(between(-5, 5))} ${n(length)} 0" stroke="#3a180b" stroke-width="2.5" fill="none" opacity="${between(0.1, 0.26).toFixed(2)}"/>`;
    }
    for (let i = 0; i < 10; i++) {
      const x = between(0, W), y = between(40, 730), r = between(8, 14);
      out += `<ellipse cx="${n(x)}" cy="${n(y)}" rx="${n(r)}" ry="${n(r * 0.6)}" fill="#3a180b" opacity=".4"/><ellipse cx="${n(x)}" cy="${n(y)}" rx="${n(r + 9)}" ry="${n(r * 0.6 + 6)}" fill="none" stroke="#3a180b" stroke-width="2" opacity=".25"/>`;
    }
    return out + `<rect x="${-BLEED}" y="-900" width="${W + 2 * BLEED}" height="1180" fill="url(#g-ceiling)"/>
      <ellipse cx="240" cy="560" rx="780" ry="640" fill="url(#g-ember)"/>
      <rect x="${-BLEED}" y="690" width="${W + 2 * BLEED}" height="82" fill="url(#g-floor)"/>`;
  }

  function garland(x, y, width) {
    let back = '', front = '', lights = '';
    for (let at = x; at < x + width; at += 22) back += `<ellipse cx="${at + 11}" cy="${n(y + between(2, 12))}" rx="26" ry="15" transform="rotate(${n(between(-30, 30))} ${at + 11} ${y + 6})" fill="#1c4f2c" stroke="#0e2a17" stroke-width="3"/>`;
    for (let at = x + 6; at < x + width; at += 26) front += `<ellipse cx="${at + 13}" cy="${n(y + between(-6, 4))}" rx="24" ry="13" transform="rotate(${n(between(-34, 34))} ${at + 13} ${y})" fill="${pick(['#2f7a43', '#3a8a4e', '#27693a'])}" stroke="#0e2a17" stroke-width="3"/>`;
    for (let at = x + 34; at < x + width; at += 72) front += berry(at, y + 2) + berry(at + 13, y - 5);
    for (let at = x + 62; at < x + width; at += 72) lights += `<g class="twinkle fairy" style="animation-delay:${between(-3, 0).toFixed(2)}s"><circle cx="${at}" cy="${y - 6}" r="24" fill="url(#g-warm)"/><circle cx="${at}" cy="${y - 6}" r="5" fill="#fff3c2"/></g>`;
    return back + front + lights;
  }

  /* A bumpy outline for things made of fur. */
  const fluff = (x, y, w, h, bumps) => {
    const step = w / bumps, r = n(step * 0.62), side = n(h * 0.62);
    return `M${x} ${y}${`a${r} ${r} 0 0 1 ${n(step)} 0`.repeat(bumps)}a${side} ${side} 0 0 1 0 ${h}${`a${r} ${r} 0 0 1 ${n(-step)} 0`.repeat(bumps)}a${side} ${side} 0 0 1 0 ${-h}z`;
  };

  /* A stuffed stocking on a loop of ribbon: it throws a shadow on the stones, has a heel and a toe of another colour,
     a cuff of fur, and something sticking out of it. */
  function stocking(id, x, y, colour, pale, trim, cane) {
    const body = `M${x - 30} ${y + 40}C${x - 35} ${y + 80} ${x - 30} ${y + 104} ${x - 35} ${y + 128}C${x - 44} ${y + 162} ${x - 26} ${y + 197} ${x + 8} ${y + 198}C${x + 30} ${y + 200} ${x + 56} ${y + 199} ${x + 68} ${y + 187}C${x + 86} ${y + 168} ${x + 74} ${y + 136} ${x + 50} ${y + 134}C${x + 36} ${y + 134} ${x + 30} ${y + 122} ${x + 30} ${y + 104}V${y + 40}z`;
    const loop = `M${x - 5} ${y + 24}q-10-26 5-26t5 26`, stick = `M${x + 10} ${y + 32}V${y - 2}q0-16 13-16t13 14`;
    const stuffing = cane
      ? `<path d="${stick}" fill="none" stroke="${INK}" stroke-width="14" stroke-linecap="round"/><path d="${stick}" fill="none" stroke="#fffaf0" stroke-width="8.5" stroke-linecap="round"/>
        <path d="${stick}" fill="none" stroke="#d5302a" stroke-width="8.5" stroke-dasharray="7 8"/>`
      : `<g transform="rotate(-10 ${x - 8} ${y + 8})">${form(box(x - 26, y - 12, 34, 40, 4), '#e9c46a', { width: 4, side: 0.3, foot: 0.3 })}<path d="M${x - 9} ${y - 12}v40M${x - 26} ${y + 2}h34" stroke="#d5302a" stroke-width="6"/></g>
        <ellipse cx="${x + 18}" cy="${y + 6}" rx="16" ry="8" transform="rotate(-38 ${x + 18} ${y + 6})" fill="#3a8a4e" stroke="#0e2a17" stroke-width="3"/>${berry(x + 9, y + 14, 6)}`;
    return `<clipPath id="${id}"><path d="${body}"/></clipPath>
      <path d="${body}" fill="#1d0b04" opacity=".3" transform="translate(10 12)"/>
      <path d="${loop}" fill="none" stroke="${INK}" stroke-width="10" stroke-linecap="round"/><path d="${loop}" fill="none" stroke="${colour}" stroke-width="5" stroke-linecap="round"/>
      <circle cx="${x}" cy="${y - 1}" r="5.5" fill="#d9a441" stroke="${INK}" stroke-width="3"/>
      ${stuffing}
      <path d="${body}" fill="${colour}"/>
      <g clip-path="url(#${id})">
        <circle cx="${x + 74}" cy="${y + 172}" r="36" fill="${trim}" stroke="${INK}" stroke-width="4"/>
        <circle cx="${x - 40}" cy="${y + 188}" r="36" fill="${trim}" stroke="${INK}" stroke-width="4"/>
        <path d="M${x - 34} ${y + 92}l11-9 11 9 11-9 11 9 11-9 11 9" fill="none" stroke="${trim}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M${x - 22} ${y + 58}C${x - 27} ${y + 84} ${x - 22} ${y + 108} ${x - 27} ${y + 130}" fill="none" stroke="${pale}" stroke-width="8" stroke-linecap="round" opacity=".6"/>
        <path d="${body}" fill="url(#g-side)" opacity=".4"/><path d="${body}" fill="url(#g-foot)" opacity=".5"/>
        <path d="M${x - 44} ${y + 40}h88v14q-44 12-88 0z" fill="#2a1206" opacity=".3"/>
      </g>
      <path d="${body}" fill="none" ${ink(5)}/>
      <path d="M${x + 30} ${y + 108}q-10 8-22 4M${x + 34} ${y + 122}q-10 8-22 8" fill="none" stroke="${INK}" stroke-width="3" stroke-linecap="round" opacity=".5"/>
      ${form(fluff(x - 38, y + 17, 76, 28, 4), '#fff8f1', { width: 5, side: 0.25, foot: 0.4 })}
      <path d="M${x - 32} ${y + 41}q32 8 64 0" fill="none" stroke="#d9c7b8" stroke-width="5" stroke-linecap="round"/>`;
  }

  function wreath(x, y, r) {
    let out = `<circle cx="${x}" cy="${y}" r="${r - 10}" fill="none" stroke="${INK}" stroke-width="58" opacity=".24" transform="translate(8 10)"/>
      <circle cx="${x}" cy="${y}" r="${r - 10}" fill="none" stroke="#143c25" stroke-width="52"/>`;
    for (let ring = 0; ring < 2; ring++) {
      for (let i = 0; i < 24; i++) {
        const a = ((i + ring * 0.5) / 24) * Math.PI * 2, at = r - 10 + (ring ? -8 : 10) + between(-6, 6);
        const cx = n(x + Math.cos(a) * at), cy = n(y + Math.sin(a) * at);
        out += `<ellipse cx="${cx}" cy="${cy}" rx="26" ry="13" transform="rotate(${n((a * 180) / Math.PI + between(40, 90))} ${cx} ${cy})" fill="${ring ? pick(['#3a8a4e', '#449a58']) : pick(['#27693a', '#2f7a43'])}" stroke="#0e2a17" stroke-width="3"/>`;
      }
    }
    for (let i = 0; i < 8; i++) {
      const a = between(0, Math.PI * 2);
      out += berry(x + Math.cos(a) * (r - 12), y + Math.sin(a) * (r - 12));
    }
    return out + `${form(`M${x - 8} ${y + r - 12}l-24 60 24-12 8 20 8-20 24 12-24-60z`, '#a31f19', { width: 4.5, side: 0.4, foot: 0.3 })}
      ${form(`M${x} ${y + r - 18}q-48-38-64 2 10 34 64-2 54 36 64 2-16-40-64-2z`, '#d5302a', { width: 4.5, side: 0.4, foot: 0.3 })}
      <circle cx="${x}" cy="${y + r - 16}" r="12" fill="#e6433c" ${ink(4.5)}/>`;
  }

  function fireplace() {
    let stones = '';
    for (let row = 0, y = -140; y < 780; row++, y += 64) {
      for (let x = row % 2 ? -72 : -30; x < 300;) {
        const width = between(78, 124);
        stones += `<rect x="${n(x + 3)}" y="${y + 3}" width="${n(width - 6)}" height="58" rx="14" fill="${pick(['#a9968a', '#9a877a', '#b5a296', '#8f7d71'])}" stroke="#4f3d33" stroke-width="3.5"/>
          <path d="M${n(x + 16)} ${y + 13}h${n(width - 38)}" stroke="#e0d2c6" stroke-width="5" stroke-linecap="round" opacity=".45"/>
          <path d="M${n(x + 18)} ${y + 52}h${n(width - 36)}" stroke="#4f3d33" stroke-width="5" stroke-linecap="round" opacity=".3"/>`;
        x += width;
      }
    }
    const mouth = 'M52 772V574q0-66 66-66h68q66 0 66 66v198z';
    return `<g id="fireplace">
      <rect x="-30" y="-900" width="330" height="1680" fill="#6b5a51"/>
      <g clip-path="url(#c-chimney)">${stones}</g>
      <rect x="-30" y="-900" width="330" height="1680" fill="url(#g-side)" opacity=".4"/>
      <rect x="298" y="-900" width="26" height="1680" fill="#43332b"/>
      <path d="M299-900V780M324-900V780" fill="none" ${ink(4)} opacity=".8"/>
      <rect x="324" y="-900" width="84" height="1680" fill="url(#g-right)"/>
      <ellipse cx="152" cy="650" rx="260" ry="250" fill="url(#g-warm)" opacity=".42"/>
      <path d="${mouth}" fill="none" stroke="${INK}" stroke-width="54" stroke-linejoin="round"/>
      <path d="${mouth}" fill="none" stroke="#b9a69a" stroke-width="42" stroke-linejoin="round"/>
      <path d="M31 720h42M31 660h42M31 600h42M231 720h42M231 660h42M231 600h42M56 513l31 30M248 513l-31 30M152 487v42M104 492l8 40M200 492l-8 40" stroke="#4f3d33" stroke-width="4" stroke-linecap="round"/>
      <path d="${mouth}" fill="#140805" ${ink(6)}/>
      <g clip-path="url(#c-firebox)">
        <path d="M52 600h200M52 660h200M52 720h200M100 508v92M152 600v60M204 508v92M90 660v60M214 660v60" stroke="#2c1710" stroke-width="4"/>
        <rect x="40" y="480" width="230" height="300" fill="url(#g-firebox)"/>
        <g id="hearth" class="hot" data-egg="fire">
          <rect x="44" y="500" width="220" height="280" fill="#000" opacity="0"/>
          <path d="M76 772l16-38h22l-10 38zM200 772l-10-38h22l16 38z" fill="#1d120b"/>
          <rect x="66" y="728" width="178" height="32" rx="16" fill="#5a3320" ${ink(4)}/>
          <rect x="90" y="704" width="132" height="30" rx="15" fill="#6f4027" ${ink(4)}/>
          <ellipse cx="212" cy="719" rx="9" ry="13" fill="#b9814f" ${ink(3)}/><ellipse cx="78" cy="744" rx="10" ry="14" fill="#b9814f" ${ink(3)}/>
          <path id="flame3" fill="#e2441a"/><path id="flame2" fill="#ff8f1f"/><path id="flame1" fill="#ffe28a"/>
          <g id="sparks"></g>
        </g>
        <path d="M52 772V574q0-66 66-66h68q66 0 66 66v198" fill="none" stroke="#000" stroke-width="30" opacity=".35"/>
      </g>
      <rect x="-44" y="452" width="384" height="40" fill="url(#g-under)"/>
      <path d="M-34 388h356l22 18h-400z" fill="#a8683d" ${ink(5)}/>
      ${form(box(-44, 404, 388, 50, 8), '#70381d', { side: 0.35, foot: 0.6 })}
      <path d="M-30 415h360" stroke="#c98a58" stroke-width="5" opacity=".65" stroke-linecap="round"/>
      <g id="garland">${garland(-14, 392, 336)}</g>
      <g class="hot" data-egg="stocking" style="transform-origin:96px 452px">${stocking('c-sock1', 96, 452, '#c22a22', '#f0776c', '#fbf3e8', true)}</g>
      <g class="hot" data-egg="stocking" style="transform-origin:214px 452px">${stocking('c-sock2', 214, 452, '#2c7a43', '#6fbf82', '#e9c46a', false)}</g>
      <g id="wreath" class="hot" data-egg="wreath" style="transform-origin:150px 232px">${wreath(150, 232, 90)}</g>
    </g>`;
  }

  function windowScene() {
    const { x: gx, y: gy, w: gw, h: gh } = GLASS, right = gx + gw, low = gy + gh;
    let stars = '';
    for (let i = 0; i < 30; i++) {
      stars += `<circle ${i % 3 ? '' : 'class="star"'} cx="${n(between(gx + 4, right - 4))}" cy="${n(between(gy + 6, gy + 280))}" r="${n(between(1.2, 2.8))}" fill="#fff" style="animation-delay:${between(-6, 0).toFixed(2)}s"/>`;
    }
    const pine = (x, y, size, colour = '#1d4b47') => {
      let out = `<rect x="${n(x - size * 0.06)}" y="${n(y - size * 0.1)}" width="${n(size * 0.12)}" height="${n(size * 0.2)}" fill="#2a1830"/>`;
      for (let tier = 0; tier < 3; tier++) {
        const top = y - size + tier * size * 0.27, half = size * (0.2 + tier * 0.13), base = top + size * 0.46;
        out += `<path d="M${x} ${n(top)}L${n(x + half)} ${n(base)}H${n(x - half)}z" fill="${colour}" stroke="#0b2226" stroke-width="3" stroke-linejoin="round"/>
          <path d="M${x} ${n(top)}l${n(half * 0.6)} ${n(size * 0.27)}q${n(-half * 0.3)} ${n(-size * 0.07)} ${n(-half * 0.6)} 0q${n(-half * 0.28)} ${n(size * 0.06)} ${n(-half * 0.6)} 0z" fill="#eef0fb"/>`;
      }
      return out;
    };
    const pane = (x, y) => `<circle class="paneglow" cx="${x + 12}" cy="${y + 14}" r="40" fill="url(#g-warm)" opacity=".55"/>
      <rect class="lit" x="${x}" y="${y}" width="24" height="28" rx="3" fill="#ffd27a" stroke="#2a1830" stroke-width="3" style="animation-delay:${between(-9, 0).toFixed(1)}s"/>
      <path d="M${x + 12} ${y}v28M${x} ${y + 14}h24" stroke="#2a1830" stroke-width="2.5"/>`;
    const drift = (x0, x1, y, high, deep) => {
      let d = `M${x0} ${y}`, x = x0;
      while (x < x1) {
        const width = Math.min(between(34, 64), x1 - x);
        d += `q${n(width / 2)} ${n(-between(high * 0.5, high))} ${n(width)} 0`;
        x += width;
      }
      return `<path d="${d}V${y + deep}H${x0}z" fill="#f4f6ff" stroke="#a6b0e0" stroke-width="2.5" stroke-linejoin="round"/>`;
    };
    return `<g id="outside" clip-path="url(#c-window)">
      <rect x="${gx}" y="${gy}" width="${gw}" height="${gh}" fill="url(#g-night)"/>
      ${stars}
      <circle cx="412" cy="126" r="82" fill="url(#g-moon)"/><circle id="moon" cx="412" cy="126" r="32" fill="#fff6cf"/>
      <circle cx="402" cy="117" r="7" fill="#efe2ab"/><circle cx="423" cy="138" r="5" fill="#efe2ab"/><circle cx="426" cy="112" r="3" fill="#efe2ab"/>
      <g id="sleigh" opacity="0"><path d="M0 0q10 8 26 6l10-10h-8l-6 6q-12 0-22-2zM44-6l18-4 4 4-6 2 8 4-2 4-12-6zM72-12l18-4 4 4-6 2 8 4-2 4-12-6zM100-18l18-4 4 4-6 2 8 4-2 4-12-6z" fill="#080b24"/><path d="M36-2l10-2M66-6l8-4M94-12l8-4" stroke="#080b24" stroke-width="2"/><circle cx="124" cy="-22" r="3.5" fill="#ff4a3d"/></g>
      <path d="M${gx} 436q70-56 160-26t178-22V${low}H${gx}z" fill="#6c75c0"/>
      ${pine(604, 452, 64, '#2a4a6a')}${pine(424, 450, 52, '#2a4a6a')}
      <path d="M${gx} 474q90-40 170-14t168-12V${low}H${gx}z" fill="#9aa3df"/>
      <g id="cottage">
        <ellipse class="paneglow" cx="492" cy="528" rx="100" ry="16" fill="#ffd27a" opacity=".3"/>
        <rect x="528" y="392" width="18" height="40" fill="#4a2836" stroke="#2a1830" stroke-width="3"/><path d="M524 392q11-12 26 0z" fill="#eef0fb" stroke="#8f98cf" stroke-width="2.5"/>
        <rect x="430" y="442" width="128" height="74" fill="#5b2f3c" stroke="#2a1830" stroke-width="3.5"/>
        <path d="M430 448h128v10H430z" fill="#2a1830" opacity=".35"/>
        <path d="M410 450L494 384L578 450z" fill="#eef0fb" stroke="#8f98cf" stroke-width="3.5" stroke-linejoin="round"/>
        <path d="M424 446q70-10 140 0" fill="none" stroke="#b8c0ea" stroke-width="4" stroke-linecap="round"/>
        ${pane(438, 466)}${pane(526, 466)}
        <rect x="470" y="478" width="24" height="38" rx="3" fill="#3a1c26" stroke="#2a1830" stroke-width="3"/><circle cx="489" cy="498" r="2.5" fill="#ffd27a"/>
        <g id="doorway" display="none"><rect x="470" y="478" width="24" height="38" rx="3" fill="#ffd27a" stroke="#2a1830" stroke-width="3"/>
          <path d="M469 478l-11 5v32l11 3z" fill="#3a1c26" stroke="#2a1830" stroke-width="2.5" stroke-linejoin="round"/></g>
        <g id="smoke" opacity=".75"><circle class="puff" cx="537" cy="384" r="10" fill="#cfd3ee"/><circle class="puff" cx="537" cy="384" r="10" fill="#cfd3ee" style="animation-delay:-1.6s"/><circle class="puff" cx="537" cy="384" r="10" fill="#cfd3ee" style="animation-delay:-3.2s"/></g>
      </g>
      ${pine(374, 552, 200)}${pine(650, 540, 150)}
      <path d="M${gx} 528q80-28 160-10t178-12V${low}H${gx}z" fill="#eef0fb"/>
      <path d="M${gx} 552q90-18 170-6t168-8V${low}H${gx}z" fill="#cfd5f4" opacity=".7"/>
      <ellipse id="doorlight" cx="482" cy="524" rx="30" ry="8" fill="#ffd27a" opacity=".5" display="none"/>
      <g id="snowplay"></g>
      <g id="snowfall"></g>
      ${drift(gx, right, 302, 24, 10)}${drift(gx, right, low - 8, 30, 30)}
      <path d="M${gx} ${gy}q64 10 82 82-60-16-82-82zM${right} ${gy}q-56 10-70 70 50-12 70-70zM${gx} 290q40-4 52-44-36 6-52 44z" fill="#fff" opacity=".17"/>
      <path d="M${gx} 262L474 ${gy}h46L${gx} 346z" fill="#fff" opacity=".05"/>
      <path d="M${gx} ${gy}h${gw}v18H${gx + 16}v${gh - 18}h-16z" fill="#060a22" opacity=".5"/>
    </g>`;
  }

  function windowFrame() {
    const { x: gx, y: gy, w: gw, h: gh } = GLASS;
    return `<g id="window">
      <rect x="296" y="636" width="424" height="34" fill="url(#g-under)"/>
      ${form(box(310, 18, 402, 588, 10), '#8f4525', { side: 0.35, foot: 0.3 })}
      <rect x="320" y="28" width="382" height="568" rx="6" fill="none" stroke="#d08650" stroke-width="4" opacity=".5"/>
      <rect x="334" y="42" width="354" height="540" rx="4" fill="#5a2713" ${ink(4)}/>
      <rect x="${gx}" y="${gy}" width="${gw}" height="${gh}" fill="#0d1338"/>
      ${windowScene()}
      <rect class="hot" data-egg="window" x="${gx}" y="${gy}" width="${gw}" height="${gh}" fill="#000" opacity="0"/>
      <rect x="${gx}" y="${gy}" width="${gw}" height="${gh}" fill="none" ${ink(5)}/>
      ${form(box(502, gy, 18, gh), '#8f4525', { width: 4, side: 0.5, foot: 0 })}
      ${form(box(gx, 300, gw, 18), '#8f4525', { width: 4, side: 0, foot: 0.6 })}
      <path d="M${gx + 4} 304h${gw - 8}" stroke="#d08650" stroke-width="3" opacity=".6" stroke-linecap="round"/>
      <path d="M300 588h408l14 16H286z" fill="#b97042" ${ink(5)}/>
      ${form(box(286, 602, 436, 34, 6), '#93482a', { side: 0.35, foot: 0.55 })}
      <path d="M296 611h416" stroke="#e09a62" stroke-width="4" opacity=".6" stroke-linecap="round"/>
      <g id="candle" class="hot" data-egg="candle">
        <ellipse cx="386" cy="598" rx="34" ry="10" fill="#c9963b" ${ink(4)}/><ellipse cx="386" cy="595" rx="22" ry="5" fill="#8a6420"/>
        ${form(box(372, 520, 28, 76, 6), '#fbf3e8', { width: 4, side: 0.5, foot: 0.35 })}
        <path d="M376 526q4 16-2 26" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".8"/>
        <path d="M386 520v-12" stroke="${INK}" stroke-width="3.5" stroke-linecap="round"/>
        <circle id="candleglow" cx="386" cy="488" r="84" fill="url(#g-warm)" opacity=".6"/>
        <path id="candleflame" d="M386 468q18 24 0 44-18-20 0-44z" fill="#ffd98a" stroke="#f08a24" stroke-width="3.5" style="transform-origin:386px 512px"/>
      </g>
    </g>`;
  }

  function lights() {
    const hooks = [[-420, 40], [-40, 60], [300, 22], [740, 30], [1660, 30], [2090, 22], [2440, 60], [2820, 40]];
    const glass = 'M-11 15C-25 28-24 60 0 70C24 60 25 28 11 15Z';
    let wire = '', bulbs = '', index = 0;
    for (let i = 0; i + 1 < hooks.length; i++) {
      if (i === 3) continue;
      const [x0, y0] = hooks[i], [x1, y1] = hooks[i + 1];
      const cx = (x0 + x1) / 2, cy = Math.max(y0, y1) + (x1 - x0) * 0.46;
      wire += `M${x0} ${y0}Q${cx} ${n(cy)} ${x1} ${y1}`;
      const count = Math.round((x1 - x0) / 86);
      for (let k = 1; k < count; k++) {
        const t = k / count, u = 1 - t;
        const x = u * u * x0 + 2 * u * t * cx + t * t * x1, y = u * u * y0 + 2 * u * t * cy + t * t * y1;
        const slope = (Math.atan2(2 * u * (cy - y0) + 2 * t * (y1 - cy), 2 * u * (cx - x0) + 2 * t * (x1 - cx)) * 180) / Math.PI;
        const colour = index % BULBS.length;
        bulbs += `<g class="bulb hot" data-egg="bulb" data-index="${index}" transform="translate(${n(x)} ${n(y)}) rotate(${n(slope * 0.55 + between(-13, 13))})">
          <circle class="bulb__glow" r="118" cy="42" fill="url(#g-halo${colour})"/>
          <rect x="-10" y="-4" width="20" height="21" rx="5" fill="#1d5a33" stroke="#0c2a17" stroke-width="3.5"/>
          <path d="M-6 3h12M-6 9h12" stroke="#4a9a62" stroke-width="2" opacity=".8"/>
          <path d="${glass}" fill="${BULBS_OFF[colour]}" stroke="#24100a" stroke-width="3.5" stroke-linejoin="round"/>
          <path class="bulb__glass" d="${glass}" fill="url(#g-lit${colour})" stroke="${BULBS_DEEP[colour]}" stroke-width="2.5" stroke-linejoin="round"/>
          <path class="bulb__shine" d="M-9 30q-5 13 1 25" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" opacity=".85"/>
        </g>`;
        index++;
      }
    }
    return `<g id="lights"><path d="${wire}" fill="none" stroke="#0c2a17" stroke-width="10" stroke-linecap="round"/>
      <path class="hot" data-egg="wire" d="${wire}" fill="none" stroke="#1f6a3a" stroke-width="6" stroke-linecap="round"/>${bulbs}
      ${[hooks[2], hooks[5]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="9" fill="#d9a441" stroke="${INK}" stroke-width="3.5"/><circle cx="${x - 3}" cy="${y - 3}" r="3" fill="#fff3c2"/>`).join('')}</g>`;
  }

  function shelf() {
    let out = '', x = 1766;
    BOOKS.forEach(([title, colour], i) => {
      const width = [46, 54, 42, 60, 48, 40, 52, 46, 38, 50][i], height = [262, 300, 236, 284, 250, 226, 292, 258, 232, 270][i];
      const tilt = i === 5 ? -9 : 0, top = 446 - height, pale = colour === '#e5d3b3', gold = pale ? '#8a6a3a' : '#f0cf78';
      out += `<g transform="rotate(${tilt} ${x} 446)"><g class="book hot" data-egg="book" data-title="${title}">
        ${form(box(x, top, width, height, 7), colour, { width: 4.5, side: 0.8, foot: 0.25 })}
        <path d="M${x + 7} ${top + 26}h${width - 14}M${x + 7} ${top + 38}h${width - 14}M${x + 7} ${top + height - 30}h${width - 14}" stroke="${gold}" stroke-width="4" opacity=".9"/>
        <rect x="${n(x + width * 0.26)}" y="${top + 62}" width="${n(width * 0.48)}" height="${n(height * 0.34)}" rx="4" fill="${pale ? '#8a6a3a' : '#fbf3e8'}" opacity=".55"/>
      </g></g>`;
      x += width + (i === 5 ? 18 : 3);
    });
    return `<g id="shelf">
      <rect x="1738" y="478" width="592" height="92" fill="url(#g-under)"/>
      <path d="M1806 480v62q0 14 30 14M2120 480v62q0 14-30 14" fill="none" stroke="${INK}" stroke-width="10" stroke-linecap="round"/>
      ${out}
      <path d="M1750 436h568l12 14H1738z" fill="#b97042" ${ink(5)}/>
      ${form(box(1738, 448, 592, 32, 6), '#8a4526', { side: 0.3, foot: 0.6 })}
      <path d="M1748 457h572" stroke="#e09a62" stroke-width="4" opacity=".55" stroke-linecap="round"/>
    </g>`;
  }

  function tree() {
    const X = 2340, tiers = [[104, 64, 250], [180, 186, 424], [262, 338, 614], [344, 500, 806]];
    const scallop = (half, top, low) => {
      let d = `M${X} ${top}L${X + half} ${low}`;
      const count = Math.round(half / 34);
      for (let k = 0; k < count * 2; k++) d += `q${n(-half / count / 2)} 28 ${n(-half / count)} 0`;
      return d + 'z';
    };
    let out = `<rect x="${X - 34}" y="700" width="68" height="110" fill="#5a3320" ${ink(5)}/>`;
    tiers.slice().reverse().forEach(([half, top, low], i) => {
      const upper = tiers[tiers.length - 2 - i];
      out += form(scallop(half, top, low), 'url(#g-tree)', { side: 0.35, foot: 0 });
      if (upper) out += `<path d="${scallop(upper[0], upper[1], upper[2])}" fill="#0b2415" opacity=".5" transform="translate(0 26)"/>`;
    });
    let tufts = '';
    for (let i = 0; i < 26; i++) {
      const y = between(170, 770), half = 24 + (y - 90) * 0.4, x = between(X - half, Math.min(2410, X + half * 0.5));
      tufts += `<path d="M${n(x)} ${n(y)}q10 8 22 2" fill="none" stroke="#5fb574" stroke-width="4" stroke-linecap="round" opacity=".5"/>`;
    }
    let trim = '';
    [[2202, 372, 2490, 330], [2140, 552, 2530, 500], [2088, 722, 2580, 668]].forEach(([x0, y0, x1, y1]) => {
      trim += `<path d="M${x0} ${y0}Q${(x0 + x1) / 2} ${Math.max(y0, y1) + 64} ${x1} ${y1}" fill="none" stroke="#f3cf6c" stroke-width="8" stroke-linecap="round" stroke-dasharray="2 14"/>`;
    });
    const balls = [[2270, 304, '#d5302a'], [2368, 272, '#e9c46a'], [2222, 456, '#4aa8ff'], [2326, 424, '#d5302a'], [2390, 480, '#e9c46a'],
      [2166, 616, '#e9c46a'], [2258, 584, '#d5302a'], [2348, 646, '#4aa8ff'], [2396, 594, '#d5302a'], [2126, 730, '#d5302a'], [2228, 750, '#4aa8ff'], [2318, 736, '#e9c46a']];
    let ornaments = '';
    balls.forEach(([x, y, colour]) => {
      ornaments += `<g class="ornament hot" data-egg="ornament" style="transform-origin:${x}px ${y - 28}px"><path d="M${x} ${y - 30}v10" stroke="${INK}" stroke-width="3.5"/>
        <rect x="${x - 5}" y="${y - 23}" width="10" height="8" rx="2" fill="#e9c46a" stroke="${INK}" stroke-width="2.5"/>
        <circle cx="${x}" cy="${y}" r="19" fill="${colour}" ${ink(4)}/><path d="M${x + 6} ${y + 13}a16 16 0 0 0 8-18" fill="none" stroke="#2a1206" stroke-width="5" stroke-linecap="round" opacity=".3"/>
        <circle cx="${x - 6}" cy="${y - 7}" r="5.5" fill="#fff" opacity=".8"/></g>`;
    });
    let twinkles = '';
    for (let i = 0; i < 24; i++) {
      const y = between(170, 770), half = 30 + (y - 90) * 0.4, x = between(X - half, Math.min(2410, X + half));
      const colour = i % BULBS.length;
      twinkles += `<g class="twinkle" style="animation-delay:${between(-4, 0).toFixed(2)}s"><circle cx="${n(x)}" cy="${n(y)}" r="40" fill="url(#g-halo${colour})"/><circle cx="${n(x)}" cy="${n(y)}" r="7.5" fill="url(#g-lit${colour})" stroke="#0e2a17" stroke-width="2"/></g>`;
    }
    return `<g id="tree">${out}${tufts}${trim}${ornaments}<g id="treelights">${twinkles}</g>
      <g id="treestar" class="hot" data-egg="star" style="transform-origin:${X}px 70px"><circle cx="${X}" cy="70" r="92" fill="url(#g-warm)" opacity=".75"/>
      <path d="M${X} 20l15 33 36 4-27 24 8 36-32-19-32 19 8-36-27-24 36-4z" fill="#ffd23e" ${ink(5)}/>
      <path d="M${X} 34l8 22 20 3-15 13" fill="none" stroke="#fff6c2" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" opacity=".8"/></g></g>`;
  }

  /* What the wall catches from the things in front of it: drawn last in the back of the room. */
  function cast() {
    return `<g id="cast" pointer-events="none">
      ${[[1040, 0.2], [1060, 0.14], [1084, 0.1]].map(([width, opacity]) => `<rect x="700" y="20" width="${width}" height="716" rx="50" fill="#170803" opacity="${opacity}"/>`).join('')}
      ${shadow(1908, 650, 300, 280, 0.75)}
    </g>`;
  }

  /* ---------- the desk and what stands on it ---------- */

  function desk() {
    let out = `<rect x="${-BLEED}" y="770" width="${W + 2 * BLEED}" height="1330" fill="url(#g-desk)"/>
      <path d="M${-BLEED} 773H${W + BLEED}" stroke="#e6b083" stroke-width="5" opacity=".7"/><path d="M${-BLEED} 781H${W + BLEED}" stroke="#3a180b" stroke-width="3" opacity=".3"/>
      <path d="M${-BLEED} 914H${W + BLEED}M${-BLEED} 1074H${W + BLEED}" stroke="#3a180b" stroke-width="4" opacity=".28"/>
      <path d="M${-BLEED} 918H${W + BLEED}M${-BLEED} 1078H${W + BLEED}" stroke="#d99a68" stroke-width="2" opacity=".18"/>`;
    for (let i = 0; i < 150; i++) {
      const x = between(-BLEED, W + BLEED), y = between(796, 1196), length = between(120, 560);
      out += `<path d="M${n(x)} ${n(y)}q${n(length / 2)} ${n(between(-7, 7))} ${n(length)} 0" stroke="#3a180b" stroke-width="${between(1.5, 3.2).toFixed(1)}" fill="none" opacity="${between(0.07, 0.2).toFixed(2)}"/>`;
    }
    return out + `<ellipse cx="200" cy="930" rx="760" ry="330" fill="url(#g-ember)" opacity=".7"/>`;
  }

  function modem() {
    const leds = [0, 1, 2, 3, 4, 5, 6].map(i => `<circle class="modemled" cx="${84 + i * 27}" cy="917" r="6.5" fill="#5a1d14" stroke="#1d120b" stroke-width="2"/>`).join('');
    return `<g id="modem" class="hot" data-egg="modem">
      ${shadow(184, 944, 220, 30)}
      <path d="M40 884q-40-14-66-90" fill="none" stroke="#1d120b" stroke-width="9" stroke-linecap="round"/>
      <path d="M60 852h242l28 46H30z" fill="#f4dfc0" ${ink(5)}/>
      <path d="M92 866h178M86 878h190" stroke="#c9a67c" stroke-width="4" stroke-linecap="round" opacity=".8"/>
      ${form(box(30, 896, 300, 46, 7), '#d9b88f', { width: 5, side: 0.3, foot: 0.55 })}
      <rect x="64" y="904" width="200" height="26" rx="7" fill="#1d120b" ${ink(3)}/>
      ${leds}
      <text x="296" y="924" text-anchor="middle" font-size="12" font-family="monospace" font-weight="700" fill="#8f6b48">2400</text>
    </g>`;
  }

  function radio() {
    let grille = '';
    for (let i = 0; i < 6; i++) grille += `<path d="M2120 ${750 + i * 13}h104" stroke="#8a6a3a" stroke-width="5" stroke-linecap="round"/>`;
    return `<g id="radio" class="hot" data-egg="radio">
      ${shadow(2224, 850, 190, 26)}
      <path d="M2318 722l66-128" stroke="#9aa0aa" stroke-width="5" stroke-linecap="round"/><circle cx="2384" cy="594" r="7" fill="#d3d8e0" ${ink(3)}/>
      <path d="M2110 708h232l12 14h-256z" fill="#b97042" ${ink(5)}/>
      ${form(box(2092, 720, 268, 130, 20), '#8a5430', { side: 0.4, foot: 0.55 })}
      <rect x="2110" y="740" width="124" height="90" rx="12" fill="#e5d3b3" ${ink(4)}/>${grille}
      <rect x="2250" y="742" width="92" height="38" rx="8" fill="#fff6dc" ${ink(4)}/>
      <path d="M2258 770h76M2264 762v8M2280 762v8M2296 762v8M2312 762v8M2328 762v8" stroke="#8a6a3a" stroke-width="2.5"/>
      <path id="needle" d="M2286 746v32" stroke="#d5302a" stroke-width="4" stroke-linecap="round"/>
      <circle cx="2272" cy="808" r="16" fill="#e9c46a" ${ink(4)}/><circle cx="2267" cy="803" r="5" fill="#fff6c2" opacity=".8"/>
      <circle cx="2320" cy="808" r="16" fill="#e9c46a" ${ink(4)}/><circle cx="2315" cy="803" r="5" fill="#fff6c2" opacity=".8"/>
      <g id="tunes"></g>
    </g>`;
  }

  /* One of the elves who live in the cottage outside the window: small and far away, drawn around its feet, looking
     to the right. room.js moves its arms and legs. */
  function tinyElf(hat) {
    const line = 'stroke="#2a1830" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"';
    const limb = (name, colour, width) => `<path class="${name}" fill="none" stroke="${colour}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round"/>`;
    return `<g class="telf" display="none"><g class="telf__turn">
      ${limb('telf__leg', '#2a1830', 3.8)}${limb('telf__leg', '#2a1830', 3.8)}
      ${limb('telf__arm', '#256b3a', 3.8)}
      <path d="M-6-21Q0-24 6-21L8.5-8Q0-5-8.5-8Z" fill="#3f9a52" ${line}/>
      <path d="M-7.5-12Q0-10 7.5-12" fill="none" stroke="#2a1830" stroke-width="2"/>
      <circle cx="0" cy="-27" r="6.5" fill="#fdbe98" ${line}/>
      <circle cx="3.2" cy="-27.5" r="1.2" fill="#2a1830"/>
      <path d="M-7-30Q0-34 7-30L-2-45Z" fill="${hat}" ${line}/>
      <path d="M-7.5-30Q0-33.5 7.5-30" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/>
      <circle cx="-2.5" cy="-46" r="2.4" fill="#fff" stroke="#2a1830" stroke-width="1.5"/>
      ${limb('telf__arm', '#3f9a52', 3.8)}
    </g></g>`;
  }

  /* An elf's head and one hand, to lean out from behind the monitor. It is drawn around the middle of its face and
     looks to the right; side -1 turns it round. What it holds is drawn first, behind the head. */
  function elf(id, x, y, side, holds = '') {
    const hat = 'M-38-12C-34-74-6-110 40-118C60-121 74-108 66-92C46-88 34-58 38-12Z';
    return `<g id="${id}" class="elf" style="transform-origin:${x}px ${y}px"><g transform="translate(${x} ${y})${side < 0 ? ' scale(-1 1)' : ''}">
      ${holds}
      <path d="M24-12C44-32 62-36 72-30C66-10 50 8 28 16Z" fill="#fdbe98" ${ink(4.5)}/>
      <path d="M36-6C46-18 54-22 62-22" fill="none" stroke="#f08a6c" stroke-width="4" stroke-linecap="round" opacity=".8"/>
      <circle r="34" fill="#fdbe98"/><circle r="34" fill="url(#g-foot)" opacity=".28"/><circle r="34" fill="none" ${ink(5)}/>
      <path d="${hat}" fill="#2f8a4a"/><path d="${hat}" fill="url(#g-foot)" opacity=".3"/><path d="${hat}" fill="none" ${ink(5)}/>
      <path d="M-22-36C-16-74 4-96 30-104" fill="none" stroke="#7fd08f" stroke-width="7" stroke-linecap="round" opacity=".65"/>
      <path d="M-42-24Q0-40 42-24L40-6Q0-22-40-6Z" fill="#d5302a" ${ink(4.5)}/>
      <path d="M-34-22Q0-34 34-22" fill="none" stroke="#f0776c" stroke-width="4" stroke-linecap="round" opacity=".8"/>
      <circle cx="68" cy="-96" r="11" fill="#ffd23e" ${ink(4)}/><path d="M61-93h14" stroke="${INK}" stroke-width="2.5" stroke-linecap="round"/><circle cx="64" cy="-100" r="3" fill="#fff6c2"/>
      <ellipse cx="-2" cy="4" rx="5.5" ry="7.5" fill="#2a1408"/><circle cx="0" cy="1" r="2.3" fill="#fff"/>
      <ellipse cx="19" cy="4" rx="5.5" ry="7.5" fill="#2a1408"/><circle cx="21" cy="1" r="2.3" fill="#fff"/>
      <ellipse cx="-13" cy="16" rx="8" ry="5" fill="#ff9d8a" opacity=".75"/><ellipse cx="29" cy="16" rx="7" ry="5" fill="#ff9d8a" opacity=".75"/>
      <ellipse cx="9" cy="12" rx="4.5" ry="3.5" fill="#f39a7c"/>
      <path d="M-1 19q9 9 19 0" fill="none" stroke="${INK}" stroke-width="4" stroke-linecap="round"/>
      ${holds ? '' : `<g class="elf__hand"><path d="M21 62V46h32v16z" fill="#d5302a" ${ink(4)}/><path d="M22 47h30" stroke="#fff8f1" stroke-width="7" stroke-linecap="round"/>
        <path d="M24 42C18 24 24 6 37 6C50 6 56 24 50 42Z" fill="#fdbe98" ${ink(4)}/>
        <path d="M27 30C16 28 12 17 18 13C25 11 29 19 30 28Z" fill="#fdbe98" ${ink(4)}/>
        <path d="M34 13v10M42 14v9" stroke="#f08a6c" stroke-width="2.5" stroke-linecap="round" opacity=".6"/></g>`}
    </g></g>`;
  }

  /* The pot of cocoa an elf brings when the mug is empty: held by its handle, the spout away from the elf. */
  function pot() {
    const handle = 'M60 26q-20 2-18 18t20 12';
    return `<g class="elf__pot">
      <path d="M20 40H44" stroke="${INK}" stroke-width="22" stroke-linecap="round"/><path d="M20 40H44" stroke="#d5302a" stroke-width="14" stroke-linecap="round"/>
      <path d="${handle}" fill="none" stroke="${INK}" stroke-width="11" stroke-linecap="round"/><path d="${handle}" fill="none" stroke="#7a3b1d" stroke-width="5.5" stroke-linecap="round"/>
      <path d="M100 20l24-9 3 9-22 13z" fill="#c9703a" ${ink(4.5)}/>
      ${form('M58 16h44l5 40q0 10-12 10H65q-12 0-12-10z', '#c9703a', { width: 5, side: 0.4, foot: 0.45 })}
      <ellipse cx="80" cy="16" rx="22" ry="6" fill="#6f3d1e" ${ink(4)}/>
      <path d="M64 28v26" stroke="#f0a36a" stroke-width="6" stroke-linecap="round" opacity=".7"/>
      <circle cx="44" cy="40" r="10" fill="#fdbe98" ${ink(4)}/>
    </g>`;
  }

  function monitor() {
    const vents = [0, 1, 2, 3, 4].map(i => `<rect x="${1660 + i * 14}" y="734" width="8" height="56" rx="4" fill="#3d2616"/><rect x="${1661 + i * 14}" y="783" width="6" height="5" rx="2" fill="#fff3df" opacity=".45"/>`).join('');
    const knob = x => `<g class="hot" data-egg="knob" style="transform-origin:${x}px 672px"><circle cx="${x}" cy="672" r="16" fill="#c79c74" ${ink(4)}/><circle cx="${x - 2}" cy="670" r="10" fill="#e0b78f"/><path d="M${x} 672v-12" stroke="${INK}" stroke-width="4" stroke-linecap="round"/></g>`;
    return `<g id="monitor">
      ${shadow(1200, 822, 720, 56)}
      <path d="M690 690h1020l26 28H664z" fill="#f6e3c6" ${ink(6)}/>
      <path d="M700 700h1000l14 16H686z" fill="#5a3418" opacity=".3"/>
      ${form(box(664, 716, 1072, 106, 12), 'url(#g-base)', { side: 0.3, foot: 0.55 })}
      <path d="M680 727h1040" stroke="#fff3df" stroke-width="5" opacity=".7" stroke-linecap="round"/>
      ${vents}
      <g id="floppy" class="hot" data-egg="floppy">
        <rect x="852" y="728" width="276" height="68" rx="9" fill="#c79c74" ${ink(5)}/>
        <rect x="859" y="735" width="262" height="54" rx="6" fill="#dbb48d"/>
        <rect x="874" y="750" width="232" height="16" rx="4" fill="#24140a"/>
        <rect id="disk" x="884" y="752" width="212" height="11" rx="2" fill="#34343e" opacity="0"/>
        <rect x="968" y="772" width="44" height="13" rx="4" fill="#b98f66" stroke="${INK}" stroke-width="3"/>
        <circle id="driveled" cx="1100" cy="779" r="6" fill="#5a1d14" stroke="${INK}" stroke-width="2.5"/>
      </g>
      <g id="turbo" class="hot" data-egg="turbo">
        <rect x="1338" y="730" width="122" height="62" rx="7" fill="#1d120b" ${ink(4)}/>
        <rect x="1344" y="736" width="110" height="50" rx="4" fill="#2b0f08"/>
        <g id="digits" fill="#ff5a36"></g>
        <text x="1472" y="757" font-size="13" font-family="monospace" font-weight="700" fill="#8f6b48" letter-spacing="1">TURBO</text>
        <text x="1472" y="775" font-size="13" font-family="monospace" font-weight="700" fill="#8f6b48" letter-spacing="1">MHz</text>
        <rect x="1548" y="746" width="46" height="30" rx="6" fill="#e0b78f" ${ink(4)}/><path d="M1555 753h32" stroke="#fff3df" stroke-width="3" opacity=".7" stroke-linecap="round"/>
      </g>
      <circle cx="1626" cy="761" r="19" fill="#b98f66" ${ink(4)}/><circle cx="1626" cy="761" r="11" fill="#8f6b48"/><path d="M1626 753v16" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>
      ${form(box(690, 14, 1020, 690, 46), 'url(#g-case)', { side: 0.42, foot: 0.3 })}
      <path d="M716 72q0-36 40-38h880" fill="none" stroke="#fffaf0" stroke-width="7" stroke-linecap="round" opacity=".8"/>
      <rect x="728" y="36" width="944" height="616" rx="60" fill="none" stroke="#c9a67c" stroke-width="3" opacity=".8"/>
      <rect x="736" y="44" width="928" height="600" rx="54" fill="url(#g-bevel)" ${ink(5)}/>
      <rect x="746" y="54" width="908" height="580" rx="48" fill="#1c1009"/>
      <rect id="glass" x="752" y="60" width="896" height="568" rx="44" fill="url(#g-glass)"/>
      ${['#e0443c', '#f0a23a', '#f2d24a', '#4aa85a', '#3f8fd8'].map((colour, i) => `<rect x="${848 + i * 9}" y="663" width="7" height="20" fill="${colour}"/>`).join('')}
      <text x="906" y="681" font-size="19" font-family="monospace" font-weight="700" fill="#9a7650" letter-spacing="3">KRINGLE 640K</text>
      <g id="knobs">${knob(1500)}${knob(1546)}</g>
      <g id="power" class="hot" data-egg="power"><rect x="1592" y="656" width="52" height="32" rx="8" fill="#e0b78f" ${ink(4)}/><path d="M1600 664h36" stroke="#fff3df" stroke-width="3" opacity=".7" stroke-linecap="round"/>
        <circle id="ledglow" cx="1664" cy="672" r="30" fill="url(#g-phosphor)"/><circle id="led" cx="1664" cy="672" r="9" fill="#5dff7a" stroke="#1d5a2b" stroke-width="3"/></g>
      <g id="note" class="hot" data-egg="note" transform="rotate(-5 760 700)">
        <path d="M704 646h118v104q-16 14-32 16h-86z" fill="#1d0b04" opacity=".25" transform="translate(6 8)"/>
        <path d="M704 646h118v104q-16 14-32 16h-86z" fill="#ffe27a" ${ink(4)}/>
        <path d="M822 750q-24-2-32 16z" fill="#f2c94c" ${ink(3)}/>
        <path d="M704 646h118v16H704z" fill="#f2c94c" opacity=".6"/>
        <path d="M736 676v70M736 680q18-12 32 0t28 0v34q-14 12-28 0t-32 0" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M776 668l5-11M789 676l10-8M792 690h13" stroke="${INK}" stroke-width="4" stroke-linecap="round"/>
      </g>
    </g>`;
  }

  function mug() {
    const body = 'M392 668V884q0 50 50 60 80 14 160 0 50-10 50-60V668z';
    const mallow = (x, y, turn) => `<g class="mallow"><g transform="rotate(${turn} ${x} ${y})"><rect x="${x - 21}" y="${y - 15}" width="42" height="30" rx="12" fill="#fff8f1" stroke="#c9aa9b" stroke-width="3"/>
      <path d="M${x - 12} ${y + 8}h24" stroke="#e3cabb" stroke-width="5" stroke-linecap="round"/><path d="M${x - 11} ${y - 7}h14" stroke="#fff" stroke-width="4" stroke-linecap="round"/></g></g>`;
    return `<g id="mug" class="hot" data-egg="mug">
      ${shadow(548, 948, 220, 34)}
      <path d="M400 734q-104-16-104 62t112 68" fill="none" stroke="${INK}" stroke-width="46" stroke-linecap="round"/>
      <path d="M400 734q-104-16-104 62t112 68" fill="none" stroke="#b9261f" stroke-width="33" stroke-linecap="round"/>
      <path d="M392 724q-88-8-90 62" fill="none" stroke="#f0776c" stroke-width="8" stroke-linecap="round" opacity=".7"/>
      ${form(body, 'url(#g-mug)', { width: 7, side: 0, foot: 0.65 })}
      <path d="M420 720v150" stroke="#ffa79c" stroke-width="13" stroke-linecap="round" opacity=".45"/>
      ${snowflake(534, 814, 62)}
      <ellipse cx="522" cy="668" rx="130" ry="34" fill="#e2463d" ${ink(7)}/>
      <ellipse cx="522" cy="671" rx="113" ry="26" fill="#6f120e"/>
      <g clip-path="url(#c-mug)">
        <g id="pouring" display="none" fill="none" stroke-linecap="round"><path d="M520 626C514 644 518 660 518 720" stroke="#4f2a15" stroke-width="13"/>
          <path class="pouring__flow" d="M520 626C514 644 518 660 518 720" stroke="#9a5a33" stroke-width="8" stroke-dasharray="16 5"/></g>
        <g id="drink"><ellipse id="cocoa" cx="522" cy="677" rx="108" ry="20" fill="#8a4f2c" stroke="#4f2a15" stroke-width="3"/>
          <path d="M440 674q40-10 84-8" fill="none" stroke="#b9794a" stroke-width="5" stroke-linecap="round" opacity=".6"/>
          <g id="mallows">${mallow(462, 668, -12)}${mallow(504, 656, 6)}${mallow(548, 660, -8)}${mallow(586, 672, 14)}${mallow(526, 680, 4)}</g></g>
      </g>
      <path d="M392 668a130 34 0 0 0 260 0" fill="none" ${ink(7)}/>
      <path d="M410 682q110 30 222 2" fill="none" stroke="#ff9d92" stroke-width="5" stroke-linecap="round" opacity=".55"/>
      <g id="steam" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round">
        <path class="steam" d="M486 634q-24-26 0-54t0-54"/>
        <path class="steam" d="M528 626q24-28 0-58t0-58" style="animation-delay:-1.4s"/>
        <path class="steam" d="M568 636q-22-24 0-50t0-48" style="animation-delay:-2.6s"/>
      </g>
    </g>`;
  }

  function cookies() {
    const icing = 'fill="none" stroke="#fffaf0" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"';
    const man = 'M0-34a28 28 0 1 1 .1 0zM-18-38q-40-6-54 8-10 14 6 22l40 4-6 34q-20 18-22 34 0 16 18 14 14-2 22-22l14-22 14 22q8 20 22 22 18 2 18-14-2-16-22-34l-6-34 40-4q16-8 6-22-14-14-54-8z';
    const star = 'M0-58l17 36 40 5-29 27 8 39-36-20-36 20 8-39-29-27 40-5z';
    return `<g id="plate">
      ${shadow(462, 1096, 290, 104)}
      <ellipse cx="452" cy="1082" rx="250" ry="94" fill="#cfc2b2" ${ink(6)}/>
      <ellipse cx="452" cy="1070" rx="250" ry="94" fill="#fbf5ea" ${ink(6)}/>
      <ellipse cx="452" cy="1068" rx="214" ry="74" fill="none" stroke="#cf3a31" stroke-width="11"/>
      <ellipse cx="452" cy="1072" rx="172" ry="54" fill="#efe5d4"/>
      <path d="M284 1060a172 54 0 0 1 336 0" fill="none" stroke="#b9a892" stroke-width="5" stroke-linecap="round" opacity=".6"/>
      <path d="M232 1030q70-44 190-50" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".9"/>
      <g id="crumbs" fill="#b9793f" stroke="#7d4a22" stroke-width="1.5"></g>
      <g id="ginger" class="cookie hot" data-egg="cookie" transform="translate(376 1056) rotate(-12) scale(1.34)">
        <ellipse cx="6" cy="34" rx="70" ry="22" fill="#1d0b04" opacity=".22"/>
        <g class="cookie__body" mask="url(#m-ginger)">
          <path d="${man}" fill="#8f5524" stroke="#5e3413" stroke-width="5" stroke-linejoin="round" transform="translate(0 7)"/>
          <path d="${man}" fill="#cd8a48" stroke="#7d4a22" stroke-width="5" stroke-linejoin="round"/>
          <path d="M-16-80q12-12 30-6M-62-24q8-8 20-6" fill="none" stroke="#e9b170" stroke-width="5" stroke-linecap="round" opacity=".8"/>
          <path d="M-14-66q5-6 10 0M4-66q5-6 10 0" ${icing} stroke-width="4"/><path d="M-10-54q10 9 20 0" ${icing} stroke-width="4"/>
          <ellipse cx="-17" cy="-56" rx="5" ry="3.5" fill="#f08a6c" opacity=".7"/><ellipse cx="17" cy="-56" rx="5" ry="3.5" fill="#f08a6c" opacity=".7"/>
          <circle cx="0" cy="-22" r="6.5" fill="#d5302a" stroke="#8f1712" stroke-width="2"/><circle cx="0" cy="0" r="6.5" fill="#d5302a" stroke="#8f1712" stroke-width="2"/>
          <circle cx="-2" cy="-24" r="2" fill="#fff" opacity=".8"/><circle cx="-2" cy="-2" r="2" fill="#fff" opacity=".8"/>
          <path d="M-62-22q6 8 12 0t12 0M40-22q6 8 12 0t12 0M-32 46q6 8 12 2t10 2M14 50q6 6 12 0t10-2" ${icing}/>
        </g>
      </g>
      <g id="starcookie" class="cookie hot" data-egg="cookie" transform="translate(566 1094) rotate(10) scale(1.3)">
        <ellipse cx="4" cy="26" rx="58" ry="18" fill="#1d0b04" opacity=".22"/>
        <g class="cookie__body" mask="url(#m-starcookie)">
          <path d="${star}" fill="#9a6428" stroke="#5e3413" stroke-width="5" stroke-linejoin="round" transform="translate(0 7)"/>
          <path d="${star}" fill="#dfa85e" stroke="#7d4a22" stroke-width="5" stroke-linejoin="round"/>
          <path d="M0-38l11 23 25 3-18 17 5 25-23-13-23 13 5-25-18-17 25-3z" ${icing}/>
          <path d="M0-16v32M-14-8l28 16M14-8l-28 16" ${icing} stroke-width="3.5"/>
        </g>
      </g>
    </g>`;
  }

  /* The penguin is drawn around its own feet (0, 0 is the desk under it), in parts that can move one by one. */
  function penguin() {
    const body = 'M0-372C94-372 150-292 152-176C154-62 98-8 0-8C-98-8-154-62-152-176C-150-292-94-372 0-372Z';
    const sole = 'M-34 12C-42-8-34-30-20-30C-14-30-10-26-8-21C-6-32 6-32 8-21C10-26 14-30 20-30C34-30 42-8 34 12C28 30-28 30-34 12Z';
    const foot = side => `<g class="pg-foot pg-foot--${side < 0 ? 'l' : 'r'}"><g transform="translate(${side * 64} -14) rotate(${side * 13}) scale(1.14)">
      <path d="${sole}" fill="#ffb02e"/><path d="${sole}" fill="url(#g-foot)" opacity=".35"/><path d="${sole}" fill="none" ${ink(5)}/>
      <path d="M-8-21q-2 9 2 15M8-21q2 9-2 15" fill="none" stroke="#c9741a" stroke-width="3.5" stroke-linecap="round"/>
      <path d="M-27-10q3-12 11-13" fill="none" stroke="#ffe1a0" stroke-width="5" stroke-linecap="round" opacity=".9"/>
      <path d="M-22 16q22 8 44 0" fill="none" stroke="#c9741a" stroke-width="4" stroke-linecap="round" opacity=".4"/></g></g>`;
    const flipper = side => `<g class="pg-flipper pg-flipper--${side < 0 ? 'l' : 'r'}"><g transform="scale(${side} 1)">
      <path d="M126-222C176-206 206-150 196-86C192-66 178-58 170-74C160-104 144-128 122-150Z" fill="#2e2329" ${ink(6)}/>
      <path d="M150-196q32 30 34 84" fill="none" stroke="#5a4a54" stroke-width="6" stroke-linecap="round" opacity=".7"/></g></g>`;
    const eye = x => `<g class="pg-eye"><ellipse cx="${x}" cy="-262" rx="11" ry="14" fill="#1c1418"/><circle cx="${x + 4}" cy="-268" r="4.5" fill="#fff"/><circle cx="${x - 4}" cy="-256" r="2" fill="#fff" opacity=".8"/></g>`;
    return `<g id="penguin" class="hot" data-egg="penguin" transform="translate(1900 884)">
      ${shadow(4, 0, 210, 34)}
      <g id="pg-all">
        <rect x="-250" y="-500" width="500" height="510" fill="none"/>
        ${flipper(-1)}${flipper(1)}
        <path d="${body}" fill="url(#g-coat)"/>
        <path d="${body}" fill="url(#g-foot)" opacity=".5"/>
        <path d="M-118-250C-128-180-126-110-96-62" fill="none" stroke="#6a5862" stroke-width="9" stroke-linecap="round" opacity=".55"/>
        <path d="${body}" fill="none" ${ink(7)}/>
        <path d="M0-52C-66-52-100-96-100-150C-100-176-92-196-78-208C-110-226-112-286-74-306C-44-322-14-312 0-292C14-312 44-322 74-306C112-286 110-226 78-208C92-196 100-176 100-150C100-96 66-52 0-52Z" fill="url(#g-belly)"/>
        <ellipse cx="-70" cy="-234" rx="17" ry="10" fill="#ffab9c" opacity=".8"/><ellipse cx="70" cy="-234" rx="17" ry="10" fill="#ffab9c" opacity=".8"/>
        <g id="pg-face">
          <g id="eyes-open">${eye(-44)}${eye(44)}</g>
          <g id="eyes-shut" fill="none" ${ink(6)} opacity="0"><path d="M-58-258q14-16 28 0M30-258q14-16 28 0"/></g>
          <g id="eyes-wide" opacity="0"><circle cx="-44" cy="-262" r="22" fill="#fff" ${ink(4)}/><circle cx="44" cy="-262" r="22" fill="#fff" ${ink(4)}/>
            <circle class="pg-pupil" cx="-44" cy="-262" r="6" fill="#1c1418"/><circle class="pg-pupil" cx="44" cy="-262" r="6" fill="#1c1418"/></g>
          <path id="pg-beak" d="M-24-246Q0-262 24-246Q12-222 0-220Q-12-222-24-246Z" fill="#ffab2e" ${ink(5)}/>
          <path d="M-18-242q18 8 36 0" fill="none" stroke="#c9741a" stroke-width="3.5" stroke-linecap="round"/>
          <path d="M-12-250q10-6 20-2" fill="none" stroke="#ffd98a" stroke-width="4" stroke-linecap="round"/>
        </g>
        <g id="pg-scarf">
          <g id="pg-tail"><path d="M-100-190l-26 104 46 6 22-98z" fill="#b9261f" ${ink(6)}/>
            <path d="M-124-98l44 6M-116-126l42 6" stroke="#8f1712" stroke-width="5" stroke-linecap="round"/>
            <path d="M-122-84v16M-108-82v16M-94-80v16" stroke="#b9261f" stroke-width="7" stroke-linecap="round"/><path d="M-122-84v16M-108-82v16M-94-80v16" stroke="${INK}" stroke-width="2" stroke-linecap="round" opacity=".5"/></g>
          <path d="M-132-218Q0-170 132-218L140-178Q0-126-140-178Z" fill="#d5302a" ${ink(6)}/>
          <path d="M-126-204Q0-158 126-204" fill="none" stroke="#f0776c" stroke-width="6" stroke-linecap="round" opacity=".7"/>
          <path d="M40-164q50-8 96-22" fill="none" stroke="#8f1712" stroke-width="7" stroke-linecap="round" opacity=".55"/>
          <rect x="-112" y="-206" width="44" height="40" rx="14" fill="#c22a22" ${ink(6)} transform="rotate(-14 -90 -186)"/>
        </g>
        <g id="pg-hat">
          <path d="M-98-340C-86-410-30-452 30-446C96-438 138-390 136-326C120-352 100-378 70-388C86-372 92-358 94-346Z" fill="#d5302a" ${ink(6)}/>
          <path d="M-74-352C-58-402-20-428 26-428" fill="none" stroke="#f0776c" stroke-width="8" stroke-linecap="round" opacity=".7"/>
          <path d="M72-386C100-378 120-352 134-328" fill="none" stroke="#8f1712" stroke-width="8" stroke-linecap="round" opacity=".5"/>
          <g id="pg-pom"><circle cx="138" cy="-316" r="26" fill="#fff8f1" ${ink(6)}/><path d="M124-304q14 14 30 2" fill="none" stroke="#d9c7b8" stroke-width="5" stroke-linecap="round"/></g>
          <rect x="-112" y="-364" width="220" height="44" rx="22" fill="#fff8f1" ${ink(6)} transform="rotate(-3 0 -342)"/>
          <path d="M-92-330q92 12 184 2" fill="none" stroke="#d9c7b8" stroke-width="6" stroke-linecap="round" transform="rotate(-3 0 -342)"/>
        </g>
        ${foot(-1)}${foot(1)}
        <g id="pg-sweat" opacity="0"><path d="M-150-330q-10 16 0 22 10-6 0-22zM166-296q-10 16 0 22 10-6 0-22z" fill="#bfe6ff" stroke="#4a8fc0" stroke-width="3"/></g>
      </g>
    </g>`;
  }

  function globe() {
    let flakes = '';
    for (let i = 0; i < 30; i++) flakes += `<circle r="${between(2, 3.8).toFixed(1)}" fill="#fff"/>`;
    return `<g id="globe" class="hot" data-egg="globe" style="transform-origin:2262px 1094px">
      ${shadow(2266, 1100, 140, 24)}
      <circle cx="2262" cy="1000" r="76" fill="#cfe6f7" opacity=".35"/>
      <g clip-path="url(#c-globe)">
        <rect x="2180" y="920" width="164" height="164" fill="#27365f" opacity=".6"/>
        <path d="M2180 1054q82-30 164 0v40h-164z" fill="#fff"/>
        <path d="M2262 984l28 56h-56zM2262 954l22 44h-44z" fill="#2f7a43" stroke="#0e2a17" stroke-width="3" stroke-linejoin="round"/>
        <rect x="2256" y="1038" width="12" height="14" fill="#5a3320"/>
        <circle cx="2314" cy="1038" r="13" fill="#fff" stroke="#9a92b8" stroke-width="2.5"/><circle cx="2314" cy="1019" r="10" fill="#fff" stroke="#9a92b8" stroke-width="2.5"/>
        <circle cx="2311" cy="1017" r="1.6" fill="${INK}"/><circle cx="2318" cy="1017" r="1.6" fill="${INK}"/><path d="M2314 1021l8 2" stroke="#ff8a2a" stroke-width="2.5" stroke-linecap="round"/>
        <g id="globesnow">${flakes}</g>
      </g>
      <circle cx="2262" cy="1000" r="76" fill="url(#g-globe)" ${ink(5.5)}/>
      <path d="M2212 962q12-28 42-36" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".85"/>
      <path d="M2188 1062h148l16 14h-180z" fill="#e6433c" ${ink(5)}/>
      ${form(box(2172, 1074, 180, 30, 6), '#b9261f', { width: 5, side: 0.35, foot: 0.5 })}
      <path d="M2184 1089h156" stroke="#f3cf6c" stroke-width="5" stroke-linecap="round"/>
    </g>`;
  }

  /* Small things left on the desk: a letter that never got mailed, a candy cane. */
  function clutter() {
    return `<g id="envelope" class="hot" data-egg="envelope"><g transform="rotate(9 1834 1010)">
        <path d="M1764 966h140v92h-140z" fill="#1d0b04" opacity=".28" transform="translate(7 9)"/>
        <path d="M1764 966h140v92h-140z" fill="#fbf3e2" ${ink(5)}/>
        <path d="M1764 966l70 52 70-52" fill="none" ${ink(4)}/>
        <path d="M1764 1058l52-46M1904 1058l-52-46" fill="none" stroke="${INK}" stroke-width="3" opacity=".45"/>
        <rect x="1872" y="974" width="24" height="28" rx="2" fill="#d5302a" stroke="${INK}" stroke-width="3"/>
        <circle cx="1834" cy="1020" r="13" fill="#b9261f" ${ink(3.5)}/><path d="M1829 1020l4 5 7-10" fill="none" stroke="#ffb3a6" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      </g></g>
      <g id="cane" class="hot" data-egg="cane"><g transform="rotate(-24 150 1080)">
        <path d="M150 1164V1040q0-46 40-46t40 46v10" fill="none" stroke="#1d0b04" stroke-width="30" stroke-linecap="round" opacity=".25" transform="translate(8 10)"/>
        <path d="M150 1164V1040q0-46 40-46t40 46v10" fill="none" stroke="${INK}" stroke-width="32" stroke-linecap="round"/>
        <path d="M150 1164V1040q0-46 40-46t40 46v10" fill="none" stroke="#fffaf0" stroke-width="21" stroke-linecap="round"/>
        <path d="M150 1164V1040q0-46 40-46t40 46v10" fill="none" stroke="#d5302a" stroke-width="21" stroke-dasharray="16 20"/>
        <path d="M144 1150V1040q0-40 34-44" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".6"/>
      </g></g>`;
  }

  /* ---------- light and dark over the whole room ---------- */

  function overlays() {
    return `<g id="lighting" pointer-events="none">
      <rect id="dark" x="${-BLEED}" y="-900" width="${W + 2 * BLEED}" height="${H + 1800}" fill="url(#g-night-room)"/>
    </g>
    <g id="glow" pointer-events="none">
      <g id="embers"><ellipse cx="152" cy="740" rx="74" ry="22" fill="#ff7a2a" opacity=".55"/><ellipse cx="152" cy="742" rx="40" ry="10" fill="#ffd98a" opacity=".7"/></g>
      <g clip-path="url(#c-beside)"><g id="grinch-eyes" display="none"></g></g>
      <g id="penguin-eyes" transform="translate(1900 884)"><g class="pg-shiver">
        <circle cx="-44" cy="-262" r="22" fill="#fff"/><circle cx="44" cy="-262" r="22" fill="#fff"/>
        <circle class="pg-pupil" cx="-44" cy="-262" r="6" fill="#0a0d1e"/><circle class="pg-pupil" cx="44" cy="-262" r="6" fill="#0a0d1e"/></g></g>
    </g>`;
  }

  /* The thief of Christmas, as the dark room shows it: a black shape with a stolen hat on its head and a sack on its
     back. Only its eyes shine (thiefEyes) and its teeth can just be made out. It walks to the left and has two faces to
     show: one looking where it goes, one looking at you. It is drawn around the spot where its body meets the edge of
     the desk. */
  function thief() {
    const body = 'M-78 70C-118-36-126-150-74-232C-44-272 30-272 60-232C110-150 102-36 72 70Z';
    const sack = 'M96-262C140-300 232-282 256-204C276-132 244-58 170-48C106-40 62-92 66-154C68-204 78-242 96-262Z';
    const hat = 'M-126-352C-108-424-34-458 18-428C52-408 74-366 98-334C66-356 36-366 10-350Z';
    const shade = '#07080d';
    const flat = d => `<path d="${d}" fill="${shade}" stroke="${shade}" stroke-width="6" stroke-linejoin="round"/>`;
    const line = (d, width) => `<path d="${d}" fill="none" stroke="${shade}" stroke-width="${width}" stroke-linecap="round"/>`;
    const teeth = d => `<path d="${d}" fill="none" stroke="#7fae86" stroke-width="4" stroke-linejoin="round" stroke-linecap="round" opacity=".85"/>`;
    return `<g id="grinch" display="none">
      ${flat(sack)}${line('M84-250q22 8 36-12', 11)}${flat(body)}
      <g id="thief-side">
        ${flat('M-6-330l48-32-10 56z')}
        ${flat('M-52-388C-10-390 16-354 10-310C6-272-22-246-66-246C-104-246-134-262-146-286C-162-290-170-300-164-310C-160-318-150-322-142-328C-130-366-96-386-52-388Z')}
        ${teeth('M-130-275l8 8 8-7 8 9 8-8 8 8 8-9')}
      </g>
      <g id="thief-front" display="none">
        ${flat('M-136-328l-44-30 12 52zM16-328l44-30-12 52z')}
        ${flat('M-60-392C-8-392 22-358 20-314C18-270-12-244-60-244C-108-244-138-270-140-314C-142-358-112-392-60-392Z')}
        ${teeth('M-98-277l9 7 9-6 10 7 10-7 10 7 10-7 9 6 9-7')}
      </g>
      ${flat(hat)}${line('M-128-350L10-346', 37)}<circle cx="100" cy="-328" r="24" fill="${shade}"/>
      ${line('M-46-204Q-112-152-176-200', 42)}
      ${flat('M-170-224L-238-240L-208-213L-256-204L-208-195L-240-166L-170-178Z')}
    </g>`;
  }

  /* The thief's eyes shine in the dark: a pair for each of its two faces. */
  function thiefEyes() {
    return `<g id="eyes-side"><path d="M-128-312q14-14 28 0q-14 8-28 0zM-96-316q16-16 34 0q-16 10-34 0z" fill="#ffe94a"/>
        <path d="M-116-318v10M-80-323v12" stroke="#0a160e" stroke-width="4" stroke-linecap="round"/></g>
      <g id="eyes-front" display="none"><g id="eyes-lids"><path d="M-112-316q20-20 40 0q-20 12-40 0zM-48-316q20-20 40 0q-20 12-40 0z" fill="#ffe94a"/>
        <path d="M-92-325v15M-28-325v15" stroke="#0a160e" stroke-width="5" stroke-linecap="round"/></g></g>`;
  }

  /* The gift: a box seen a little from above and from the left, so it has a front, a side and a top. */
  function present() {
    const flake = (x, y, r) => snowflake(x, y, r, '#eafff0', 4.5);
    return `<g id="gift" class="gift">
      <ellipse class="gift__shadow" cx="14" cy="124" rx="190" ry="30" fill="url(#g-shadow)" opacity="0"/>
      <g class="gift__rays" opacity="0">${[...Array(12)].map((_, i) => `<path d="M0 0L-24-380L24-380z" transform="rotate(${i * 30})" fill="#fff3b0" opacity=".5"/>`).join('')}</g>
      <g class="gift__parcel"><g class="gift__box">
        <path d="M90-40L134-70V90L90 120Z" fill="#1f5a31" ${ink(6)}/>
        <path d="M-110-40H90V120H-110Z" fill="#2f8a4a" ${ink(6)}/>
        <path d="M-110-40H90V120H-110Z" fill="url(#g-foot)" opacity=".45"/>
        <path d="M-110-40L-66-70H134L90-40Z" fill="#12331d" ${ink(6)}/>
        <ellipse class="gift__glow" cx="12" cy="-55" rx="92" ry="13" fill="#fff3b0" opacity="0"/>
        ${flake(-66, 2, 20)}${flake(46, -6, 16)}${flake(-58, 88, 16)}${flake(52, 86, 20)}
        <path d="M-28-40H8V120H-28Z" fill="#d5302a" ${ink(5)}/><path d="M-20-40V120" stroke="#f0776c" stroke-width="5" opacity=".7"/>
        <path d="M-110 22H90V56H-110Z" fill="#d5302a" ${ink(5)}/><path d="M-106 30H86" stroke="#f0776c" stroke-width="5" opacity=".7"/>
        <path d="M90 22L134-8V26L90 56Z" fill="#a31f19" ${ink(5)}/>
        <path d="M-110-40H90V120H-110ZM90-40L134-70V90L90 120" fill="none" ${ink(6)}/>
      </g>
      <g class="gift__lid">
        <path d="M98-78L146-111V-73L98-40Z" fill="#256b3a" ${ink(6)}/>
        <path d="M-118-78H98V-40H-118Z" fill="#3a9a56" ${ink(6)}/>
        <path d="M-118-78L-70-111H146L98-78Z" fill="#4db36a" ${ink(6)}/>
        <path d="M-30-78H10V-40H-30Z" fill="#d5302a" ${ink(5)}/>
        <path d="M-30-78L18-111H58L10-78Z" fill="#e6433c" ${ink(5)}/>
        <path d="M-94-94L122-94L146-111" fill="none" stroke="#d5302a" stroke-width="16" stroke-linejoin="round" opacity="0"/>
        <path d="M14-98C-40-150-104-150-112-112C-116-86-60-84 14-98Z" fill="#e6433c" ${ink(5.5)}/>
        <path d="M14-98C68-158 140-150 144-112C146-88 86-84 14-98Z" fill="#e6433c" ${ink(5.5)}/>
        <path d="M-84-120q30-14 62 4M52-124q36-12 66 6" fill="none" stroke="#ff9d92" stroke-width="6" stroke-linecap="round" opacity=".8"/>
        <path d="M10-96l-34 48 22-6 6 20 20-58zM18-96l40 44-22-2-2 20-24-58z" fill="#c22a22" ${ink(5)}/>
        <ellipse cx="14" cy="-100" rx="19" ry="16" fill="#d5302a" ${ink(5.5)}/>
      </g></g>
      <g class="gift__tag"><path d="M112-70l58-22 14 36-58 22z" fill="#fff6dc" ${ink(4)}/><path d="M112-70l-24 14" stroke="${INK}" stroke-width="3"/><path d="M134-62l28-10M138-50l22-8" stroke="#8f6b48" stroke-width="3" stroke-linecap="round"/></g>
      <rect class="gift__hit" x="-140" y="-180" width="330" height="320" fill="#000" opacity="0"/>
    </g>`;
  }

  const picture = () => defs() +
    `<g id="back">${wall()}${fireplace()}${windowFrame()}${shelf()}${tree()}${lights()}${cast()}</g>
    <g id="mid">${thief()}</g>
    <g id="deskgroup">${desk()}${modem()}${radio()}${elf('elf1', 1626, 330, 1)}${elf('elf2', 774, 250, -1)}${elf('elf3', 824, 561, -1, pot())}${monitor()}${mug()}${cookies()}${penguin()}${globe()}${clutter()}</g>
    <g id="keyboard"></g><ellipse id="phosphor" cx="1200" cy="800" rx="860" ry="430" fill="url(#g-phosphor)" pointer-events="none"/>
    <g id="hands"></g>${overlays()}`;

  window.Art = { W, H, BLEED, INK, BULBS, GLASS, picture, present, thiefEyes, tinyElf, snowflake };
})();
