(() => {
  'use strict';

  const button = document.getElementById('sound');
  const AudioCtx = window.AudioContext || window.webkitAudioContext;
  const quiet = () => {};
  if (!AudioCtx) {
    button.hidden = true;
    window.Sound = { start: quiet, play: quiet, crackle: quiet, key: quiet, tick: quiet, next: quiet, hush: quiet, dial: () => 0, playing: () => false };
    return;
  }

  const KEY = 'north-pole-sound';
  const remember = value => { try { localStorage.setItem(KEY, value); } catch (_) {} };
  const recalled = () => { try { return localStorage.getItem(KEY); } catch (_) { return null; } };

  /* Four carols, all in the public domain, written out as note:beats and played on a music box. */
  const TUNES = [
    {
      bpm: 168, meter: 4, bells: true,
      melody: `G4:1 E5:1 D5:1 C5:1 | G4:3 G4:.5 G4:.5 | G4:1 E5:1 D5:1 C5:1 | A4:4 |
               A4:1 F5:1 E5:1 D5:1 | B4:4 | G5:1 G5:1 F5:1 D5:1 | E5:4 |
               G4:1 E5:1 D5:1 C5:1 | G4:4 | G4:1 E5:1 D5:1 C5:1 | A4:3 A4:1 |
               A4:1 F5:1 E5:1 D5:1 | G5:1 G5:1 G5:1 G5:1 | A5:1 G5:1 F5:1 D5:1 | C5:2 G5:2 |
               E5:1 E5:1 E5:2 | E5:1 E5:1 E5:2 | E5:1 G5:1 C5:1.5 D5:.5 | E5:4 |
               F5:1 F5:1 F5:1.5 F5:.5 | F5:1 E5:1 E5:1 E5:.5 E5:.5 | E5:1 D5:1 D5:1 E5:1 | D5:2 G5:2 |
               E5:1 E5:1 E5:2 | E5:1 E5:1 E5:2 | E5:1 G5:1 C5:1.5 D5:.5 | E5:4 |
               F5:1 F5:1 F5:1.5 F5:.5 | F5:1 E5:1 E5:1 E5:.5 E5:.5 | G5:1 G5:1 F5:1 D5:1 | C5:4`,
      chords: `C:12 F:4 Dm:4 G7:8 C:4  C:12 F:4 Dm:4 C:4 G7:4 C:4
               C:16 F:5 C:3 D7:4 G7:4  C:16 F:5 C:3 G7:4 C:4`,
    },
    {
      bpm: 96, meter: 3, transpose: 12,
      melody: `G4:1.5 A4:.5 G4:1 | E4:3 | G4:1.5 A4:.5 G4:1 | E4:3 | D5:2 D5:1 | B4:3 | C5:2 C5:1 | G4:3 |
               A4:2 A4:1 | C5:1.5 B4:.5 A4:1 | G4:1.5 A4:.5 G4:1 | E4:3 |
               A4:2 A4:1 | C5:1.5 B4:.5 A4:1 | G4:1.5 A4:.5 G4:1 | E4:3 |
               D5:2 D5:1 | F5:1.5 D5:.5 B4:1 | C5:3 | E5:3 |
               C5:1 G4:1 E4:1 | G4:1.5 F4:.5 D4:1 | C4:3 | R:3`,
      chords: 'C:12 G:6 C:6 F:6 C:6 F:6 C:6 G:3 G7:3 C:6 C:3 G7:3 C:6',
    },
    {
      bpm: 150, meter: 3, pickup: 1, repeat: 2,
      melody: `D5:1 | G5:1 G5:.5 A5:.5 G5:.5 F#5:.5 | E5:1 E5:1 E5:1 | A5:1 A5:.5 B5:.5 A5:.5 G5:.5 | F#5:1 D5:1 D5:1 |
               B5:1 B5:.5 C6:.5 B5:.5 A5:.5 | G5:1 E5:1 D5:.5 D5:.5 | E5:1 A5:1 F#5:1 | G5:2 D5:1 |
               G5:1 G5:1 G5:1 | F#5:2 F#5:1 | G5:1 F#5:1 E5:1 | D5:2 A5:1 |
               B5:1 A5:1 G5:1 | D6:1 D5:1 D5:.5 D5:.5 | E5:1 A5:1 F#5:1 | G5:2 R:1`,
      chords: 'N:1 G:3 C:3 A7:3 D:3 B7:3 Em:3 C:1 D7:2 G:3  G:3 D:3 Em:3 D:3 G:3 D:3 C:1 D7:2 G:3',
    },
    {
      bpm: 152, meter: 4, bells: true,
      melody: `G5:1.5 F5:.5 E5:1 D5:1 | C5:1 D5:1 E5:1 C5:1 | D5:.5 E5:.5 F5:.5 D5:.5 E5:1.5 D5:.5 | C5:1 B4:1 C5:2 |
               G5:1.5 F5:.5 E5:1 D5:1 | C5:1 D5:1 E5:1 C5:1 | D5:.5 E5:.5 F5:.5 D5:.5 E5:1.5 D5:.5 | C5:1 B4:1 C5:2 |
               D5:1.5 E5:.5 F5:1 D5:1 | E5:1.5 F5:.5 G5:1 D5:1 | E5:.5 F#5:.5 G5:1 A5:.5 B5:.5 C6:1 | B5:1 A5:1 G5:2 |
               G5:1.5 F5:.5 E5:1 D5:1 | C5:1 D5:1 E5:1 C5:1 | A5:.5 A5:.5 A5:.5 A5:.5 G5:1.5 F5:.5 | E5:1 D5:1 C5:2`,
      chords: `C:8 G7:2 C:1 G7:1 C:1 G7:1 C:2  C:8 G7:2 C:1 G7:1 C:1 G7:1 C:2
               G7:4 C:3 G:1 Em:2 D7:2 G:1 D7:1 G:2  C:8 F:2 C:2 C:1 G7:1 C:2`,
    },
  ];

  const STEP = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
  const pitch = name => {
    const m = /^([A-G])(#?)(\d)$/.exec(name);
    return 12 * (Number(m[3]) + 1) + STEP[m[1]] + (m[2] ? 1 : 0);
  };
  const hz = midi => 440 * 2 ** ((midi - 69) / 12);
  const tokens = text => text.split(/[\s|]+/).filter(Boolean).map(token => token.split(':'));

  function chord(symbol) {
    const m = /^([A-G]#?)(m|7)?$/.exec(symbol);
    const root = STEP[m[1][0]] + (m[1].length > 1 ? 1 : 0);
    const third = m[2] === 'm' ? 3 : 4;
    return {
      bass: (root <= 7 ? 48 : 36) + root,
      fifth: (root <= 7 ? 48 : 36) + root + 7,
      tones: [60 + (root + third) % 12, 60 + (root + (m[2] === '7' ? 10 : 7)) % 12],
    };
  }

  function arrange(tune) {
    const events = [];
    let beat = 0;
    for (const [note, length] of tokens(tune.melody)) {
      if (note !== 'R') events.push({ at: beat, kind: 'lead', midi: pitch(note) + (tune.transpose || 0), len: Number(length) });
      beat += Number(length);
    }
    const total = beat;
    beat = 0;
    for (const [symbol, length] of tokens(tune.chords)) {
      for (let i = 0; i < Number(length); i++, beat++) {
        if (symbol === 'N') continue;
        const c = chord(symbol);
        const place = (((beat - (tune.pickup || 0)) % tune.meter) + tune.meter) % tune.meter;
        if (place === 0) events.push({ at: beat, kind: 'bass', midi: c.bass, len: tune.meter === 3 ? 2.6 : 1.8 });
        else if (tune.meter === 4 && place === 2) events.push({ at: beat, kind: 'bass', midi: c.fifth, len: 1.6 });
        else c.tones.forEach(midi => events.push({ at: beat, kind: 'pad', midi, len: 0.9 }));
        if (tune.bells) events.push({ at: beat, kind: 'jingle', accent: place % 2 === 0 });
      }
    }
    events.sort((a, b) => a.at - b.at);
    return { events, total, spb: 60 / tune.bpm };
  }

  const PLAYLIST = TUNES.flatMap(tune => Array(tune.repeat || 1).fill(arrange(tune)));
  const DTMF = { 1: [697, 1209], 2: [697, 1336], 3: [697, 1477], 4: [770, 1209], 5: [770, 1336], 6: [770, 1477],
    7: [852, 1209], 8: [852, 1336], 9: [852, 1477], 0: [941, 1336] };

  const MUSIC = 0.42, HEARTH = 0.9;
  let ctx = null, master = null, music = null, hearth = null, fx = null, noise = null;
  let enabled = false, timer = 0, track = -1, playing = null, lastKey = 0;

  function build() {
    ctx = new AudioCtx();
    master = ctx.createGain();
    master.gain.value = 0;
    master.connect(ctx.destination);

    music = ctx.createGain();
    music.gain.value = MUSIC;
    music.connect(master);
    const echo = ctx.createDelay(1);
    echo.delayTime.value = 0.27;
    const feedback = ctx.createGain();
    feedback.gain.value = 0.26;
    const wet = ctx.createGain();
    wet.gain.value = 0.2;
    music.connect(echo);
    echo.connect(feedback);
    feedback.connect(echo);
    echo.connect(wet);
    wet.connect(master);

    hearth = ctx.createGain();
    hearth.gain.value = HEARTH;
    hearth.connect(master);
    fx = ctx.createGain();
    fx.gain.value = 0.8;
    fx.connect(master);

    noise = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
    const white = noise.getChannelData(0);
    for (let i = 0; i < white.length; i++) white[i] = Math.random() * 2 - 1;

    const length = ctx.sampleRate * 3;
    const bed = ctx.createBuffer(1, length, ctx.sampleRate);
    const brown = bed.getChannelData(0);
    let level = 0;
    for (let i = 0; i < length; i++) {
      level = (level + 0.02 * (Math.random() * 2 - 1)) / 1.02;
      brown[i] = level * 3.5;
    }
    const drift = brown[length - 1] - brown[0];
    for (let i = 0; i < length; i++) brown[i] -= (drift * i) / length;
    const roar = ctx.createBufferSource();
    roar.buffer = bed;
    roar.loop = true;
    const lowpass = ctx.createBiquadFilter();
    lowpass.type = 'lowpass';
    lowpass.frequency.value = 460;
    const breath = ctx.createGain();
    breath.gain.value = 0.34;
    const lfo = ctx.createOscillator();
    lfo.frequency.value = 0.13;
    const depth = ctx.createGain();
    depth.gain.value = 0.1;
    lfo.connect(depth);
    depth.connect(breath.gain);
    roar.connect(lowpass);
    lowpass.connect(breath);
    breath.connect(hearth);
    roar.start();
    lfo.start();
  }

  function tone(at, frequency, peak, decay, type = 'sine', out = fx, glide = 0) {
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(frequency, at);
    if (glide) osc.frequency.exponentialRampToValueAtTime(glide, at + decay);
    gain.gain.setValueAtTime(0.0001, at);
    gain.gain.exponentialRampToValueAtTime(peak, at + 0.006);
    gain.gain.exponentialRampToValueAtTime(0.0001, at + decay);
    osc.connect(gain);
    gain.connect(out);
    osc.start(at);
    osc.stop(at + decay + 0.05);
  }

  function hold(at, frequency, level, length, type = 'sine', out = fx) {
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = type;
    osc.frequency.value = frequency;
    gain.gain.setValueAtTime(0.0001, at);
    gain.gain.linearRampToValueAtTime(level, at + 0.008);
    gain.gain.setValueAtTime(level, at + length - 0.012);
    gain.gain.linearRampToValueAtTime(0.0001, at + length);
    osc.connect(gain);
    gain.connect(out);
    osc.start(at);
    osc.stop(at + length + 0.02);
    return osc;
  }

  function burst(at, peak, decay, frequency, q, out = fx, rate = 1, glide = 0) {
    const source = ctx.createBufferSource();
    source.buffer = noise;
    source.playbackRate.value = rate;
    const filter = ctx.createBiquadFilter();
    filter.type = 'bandpass';
    filter.frequency.setValueAtTime(frequency, at);
    if (glide) filter.frequency.exponentialRampToValueAtTime(glide, at + decay);
    filter.Q.value = q;
    const gain = ctx.createGain();
    gain.gain.setValueAtTime(peak, at);
    gain.gain.exponentialRampToValueAtTime(0.0001, at + decay);
    source.connect(filter);
    filter.connect(gain);
    gain.connect(out);
    source.start(at, Math.random() * 0.5, decay + 0.03);
  }

  function pluck(at, event, spb) {
    const f = hz(event.midi);
    if (event.kind === 'lead') {
      const ring = Math.max(1.1, event.len * spb * 1.5);
      tone(at, f, 0.2, ring, 'sine', music);
      tone(at, f * 2, 0.07, ring * 0.7, 'sine', music);
      tone(at, f * 5.4, 0.022, 0.09, 'sine', music);
    } else if (event.kind === 'bass') {
      tone(at, f, 0.1, Math.max(0.9, event.len * spb), 'triangle', music);
    } else {
      tone(at, f, 0.035, 0.7, 'triangle', music);
    }
  }

  function schedule() {
    if (!enabled || ctx.state !== 'running') return;
    const now = ctx.currentTime;
    if (!playing) {
      track = (track + 1) % PLAYLIST.length;
      playing = { score: PLAYLIST[track], start: now + 0.15, index: 0 };
    }
    const { score } = playing;
    while (playing.index < score.events.length) {
      const event = score.events[playing.index];
      const at = playing.start + event.at * score.spb;
      if (at > now + 0.4) break;
      playing.index++;
      if (at < now - 0.05) continue;
      if (event.kind === 'jingle') burst(at, event.accent ? 0.05 : 0.028, 0.08, 7600, 5, music);
      else pluck(at, event, score.spb);
    }
    const end = playing.start + score.total * score.spb;
    if (playing.index >= score.events.length && now > end - 0.3) {
      const same = PLAYLIST[(track + 1) % PLAYLIST.length] === score;
      track = (track + 1) % PLAYLIST.length;
      playing = { score: PLAYLIST[track], start: end + (same ? 0 : 1.8), index: 0 };
    }
  }

  function reflect() {
    button.setAttribute('aria-pressed', String(enabled));
    button.setAttribute('aria-label', enabled ? 'Turn off music and fireplace' : 'Turn on music and fireplace');
  }

  async function enable() {
    if (enabled) return;
    if (!ctx) build();
    enabled = true;
    reflect();
    remember('1');
    try { await ctx.resume(); } catch (_) {}
    master.gain.cancelScheduledValues(ctx.currentTime);
    master.gain.setTargetAtTime(0.85, ctx.currentTime, 0.5);
    playing = null;
    clearInterval(timer);
    timer = setInterval(schedule, 80);
    schedule();
  }

  function disable() {
    if (!enabled) return;
    enabled = false;
    reflect();
    remember('0');
    clearInterval(timer);
    master.gain.cancelScheduledValues(ctx.currentTime);
    master.gain.setTargetAtTime(0, ctx.currentTime, 0.12);
    setTimeout(() => { if (!enabled) ctx.suspend(); }, 700);
  }

  const live = () => enabled && ctx && ctx.state === 'running';
  const bells = (at, count, gap = 0.09) => { for (let i = 0; i < count; i++) burst(at + i * gap, i % 2 ? 0.07 : 0.12, 0.09, 7600, 5); };
  const notes = (at, list, gap, peak, decay, type) => list.forEach((midi, i) => tone(at + i * gap, hz(midi), peak, decay, type));

  const EFFECTS = {
    click: at => burst(at, 0.2, 0.025, 3200, 2),
    tink: at => { tone(at, 2350, 0.12, 0.35); tone(at, 3520, 0.05, 0.22); },
    bells: at => bells(at, 8),
    chime: at => notes(at, [84, 88, 91, 96], 0.07, 0.11, 0.9),
    poke: at => { burst(at, 0.5, 0.5, 500, 0.6, hearth, 0.7, 1800); for (let i = 0; i < 7; i++) burst(at + 0.05 + Math.random() * 0.5, 0.3, 0.04, 900 + Math.random() * 3000, 1.5, hearth); },
    match: at => { burst(at, 0.25, 0.18, 4200, 1.2); burst(at + 0.16, 0.12, 0.3, 900, 0.7); },
    puff: at => burst(at, 0.3, 0.16, 420, 0.8),
    book: at => { tone(at, 130, 0.25, 0.14, 'triangle'); burst(at, 0.14, 0.09, 700, 0.9); },
    paper: at => { burst(at, 0.12, 0.1, 5200, 0.8); burst(at + 0.09, 0.09, 0.14, 4300, 0.8); },
    floppy: at => { hold(at, 58, 0.08, 1.5, 'sawtooth'); for (let i = 0; i < 9; i++) burst(at + 0.12 + i * 0.14 + Math.random() * 0.03, 0.2, 0.035, 380 + (i % 3) * 140, 3); },
    eject: at => { burst(at, 0.3, 0.03, 1500, 2); tone(at + 0.03, 320, 0.12, 0.12, 'triangle', fx, 720); },
    degauss: at => { tone(at, 58, 0.45, 1.1, 'sawtooth'); tone(at, 116, 0.2, 0.8, 'triangle'); burst(at, 0.12, 0.5, 2400, 0.6); tone(at + 0.3, 15600, 0.012, 0.6); },
    off: at => { tone(at, 900, 0.14, 0.32, 'triangle', fx, 55); burst(at, 0.1, 0.05, 2600, 1); },
    dial: at => [6, 6, 7].forEach((digit, i) => DTMF[digit].forEach(f => hold(at + i * 0.11, f, 0.06, 0.08))),
    sip: at => { burst(at, 0.2, 0.34, 520, 4, fx, 1, 1500); burst(at + 0.4, 0.1, 0.12, 300, 1); },
    crunch: at => { for (let i = 0; i < 4; i++) burst(at + i * 0.045, 0.3 - i * 0.05, 0.05, 1500 + Math.random() * 1400, 1.2); },
    squeak: at => { tone(at, 950, 0.16, 0.1, 'sine', fx, 1650); tone(at + 0.1, 1650, 0.14, 0.14, 'sine', fx, 1050); },
    thud: at => { tone(at, 92, 0.6, 0.3, 'sine', fx, 44); burst(at, 0.3, 0.12, 260, 0.8); },
    gift: at => { notes(at, [76, 79, 83, 88, 91, 95, 100], 0.085, 0.1, 1.1); bells(at + 0.1, 10, 0.08); },
    unwrap: at => { burst(at, 0.3, 0.38, 2600, 0.7, fx, 1, 6200); notes(at + 0.42, [72, 76, 79, 84], 0, 0.11, 1.6, 'triangle'); notes(at + 0.42, [84, 88, 91, 96], 0.06, 0.08, 1.4); bells(at + 0.4, 12, 0.07); },
    beep: at => hold(at, 880, 0.06, 0.09, 'square'),
    error: at => { hold(at, 196, 0.07, 0.12, 'square'); hold(at + 0.14, 147, 0.07, 0.18, 'square'); },
    send: at => { burst(at, 0.16, 0.3, 900, 1.2, fx, 1, 5200); tone(at + 0.26, 1760, 0.08, 0.5); },
    letter: at => notes(at, [79, 84], 0.12, 0.09, 0.7),
    static: at => burst(at, 0.14, 0.3, 2000, 0.4),
    wind: at => { burst(at, 0.22, 1.6, 420, 0.9, fx, 0.7, 900); burst(at + 0.5, 0.14, 1.4, 700, 1.4, fx, 0.8, 380); },
    blackout: at => { tone(at, 240, 0.3, 0.9, 'sawtooth', fx, 38); burst(at, 0.2, 0.08, 2400, 1); burst(at + 0.12, 0.14, 0.06, 1800, 1); burst(at + 0.3, 0.3, 1.5, 300, 0.8, fx, 0.7, 700); },
    eep: at => { tone(at, 1500, 0.14, 0.09, 'sine', fx, 2300); tone(at + 0.08, 2300, 0.1, 0.16, 'sine', fx, 1900); },
    sneak: at => [55, 58, 55, 58, 54, 57, 54, 57].forEach((midi, i) => tone(at + i * 0.44, hz(midi), 0.24, 0.22, 'triangle')),
    scurry: at => [53, 56, 53, 56, 52, 55, 52].forEach((midi, i) => tone(at + i * 0.27, hz(midi), 0.22, 0.18, 'triangle')),
    pour: at => { burst(at, 0.16, 0.95, 620, 1.6, fx, 0.9, 1500); tone(at, 260, 0.05, 0.95, 'sine', fx, 640); },
    dance: at => { notes(at, [79, 84, 88, 84, 88, 91, 88, 91, 96], 0.2, 0.1, 0.5); bells(at, 16, 0.2); },
    hohoho: at => [0, 0.26, 0.52].forEach((gap, i) => { tone(at + gap, 150 - i * 14, 0.3, 0.2, 'sawtooth', fx, 105 - i * 10); burst(at + gap, 0.05, 0.12, 700, 1); }),
    carrier: at => {
      hold(at, 2100, 0.05, 0.5);
      for (let i = 0; i < 9; i++) hold(at + 0.55 + i * 0.07, i % 2 ? 1070 : 1270, 0.045, 0.07);
      hold(at + 1.2, 1650, 0.035, 0.5); hold(at + 1.2, 980, 0.035, 0.5);
      burst(at + 1.5, 0.11, 0.9, 1800, 0.5); burst(at + 1.6, 0.07, 0.8, 3200, 0.9);
    },
  };

  window.Sound = {
    start() { if (recalled() !== '0') enable(); else reflect(); },
    play(name) { if (live() && EFFECTS[name]) EFFECTS[name](ctx.currentTime + 0.01); },
    playing: live,
    /* The lights went out: the music box falls silent and the fire dies down for a while, then both come back. */
    hush(seconds) {
      if (!live()) return;
      for (const [channel, low, usual] of [[music, 0.0001, MUSIC], [hearth, 0.2, HEARTH]]) {
        channel.gain.cancelScheduledValues(ctx.currentTime);
        channel.gain.setTargetAtTime(low, ctx.currentTime, 0.15);
        channel.gain.setTargetAtTime(usual, ctx.currentTime + seconds, 0.6);
      }
    },
    next() {
      if (!live()) return;
      playing = null;
      EFFECTS.static(ctx.currentTime + 0.01);
    },
    key(code) {
      if (!live()) return;
      const now = ctx.currentTime;
      if (now - lastKey < 0.018) return;
      lastKey = now;
      const big = code === 'Space' || code === 'Enter' || code === 'Backspace';
      burst(now, big ? 0.16 : 0.11, big ? 0.045 : 0.028, (big ? 1500 : 2300) + Math.random() * 500, 1.6);
      tone(now, big ? 105 : 150 + Math.random() * 30, big ? 0.1 : 0.06, 0.05, 'triangle');
    },
    tick() { if (live()) burst(ctx.currentTime, 0.035, 0.012, 4200, 3); },
    dial(digits) {
      if (!live()) return 0;
      const at = ctx.currentTime + 0.05, list = [...digits].filter(digit => DTMF[digit]);
      hold(at - 0.04, 350, 0.03, 0.3); hold(at - 0.04, 440, 0.03, 0.3);
      list.forEach((digit, i) => DTMF[digit].forEach(f => hold(at + 0.34 + i * 0.1, f, 0.055, 0.07)));
      const ring = at + 0.5 + list.length * 0.1;
      hold(ring, 440, 0.04, 0.7); hold(ring, 480, 0.04, 0.7);
      return ring + 0.9 - ctx.currentTime;
    },
    crackle(strength) {
      if (!live()) return;
      const at = ctx.currentTime + 0.01, pop = () => 700 + Math.random() * 4200;
      burst(at, 0.05 + strength * 0.45, 0.014 + Math.random() * 0.06 + strength * 0.05, pop(), 0.7 + Math.random() * 2, hearth, 0.6 + Math.random() * 1.2);
      if (strength > 0.45) burst(at + 0.03 + Math.random() * 0.06, 0.1 + strength * 0.2, 0.03, pop(), 1.2, hearth);
    },
  };

  button.addEventListener('click', () => (enabled ? disable() : enable()));
  document.addEventListener('visibilitychange', () => {
    if (!ctx || !enabled) return;
    if (document.hidden) ctx.suspend();
    else ctx.resume();
  });
  if (recalled() === '0') button.setAttribute('aria-pressed', 'false');
})();
