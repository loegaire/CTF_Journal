(() => {
  'use strict';

  const { Room, Hands, Sound, Scene } = window;
  const $ = id => document.getElementById(id);
  const view = $('view'), stage = $('stage'), crt = $('crt'), menu = $('menu'), main = $('main'), bar = $('status'), card = $('card');
  const sleep = ms => new Promise(done => setTimeout(done, ms));
  const pick = list => list[Math.floor(Math.random() * list.length)];
  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  };

  const RED = 'c-red', GREEN = 'c-green', GOLD = 'c-gold', WHITE = 'c-white', GREY = 'c-grey';
  const SPIN = '|/-\\';
  const DOWN = { type: 'error', error: 'The line to the North Pole is down.' };
  const MOTD = 'NPOS 2.5 - guest shell. Type help.';
  const HELP = [
    'help          this list',
    'ls            what is on the mail desk',
    'cat <file>    read one of those files',
    'clear         wipe the screen',
    'Esc           back to the menu',
    'Tab           to the buttons at the bottom',
    'F2            zoom in on the screen, and out',
  ];
  const SACK = 'sack/: tied shut. Only Santa opens it.';
  const LISTING = 'cookies.txt  naughty.db  nice.db  reindeer.cfg  sack/  sleigh.log';
  const CATS = new Map(Object.entries({
    'cookies.txt': ['Crumbs. Only crumbs.'],
    'naughty.db': ['cat: naughty.db: Permission denied. (You are in it.)'],
    'nice.db': ['cat: nice.db: Permission denied. (Still being checked. Twice.)'],
    'reindeer.cfg': ['dasher=1 dancer=1 prancer=1 vixen=1 comet=1 cupid=1 donner=1 blitzen=1', 'rudolph.nose=ON'],
    'sleigh.log': ['23:59 liftoff', '00:00 chimney', '00:01 cookies', '00:02 chimney', '00:03 cookies', '...'],
  }));
  const FLAG = [
    'cat: /flag: Permission denied. Santa keeps it in his sack, and the sack is tied shut.',
    'Nice try. Asking for the flag puts a little mark next to your name.',
    'The flag is the one thing Santa has never given to anybody.',
  ];
  const PROCESSES = ['  PID CMD', '    1 snowd', '   24 elves --wrap --fast', '   25 santa --tired', '  359 reindeer (sleeping)'];
  const SHELL = new Map(Object.entries({
    pwd: ['/north/pole/mail-desk'],
    cd: ['There is nowhere to go until the 26th.'],
    whoami: ['guest (and Santa knows if you have been bad or good)'],
    id: ['uid=1225(guest) gid=1225(children) groups=1225(children),24(waiting-for-presents)'],
    sudo: ['guest is not in the sleighers file. This incident will be reported to Mrs. Claus.'],
    su: ['Password: (nice try, only Santa knows it)'],
    rm: ['rm: cannot remove: everything here is frozen solid'],
    uname: ['NPOS 2.5 north-pole i8088 640K SnowOS'],
    date: ['December. It is always December here.'],
    uptime: ['up 39 years, 1 user, load average: jolly'],
    ps: PROCESSES,
    top: PROCESSES,
    vim: ['The elves write with quills. To exit vim, wait for spring.'],
    vi: ['The elves write with quills. To exit vim, wait for spring.'],
    nano: ['The elves write with quills.'],
    emacs: ['M-x deck-the-halls'],
    python: ['>>> import sleigh  # the reindeer handle the rest'],
    python3: ['>>> import sleigh  # the reindeer handle the rest'],
    ssh: ['You are already as far north as the wires go.'],
    telnet: ['You are already as far north as the wires go.'],
    nc: ['You are already as far north as the wires go.'],
    ping: ['PING rudolph: nose=red time=0.25 ms'],
    curl: ['The only things that come down from the internet here are snowflakes.'],
    wget: ['The only things that come down from the internet here are snowflakes.'],
    man: ['No manual entry. The elves have learned by doing since 1823.'],
    history: ['    1  check list', '    2  check list  # twice'],
    make: ['make: the elves are already on it.'],
    gcc: ['error: toys are built by hand.'],
    git: ["git: 'push' is what the reindeer do. Try again on the 24th."],
    apt: ['E: Unable to locate package. Did you ask Santa?'],
    pip: ['ERROR: No matching distribution found. Did you ask Santa?'],
    chmod: ['chmod: the sack does not care about your permissions.'],
    grep: ['grep: found 2,000,000,000 children, not printing them.'],
    find: ['find: everything is under the snow.'],
    touch: ['Cold.'],
    kill: ['kill: Santa is not a process. He is a tradition.'],
    reboot: ['Rebooting Christmas... just kidding.'],
    shutdown: ['shutdown: the North Pole has been up since 1987.'],
    bash: ['You are already in the only shell made of gingerbread.'],
    sh: ['You are already in the only shell made of gingerbread.'],
    exit: ['Nobody leaves the North Pole before the 26th. Esc goes back to the menu.'],
    quit: ['Nobody leaves the North Pole before the 26th. Esc goes back to the menu.'],
    logout: ['Nobody leaves the North Pole before the 26th. Esc goes back to the menu.'],
  }));
  const EGGS = new Map(Object.entries({
    snow: ['snow', ['The sky opens up.']],
    blizzard: ['snow', ['The sky opens up.']],
    lights: ['lights', ['Every bulb in the room goes disco.']],
    tree: ['lights', ['The tree goes disco, and the rest of the room with it.']],
    sleigh: ['sleigh', ['Jingle, jingle. Something crosses the window.']],
    rudolph: ['sleigh', ['Out of the window, a red nose lights the way.']],
    grinch: ['grinch', ['Your heart shrinks two sizes. Every light in the room goes out...']],
    cookies: [null, ['You reach for the plate. Crunch.']],
    cookie: [null, ['You reach for the plate. Crunch.']],
    milk: [null, ['No milk on this desk. The cocoa will do. Glug.']],
    cocoa: [null, ['You reach for the mug. Glug.']],
    hohoho: [null, ['HO HO HO!  (the speaker crackles)']],
    naughty: [null, ['Checking the list... checking it twice... you are: undecided.']],
    nice: [null, ['Checking the list... checking it twice... you are: undecided.']],
    jingle: [null, ['~ Jingle bells, jingle bells, jingle all the way ~']],
    sing: [null, ['~ Jingle bells, jingle bells, jingle all the way ~']],
    carol: [null, ['The radio crackles and moves on to the next carol.']],
    mistletoe: [null, ['Smooch. (It was a reindeer.)']],
    chimney: [null, ['Too narrow for you. Santa has a trick. The fire spits a spark.']],
    elf: ['elves', ['On shift until the 26th. They wave anyway, from behind the monitor and from the snow.']],
    elves: ['elves', ['Two elves wave at you from behind the monitor. The ones outside wave from the snow.']],
    joshua: [null, ['GREETINGS, PROFESSOR CLAUS.', 'A STRANGE GAME. THE ONLY WINNING MOVE IS TO BE NICE.']],
    xyzzy: [null, ['Nothing happens. A hollow voice says: HO.']],
    42: [null, ['Close. The answer is 25.']],
    xmas: ['lights', ['Merry Christmas to you too!']],
    penguin: [null, ['The penguin pretends not to hear you.']],
  }));
  const TOUCH = {
    cookies: () => Room.eat(), cookie: () => Room.eat(), milk: () => Room.sip(), cocoa: () => Room.sip(), chimney: () => Room.soot(),
    hohoho: () => Sound.play('hohoho'), jingle: () => Sound.play('bells'), sing: () => Sound.play('bells'), carol: () => Room.retune(),
    penguin: () => Room.aloof(), xyzzy: () => Sound.play('hohoho'),
  };
  const SECTIONS = [
    { id: 'home', label: 'Home' }, { id: 'shell', label: 'Shell' }, { id: 'mail', label: 'Mail' }, { id: 'files', label: 'Files' },
  ];

  let seated = false, online = false, offline = false, leaning = false, focus = 'menu', current = 'home', cursor = 0;
  let since = 0, humming = 0, columns = 60, calls = 0;

  /* ---------- the camera ---------- */

  function camera(smooth) {
    const wide = view.clientWidth, high = view.clientHeight;
    const scale = leaning ? Math.min(wide / 1064, high / 730) : Math.min(high / Room.H, wide / 1600);
    const y = leaning ? 359 : Room.H / 2;
    stage.classList.toggle('is-moving', Boolean(smooth));
    stage.style.transform = `translate(${(wide / 2 - 1200 * scale).toFixed(1)}px, ${(high / 2 - y * scale).toFixed(1)}px) scale(${scale.toFixed(4)})`;
  }

  function lean(value) {
    if (leaning === value) return;
    leaning = value;
    view.classList.toggle('is-leaning', leaning);
    $('lean').setAttribute('aria-pressed', String(leaning));
    camera(true);
    layout();
  }

  /* ---------- the line to the North Pole ---------- */

  async function ask(path, options) {
    try {
      const data = await (await fetch(path, Object.assign({ cache: 'no-store' }, options))).json();
      return data && typeof data === 'object' ? data : DOWN;
    } catch (_) {
      return DOWN;
    }
  }
  const drop = text => ask('api/letter', { method: 'POST', headers: { 'Content-Type': 'text/plain' }, body: text });

  let chain = Promise.resolve();
  function wire(job) {
    const call = calls;
    const next = chain.then(job, job).then(answer => (call === calls ? answer : null));
    chain = next.catch(() => null);
    hum(1);
    Room.traffic(1.2);
    return next.finally(() => hum(-1));
  }

  function hum(change) {
    humming = Math.max(0, humming + change);
  }
  setInterval(() => {
    const text = humming && online ? 'SANTA: ' + SPIN[Math.floor(Date.now() / 120) % 4] : '';
    for (const node of main.querySelectorAll('.hum')) if (node.textContent !== text) node.textContent = text;
    if (humming) Room.traffic(0.4);
  }, 120);

  /* ---------- lines that type themselves ---------- */

  const logs = [];
  function makeLog(node) {
    const log = {
      node, typing: [], pinned: true,
      line(className, text, slow) {
        if (!slow) log.flush();
        const row = el('p', className, slow ? '' : text);
        node.appendChild(row);
        if (slow) {
          row.classList.add('is-typing');
          log.typing.push({ row, text, shown: 0 });
        }
        while (node.childElementCount > 400) node.firstElementChild.remove();
        log.stick();
        return row;
      },
      flush() {
        for (const entry of log.typing) {
          entry.row.textContent = entry.text;
          entry.row.classList.remove('is-typing');
        }
        log.typing = [];
      },
      step(count) {
        const entry = log.typing[0];
        if (!entry) return false;
        entry.shown = Math.min(entry.text.length, entry.shown + count);
        entry.row.textContent = entry.text.slice(0, entry.shown);
        if (entry.shown >= entry.text.length) {
          entry.row.classList.remove('is-typing');
          log.typing.shift();
        }
        log.stick();
        return true;
      },
      stick() { if (log.pinned) node.scrollTop = node.scrollHeight; },
      clear() { log.typing = []; node.textContent = ''; log.pinned = true; },
      settled() { return new Promise(done => { const wait = () => (log.typing.length ? setTimeout(wait, 60) : done()); wait(); }); },
    };
    node.addEventListener('scroll', () => { log.pinned = node.scrollHeight - node.scrollTop - node.clientHeight < 30; });
    logs.push(log);
    return log;
  }
  let beat = 0;
  setInterval(() => {
    let busy = false;
    for (const log of logs) busy = log.step(3) || busy;
    if (busy && ++beat % 2 === 0) Sound.tick();
  }, 40);

  /* ---------- the screen ---------- */

  main.innerHTML = `
    <section class="pane" id="pane-home">
      <div class="pane__title"><span>WELCOME</span><span id="clock"></span></div>
      <div class="pane__body pane__body--home"><canvas class="scene" id="scene" aria-hidden="true"></canvas></div>
    </section>
    <section class="pane" id="pane-shell" hidden>
      <div class="pane__title"><span>SHELL</span><span>guest</span></div>
      <div class="pane__body"><div class="log" id="ttylog" aria-live="polite"></div></div>
      <form class="entry" id="ttyform" autocomplete="off">
        <label class="entry__prompt" for="ttyline" id="ttyprompt"></label>
        <input class="entry__input" id="ttyline" type="text" maxlength="400" spellcheck="false" autocapitalize="off" autocorrect="off" enterkeyhint="go" aria-label="Command">
      </form>
    </section>
    <section class="pane" id="pane-mail" hidden>
      <div class="pane__title"><span>MAIL</span><span>to: Santa Claus, North Pole</span></div>
      <div class="pane__body pane__body--stack">
        <div class="log log--talk" id="maillog" aria-live="polite"></div>
        <textarea class="field field--letter" id="letter" rows="3" maxlength="8192" spellcheck="false" autocapitalize="off" autocorrect="off" placeholder="Dear Santa, ..." aria-label="Your letter"></textarea>
      </div>
      <div class="pane__foot" id="mailfoot"></div>
    </section>
    <section class="pane" id="pane-files" hidden>
      <div class="pane__title"><span>FILE AREA</span><span id="filepath"></span></div>
      <div class="pane__body">
        <ul class="rows rows--files" id="filerows" tabindex="0" aria-label="Files on the board"></ul>
        <div class="code" id="code" tabindex="0" hidden></div>
      </div>
      <div class="pane__foot" id="filefoot"></div>
    </section>`;
  bar.innerHTML = '<span id="st-line"></span><span id="st-hint"></span>';

  const bootlog = makeLog($('boot')), ttylog = makeLog($('ttylog')), maillog = makeLog($('maillog'));
  const ttyline = $('ttyline'), letter = $('letter');
  const typable = node => Boolean(node) && (node.tagName === 'TEXTAREA' || (node.tagName === 'INPUT' && node.type === 'text'));
  const typing = event => !event.ctrlKey && !event.metaKey && !event.altKey && (event.key.length === 1 || ['Enter', 'Backspace', 'Delete', 'Tab'].includes(event.key));

  function buttons(node, list) {
    node.textContent = '';
    for (const [label, action] of list) {
      const button = el('button', 'btn', '[ ' + label + ' ]');
      button.type = 'button';
      button.addEventListener('click', action);
      node.appendChild(button);
    }
    node.appendChild(el('span', 'note'));
  }
  const note = (node, text, className) => {
    const spot = node.querySelector('.note');
    spot.textContent = text;
    spot.className = 'note ' + (className || 'c-dim');
  };

  function makeRows(node, render, choose, quick) {
    const rows = {
      node, items: [], cursor: 0,
      set(items, where) {
        rows.items = items;
        rows.cursor = Math.max(0, Math.min(items.length - 1, where === undefined ? rows.cursor : where));
        node.textContent = '';
        for (const item of items) {
          const { cells, className } = render(item);
          const row = el('li', className);
          for (const cell of cells) row.appendChild(el('span', '', cell));
          node.appendChild(row);
        }
        rows.paint();
      },
      paint() {
        [...node.children].forEach((row, i) => row.classList.toggle('is-cursor', i === rows.cursor));
        const row = node.children[rows.cursor];
        if (row) {
          const top = row.offsetTop - (row.offsetParent === node ? 0 : node.offsetTop);
          if (top < node.scrollTop) node.scrollTop = top;
          else if (top + row.offsetHeight > node.scrollTop + node.clientHeight) node.scrollTop = top + row.offsetHeight - node.clientHeight;
        }
        if (rows.moved) rows.moved(rows.items[rows.cursor]);
      },
      move(to) {
        if (!rows.items.length) return;
        rows.cursor = Math.max(0, Math.min(rows.items.length - 1, to));
        rows.paint();
      },
      key(event) {
        const page = Math.max(1, Math.floor(node.clientHeight / ((node.firstElementChild || node).offsetHeight || 20)) - 1);
        const jump = { ArrowDown: rows.cursor + 1, ArrowUp: rows.cursor - 1, PageDown: rows.cursor + page, PageUp: rows.cursor - page, Home: 0, End: rows.items.length - 1 }[event.key];
        if (jump !== undefined) rows.move(jump);
        else if (event.key === 'Enter' && rows.items.length) choose(rows.items[rows.cursor]);
        else return false;
        return true;
      },
      chosen: () => rows.items[rows.cursor],
    };
    node.addEventListener('click', event => {
      const row = event.target.closest('li');
      if (!row) return;
      rows.move([...node.children].indexOf(row));
      if (quick) choose(rows.items[rows.cursor]);
    });
    node.addEventListener('dblclick', event => { if (!quick && event.target.closest('li') && rows.items.length) choose(rows.items[rows.cursor]); });
    return rows;
  }

  /* ---------- what Santa (or the board) answers ---------- */

  function effect(name) {
    const lasts = Room.effect(name);
    Scene.effect(name, lasts);
    if (name !== 'grinch') return;
    crt.classList.add('is-grinch');
    clearTimeout(effect.dark);
    effect.dark = setTimeout(() => { crt.classList.remove('is-grinch'); Scene.effect(name, 0); }, lasts);
  }

  function present(flag) {
    if (Room.hasGift()) return Room.give(flag);
    for (const party of ['lights', 'snow']) Scene.effect(party, 15000);
    const far = leaning;
    lean(false);
    clearTimeout(present.timer);
    present.timer = setTimeout(() => Room.give(flag), far ? 800 : 200);
  }

  function receive(answer, log) {
    if (!answer) return;
    const gifted = answer.type === 'gift' && typeof answer.gift === 'string' && Boolean(answer.gift);
    if (gifted) present(answer.gift);
    if (answer.effect) effect(answer.effect);
    const happened = answer.egg && TOUCH[answer.egg] ? TOUCH[answer.egg]() : null;
    for (const row of typeof happened === 'string' ? [happened] : answer.lines || []) log.line(GOLD, row);
    let santa = '';
    if (gifted) santa = 'Ho ho ho! A wish like that I cannot refuse. The secret gift is yours, little one.';
    else if (answer.type === 'response') santa = answer.santa || 'Ho ho ho! I have read your letter, little one.';
    if (santa) log.line(WHITE, 'SANTA: ' + santa, true);
    if (gifted) log.line(GOLD, '[something tumbles down the chimney and lands on your desk]', true);
    if (answer.type === 'error' && answer.error) {
      log.line(RED, '! ' + answer.error);
      Sound.play('error');
    }
  }

  function judge(text) {
    const size = new TextEncoder().encode(text).length;
    return { size, flaw: !text.trim() ? 'empty' : size > 8192 ? 'too long' : '' };
  }

  const sized = bytes => (bytes < 1024 ? bytes + ' B' : bytes < 1048576 ? Math.ceil(bytes / 1024) + ' K' : (bytes / 1048576).toFixed(0) + ' M');

  /* ---------- the sections ---------- */

  const tty = { history: [], at: 0 };
  const prompt = () => (columns >= 70 ? 'guest@north-pole:~$ ' : 'guest:~$ ');

  /* The shell is a toy: every line is answered here, by the page. Nothing typed in it reaches Santa. */
  function shell(line) {
    const words = line.split(/\s+/), command = words[0].toLowerCase();
    const path = (words.slice(1).find(word => !word.startsWith('-')) || '').toLowerCase().split('/').filter(part => part && part !== '.' && part !== '~');
    const name = path[path.length - 1] || '';
    let low = line.toLowerCase();
    if (command === 'help') return { lines: HELP };
    if (low.includes('flag')) return { lines: [pick(FLAG)] };
    if (['ls', 'dir', 'll', 'cd', 'cat', 'less', 'more', 'head', 'tail', 'type'].includes(command)) {
      if (path.includes('sack')) return { lines: [SACK] };
      if (command === 'cd') return { lines: SHELL.get('cd') };
      if (['ls', 'dir', 'll'].includes(command)) return { lines: [name ? (CATS.has(name) ? name : `${command}: ${name}: buried under the snow`) : LISTING] };
      return { lines: CATS.get(name) || [`${command}: ${name || 'what?'}: buried under the snow`] };
    }
    if (command === 'echo') return { lines: [line.slice(5)] };
    if (SHELL.has(command)) return { lines: SHELL.get(command) };
    if (['ho ho ho', 'merry christmas', 'shall we play a game', 'shall we play a game?'].includes(low)) {
      low = { 'ho ho ho': 'hohoho', 'merry christmas': 'xmas' }[low] || 'joshua';
    }
    const egg = EGGS.has(low) ? low : EGGS.has(command) ? command : '';
    if (egg) return { effect: EGGS.get(egg)[0], lines: EGGS.get(egg)[1], egg };
    return { lines: [`sh: ${words[0].slice(0, 40)}: command not found`] };
  }

  function enter(text) {
    const line = text.trim();
    if (!line || !online) return;
    tty.history.push(line);
    tty.at = tty.history.length;
    ttylog.pinned = true;
    if (/^(clear|cls)$/i.test(line)) return ttylog.clear();
    ttylog.line(GREEN, prompt() + line);
    if (/^mail$/i.test(line)) return open('mail', true);
    receive(shell(line), ttylog);
  }

  const sections = {
    home: {
      first: () => null,
      show() { Scene.start(); },
      hide() { Scene.stop(); },
      hint: 'up/down or 1-4: sections   Enter: go in   F2: zoom',
    },

    shell: {
      first: () => ttyline,
      show() { ttylog.stick(); },
      hint: 'Enter: run it   up/down: earlier lines   help   Esc: menu',
      key(event) {
        if (document.activeElement !== ttyline || !tty.history.length) return false;
        if (event.key !== 'ArrowUp' && event.key !== 'ArrowDown') return false;
        tty.at = Math.max(0, Math.min(tty.history.length, tty.at + (event.key === 'ArrowUp' ? -1 : 1)));
        ttyline.value = tty.at < tty.history.length ? tty.history[tty.at] : '';
        return true;
      },
    },

    /* Mail is where Santa is: a letter goes up the line, the machine at the North Pole reads it and answers it. */
    mail: {
      busy: false,
      first: () => letter,
      hint: 'Enter: send   Shift+Enter: newline   Esc: menu',
      show() { sections.mail.check(); maillog.stick(); },
      key(event) {
        if (document.activeElement !== letter) return false;
        const page = { PageUp: -1, PageDown: 1 }[event.key];
        if (page) maillog.node.scrollTop += page * Math.max(20, maillog.node.clientHeight - 20);
        else if (event.key === 'Enter' && !event.shiftKey) sections.mail.send();
        else return false;
        return true;
      },
      check() {
        const { size, flaw } = judge(letter.value);
        note($('mailfoot'), `${size}/8192 bytes` + (size && flaw ? ' - ' + flaw : ''), size && flaw ? RED : 'c-dim');
      },
      async send() {
        const mail = sections.mail, text = letter.value;
        if (mail.busy || !text.trim()) return;
        if (judge(text).flaw) return Sound.play('error');
        mail.busy = true;
        letter.value = '';
        mail.check();
        Sound.play('send');
        maillog.pinned = true;
        maillog.line(GREEN, 'YOU: ' + text);
        const waiting = maillog.line('hum c-white', '');
        const answer = await wire(() => drop(text));
        waiting.remove();
        mail.busy = false;
        receive(answer, maillog);
        if (answer && answer.type === 'error' && !letter.value) {
          letter.value = text;
          mail.check();
        }
      },
    },

    files: {
      rows: null, open: null, listed: false,
      first: () => (sections.files.open ? $('code') : $('filerows')),
      hint: 'up/down, Enter: read   Esc: back',
      show() {
        if (!sections.files.listed) sections.files.list();
        sections.files.paint();
      },
      back() {
        if (!sections.files.open) return false;
        sections.files.open = null;
        sections.files.paint();
        refocus();
        return true;
      },
      key(event) {
        const files = sections.files, code = $('code');
        if (document.activeElement && document.activeElement.tagName === 'BUTTON') return false;
        if (!files.open) return files.rows.key(event);
        const line = parseFloat(getComputedStyle(code).lineHeight) || 20, page = code.clientHeight - line;
        const jump = { ArrowDown: line, ArrowUp: -line, PageDown: page, ' ': page, PageUp: -page, Home: -1e9, End: 1e9 }[event.key];
        if (event.key === 'Backspace') return files.back();
        if (jump === undefined || event.ctrlKey || event.metaKey) return false;
        code.scrollTop += jump;
        return true;
      },
      paint() {
        const files = sections.files, reading = Boolean(files.open);
        $('filerows').hidden = reading;
        $('code').hidden = !reading;
        $('filepath').textContent = reading ? files.open.path : '/challenge';
        buttons($('filefoot'), reading ? [['Back', files.back], ['Copy', files.copy]] : [['Read', () => files.read(files.rows.chosen())]]);
        note($('filefoot'), reading ? files.open.note : '');
      },
      list() {
        const files = sections.files;
        const rows = Array.from(CATS, ([name, lines]) => ({ name, size: lines.join('\n').length + 1, joke: lines }));
        rows.push({ name: 'sack/', locked: true });
        files.listed = true;
        files.rows.set(rows, 0);
      },
      read(file) {
        const files = sections.files;
        if (!file) return;
        if (file.locked) {
          Sound.play('error');
          return note($('filefoot'), 'sack/: tied shut. Only Santa opens it.', RED);
        }
        const text = file.joke.join('\n');
        const lines = text.replace(/\n$/, '').split('\n');
        files.open = { path: '/challenge/' + file.name, text, note: `${lines.length} line${lines.length === 1 ? '' : 's'}` };
        const code = $('code');
        code.textContent = '';
        lines.forEach((line, i) => {
          const row = el('div', 'code__line');
          row.appendChild(el('span', 'code__n', String(i + 1)));
          row.appendChild(el('span', 'code__t', line));
          code.appendChild(row);
        });
        code.scrollTop = 0;
        Room.drive(0.8);
        files.paint();
        refocus();
      },
      async copy() {
        const files = sections.files;
        if (!files.open) return;
        note($('filefoot'), (await copied(files.open.text)) ? 'copied' : 'select the text and copy it by hand', GOLD);
      },
    },
  };

  async function copied(text) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch (_) {
      const area = el('textarea');
      area.value = text;
      area.style.cssText = 'position:fixed;opacity:0';
      document.body.appendChild(area);
      area.select();
      let done = false;
      try { done = document.execCommand('copy'); } catch (__) { done = false; }
      area.remove();
      return done;
    }
  }

  sections.files.rows = makeRows($('filerows'), file => ({ cells: [file.name, file.size === undefined ? '' : sized(file.size)],
    className: file.locked ? 'c-dim' : 'c-gold' }), file => sections.files.read(file), true);
  $('ttyform').addEventListener('submit', event => {
    event.preventDefault();
    const text = ttyline.value;
    ttyline.value = '';
    enter(text);
  });
  buttons($('mailfoot'), [['Send', () => sections.mail.send()]]);
  letter.addEventListener('input', sections.mail.check);
  for (const area of [letter, ttyline]) area.addEventListener('paste', event => Hands.flurry((event.clipboardData && event.clipboardData.getData('text')) || ''));

  /* ---------- the menu and who has the keyboard ---------- */

  function drawMenu() {
    menu.textContent = '';
    SECTIONS.forEach((section, i) => {
      const button = el('button', 'bbs-menu__item');
      button.type = 'button';
      button.tabIndex = -1;
      button.dataset.id = section.id;
      button.appendChild(el('b', '', String(i + 1)));
      button.appendChild(document.createTextNode(' ' + section.label));
      button.classList.toggle('is-open', section.id === current);
      button.classList.toggle('is-cursor', focus === 'menu' && i === cursor);
      menu.appendChild(button);
    });
    const tree = el('pre', 'bbs-menu__tree');
    tree.innerHTML = '<span class="c-gold blink">*</span>\n<span class="c-pine">/</span><span class="c-red blink">o</span><span class="c-pine">\\</span>\n<span class="c-pine">/</span><span class="c-blue blink blink--late">o</span><span class="c-pine">.</span><span class="c-gold blink">o</span><span class="c-pine">\\</span>\n<span class="c-pine">/.</span><span class="c-pink blink">o</span><span class="c-pine">.</span><span class="c-red blink blink--late">o</span><span class="c-pine">.\\</span>\n<span class="c-brown">|_|</span>';
    menu.appendChild(tree);
    hint();
  }

  function hint() {
    $('st-line').textContent = '';
    $('st-line').appendChild(el('b', '', online ? 'CONNECT 2400' : 'NO CARRIER'));
    if (online) {
      const spent = Math.floor((Date.now() - since) / 1000);
      $('st-line').appendChild(document.createTextNode(`  ${String(Math.floor(spent / 60)).padStart(2, '0')}:${String(spent % 60).padStart(2, '0')}`));
    }
    $('st-hint').textContent = focus === 'menu' ? sections.home.hint : sections[current].hint;
  }

  function refocus() {
    if (focus === 'pane') {
      const target = sections[current].first();
      if (target) return target.focus({ preventScroll: true });
      focus = 'menu';
    }
    if (document.activeElement && document.activeElement !== document.body) document.activeElement.blur();
    drawMenu();
  }

  function focusMenu() {
    focus = 'menu';
    cursor = SECTIONS.findIndex(section => section.id === current);
    refocus();
  }

  function open(id, enter) {
    if (id !== current) {
      if (sections[current].hide) sections[current].hide();
      $('pane-' + current).hidden = true;
      current = id;
      $('pane-' + id).hidden = false;
      Sound.play('click');
    }
    cursor = SECTIONS.findIndex(section => section.id === id);
    focus = enter && sections[id].first() ? 'pane' : 'menu';
    if (sections[id].show) sections[id].show();
    layout();
    drawMenu();
    refocus();
  }

  function back() {
    if (focus === 'pane') {
      if (sections[current].back && sections[current].back()) return;
      focusMenu();
    } else if (leaning) lean(false);
  }

  function menuKey(event) {
    const key = event.key;
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    if (key === 'ArrowDown' || key === 'ArrowUp') {
      cursor = (cursor + (key === 'ArrowDown' ? 1 : SECTIONS.length - 1)) % SECTIONS.length;
      open(SECTIONS[cursor].id, false);
    } else if (key === 'Enter' || key === 'ArrowRight' || key === 'Tab') open(SECTIONS[cursor].id, true);
    else if (/^[1-9]$/.test(key) && Number(key) <= SECTIONS.length) open(SECTIONS[Number(key) - 1].id, true);
    else if (key.length === 1 && key !== ' ') {
      if (current === 'home') open('shell', true);
      else if (typable(sections[current].first())) open(current, true);
      return;
    } else return;
    event.preventDefault();
  }

  function paneKey(event) {
    const section = sections[current], active = document.activeElement;
    if (section.key && section.key(event)) return event.preventDefault();
    const plain = !event.ctrlKey && !event.metaKey && !event.altKey && (event.key.length === 1 || event.key === 'Backspace');
    const pressing = active && active.tagName === 'BUTTON' && (event.key === ' ' || event.key === 'Enter');
    if (plain && !pressing && !typable(active) && typable(section.first())) section.first().focus({ preventScroll: true });
  }

  /* ---------- dialing in ---------- */

  async function dial() {
    for (let tries = 0; tries < 240; tries++) {
      if (tries) await sleep(500);
      try {
        if ((await fetch('./', { cache: 'no-store' })).ok) return true;
      } catch (_) {}
    }
    return false;
  }

  let dialing = 0;
  async function boot() {
    const mine = ++dialing;
    online = offline = false;
    calls++;
    if (document.activeElement && document.activeElement !== document.body) document.activeElement.blur();
    crt.classList.remove('is-off');
    crt.classList.add('is-booting');
    bootlog.clear();
    Room.carrier(false);
    hint();
    Sound.play('degauss');
    await sleep(600);
    bootlog.line(GREY, 'KRINGLE 640K   BIOS 2.5   (C) 1987 KRINGLE SYSTEMS');
    await sleep(300);
    bootlog.line(GREY, '640K OK');
    await sleep(400);
    bootlog.line(GREY, 'ATDT 1-800-NORTH-POLE', true);
    const ring = Sound.dial('1800667847653');
    Room.traffic(2);
    await bootlog.settled();
    const spin = bootlog.line(GOLD, '');
    const turning = setInterval(() => { spin.textContent = SPIN[Math.floor(Date.now() / 120) % 4] + ' dialing...'; }, 120);
    const [up] = await Promise.all([dial(), sleep(Math.max(1500, ring * 1000))]);
    clearInterval(turning);
    spin.remove();
    if (mine !== dialing) return;
    if (!up) {
      bootlog.line(RED, 'NO CARRIER');
      bootlog.line(GREY, 'Press any key to dial again.');
      Sound.play('error');
      offline = true;
      return;
    }
    Sound.play('carrier');
    Room.carrier(true);
    Room.traffic(2.6);
    await sleep(800);
    bootlog.line(GREY, 'CONNECT 2400');
    await sleep(500);
    bootlog.line(GOLD, 'NORTH POLE BBS  -  640K of memory, most of it snow', true);
    await sleep(1500);
    if (mine !== dialing) return;

    for (const log of [ttylog, maillog]) log.clear();
    ttylog.line(GREY, MOTD);
    humming = 0;
    letter.value = '';
    since = Date.now();
    online = true;
    crt.classList.remove('is-booting');
    open('home', false);
  }

  function sit() {
    if (seated) return;
    seated = true;
    Sound.start();
    Hands.sit(true);
    const curtain = $('curtain');
    curtain.classList.add('is-gone');
    setTimeout(() => curtain.remove(), 900);
    boot();
  }

  /* ---------- keys, hands, mouse ---------- */

  const held = new Map();
  const MODIFIER = /^(Shift|Control|Alt|Meta|CapsLock)/;

  function route(event) {
    const key = event.key;
    if (!seated) {
      if (key === 'Enter' || key === ' ' || (key.length === 1 && !event.ctrlKey && !event.metaKey && !event.altKey)) {
        event.preventDefault();
        sit();
      }
      return;
    }
    if (!card.hidden) {
      if (key === 'Escape') {
        event.preventDefault();
        fold();
      } else if (key === 'Tab' || (typing(event) && !card.contains(document.activeElement))) {
        event.preventDefault();
        (document.activeElement === $('copy') ? $('fold') : $('copy')).focus({ preventScroll: true });
      }
      return;
    }
    if (event.code === 'F2') {
      event.preventDefault();
      return lean(!leaning);
    }
    if (!Room.powered()) {
      if (typing(event)) {
        event.preventDefault();
        Room.dark();
      }
      return;
    }
    if (offline) {
      if (!event.ctrlKey && !event.metaKey && !event.altKey && (key.length === 1 || key === 'Enter')) {
        event.preventDefault();
        boot();
      }
      return;
    }
    if (!online) {
      if (typing(event)) event.preventDefault();
      return;
    }
    if (key === 'Escape') {
      event.preventDefault();
      return back();
    }
    if (focus === 'menu') return menuKey(event);
    paneKey(event);
  }

  document.addEventListener('keydown', event => {
    if (!event.repeat) {
      Hands.press(event.code, event.key);
      if (seated && !MODIFIER.test(event.code)) Sound.key(event.code);
    }
    held.set(event.code, performance.now());
    route(event);
  }, true);
  document.addEventListener('keyup', event => {
    held.delete(event.code);
    Hands.release(event.code, event.key);
    if (event.key === 'Meta') {
      held.clear();
      Hands.rest();
    }
  }, true);
  window.addEventListener('blur', () => {
    held.clear();
    Hands.rest();
  });
  setInterval(() => {
    const now = performance.now();
    for (const [code, at] of held) {
      if (now - at > 1600 && !MODIFIER.test(code)) {
        held.delete(code);
        Hands.release(code);
      }
    }
    if (online) hint();
  }, 500);

  $('curtain').addEventListener('click', sit);
  $('lean').addEventListener('click', () => lean(!leaning));
  $('room').addEventListener('mousedown', event => event.preventDefault());
  $('fx').addEventListener('mousedown', event => event.preventDefault());
  $('room').addEventListener('dblclick', event => { if (event.target.closest('#monitor') && !event.target.closest('.hot')) lean(!leaning); });
  menu.addEventListener('mousedown', event => event.preventDefault());
  menu.addEventListener('click', event => {
    const item = event.target.closest('[data-id]');
    if (item && online) open(item.dataset.id, true);
  });
  main.addEventListener('click', event => {
    if (!online || !sections[current].first()) return;
    focus = 'pane';
    drawMenu();
    const idle = !event.target.closest('button, input, textarea, li, .code') && window.getSelection().isCollapsed;
    if (idle) refocus();
  }, true);

  /* ---------- the gift ---------- */

  function fold() {
    card.hidden = true;
    refocus();
  }
  window.addEventListener('gift-open', event => {
    const flag = $('flag');
    flag.textContent = event.detail;
    $('copy').textContent = 'copy';
    card.hidden = false;
    for (let size = 30; size >= 14; size -= 2) {
      flag.style.fontSize = size + 'px';
      if (flag.scrollWidth <= flag.clientWidth) break;
    }
    $('copy').focus({ preventScroll: true });
  });
  $('copy').addEventListener('click', async () => { $('copy').textContent = (await copied($('flag').textContent)) ? 'copied!' : 'select it by hand'; });
  $('fold').addEventListener('click', fold);
  card.addEventListener('click', event => { if (event.target === card) fold(); });

  /* ---------- sizes and clocks ---------- */

  function layout() {
    const scene = $('scene'), probe = el('span', '', 'MMMMMMMMMM');
    probe.style.cssText = 'position:absolute;visibility:hidden;white-space:pre';
    main.appendChild(probe);
    const wide = probe.offsetWidth / 10 || 10, tall = parseFloat(getComputedStyle(main).lineHeight) || 26;
    probe.remove();
    columns = Math.floor((main.clientWidth - 2 * wide) / wide);
    $('ttyprompt').textContent = prompt();
    if (current === 'home') {
      const body = scene.parentNode;
      Scene.size(Math.max(20, Math.floor(body.clientWidth / wide) - 2), Math.max(8, Math.floor((body.clientHeight - 4) / tall)), wide, tall);
    }
  }

  function clock() {
    const now = new Date();
    $('clock').textContent = now.toLocaleDateString('en-US', { month: 'short', day: '2-digit' }) + '  ' + now.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
  }

  view.addEventListener('scroll', () => { view.scrollTop = view.scrollLeft = 0; });
  Scene.mount($('scene'));
  window.addEventListener('resize', () => { camera(false); layout(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(layout);
  setInterval(clock, 10000);
  clock();
  camera(false);
  drawMenu();
  $('curtain').focus();
})();
