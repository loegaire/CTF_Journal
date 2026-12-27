// The Northlight server: one of these runs for each player.
//
// It answers on a single port. Ordinary requests are for the game's files.
// The page then connects back to /ws and plays through the GameServer that
// lives in this process, which also keeps the player's elf between visits.
//
// It begins by setting aside what is its own (the flag, the elf's file, its
// port), and from then on it reads files as whoever owns the page: see
// settle().

import { createServer } from 'node:http';
import { closeSync, constants, createReadStream, fstatSync, ftruncateSync, lstatSync, mkdirSync, openSync, readFileSync, readSync, statSync, writeSync } from 'node:fs';
import { extname, join, normalize, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { WebSocketServer } from 'ws';
import { GameServer } from './server.js';
import { polite } from './polite.js';

const HOME = resolve(fileURLToPath(new URL('..', import.meta.url)));
const PUBLIC = join(HOME, 'public');
const HOST = process.env.HOST || '0.0.0.0';
const PORT = +(process.env.PORT || 8080);
const STATE = process.env.STATE_DIR || '/var/lib/northlight';
const ELF = join(STATE, 'elf.json');
const FLAG = process.env.FLAG_FILE || '/flag';

// ---------------------------------------------------------------- what is this server's own
function readFlag() {
  try { return readFileSync(FLAG, 'utf8').trim(); } catch (err) { return ''; }
}

// The elf is kept in one file, in a directory that belongs to this server
// alone. The file is opened once and held open.
function openElf() {
  mkdirSync(STATE, { recursive: true, mode: 0o700 });
  const dir = lstatSync(STATE);
  if (!dir.isDirectory() || dir.uid !== process.getuid() || dir.mode & 0o077) throw new Error(`${STATE} has to be a private directory of this server's own`);
  return openSync(ELF, constants.O_RDWR | constants.O_CREAT | constants.O_NOFOLLOW, 0o600);
}

const flag = readFlag();
const elf = openElf();

function loadElf() {
  try {
    const text = Buffer.alloc(fstatSync(elf).size);
    readSync(elf, text, 0, text.length, 0);
    return JSON.parse(text.toString('utf8'));
  } catch (err) { return null; }
}

function keepElf(blob) {
  const text = Buffer.from(JSON.stringify(blob));
  writeSync(elf, text, 0, text.length, 0);
  ftruncateSync(elf, text.length);
}

// The page and its scripts belong to the player, who may change them. Once
// it is listening, this process reads files as the player does, for good.
function settle() {
  const owner = statSync(PUBLIC);
  if (process.getuid() !== 0 || owner.uid === 0) return;
  process.setgroups([]);
  process.setegid(owner.gid);
  process.seteuid(owner.uid);
}

// ---------------------------------------------------------------- the game's files
// Nothing is cached, so an edited file is what the next page load gets.
const TYPES = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8', '.json': 'application/json', '.txt': 'text/plain; charset=utf-8',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.ico': 'image/x-icon', '.woff2': 'font/woff2',
};

// The open file a request is for, or null. A folder stands for its index.html.
function find(url) {
  let path;
  try { path = decodeURIComponent(new URL(url, 'http://northlight').pathname); } catch (err) { return null; }
  if (path.includes('\0')) return null;
  let file = join(PUBLIC, normalize('/' + path));
  for (let tries = 0; tries < 2; tries++) {
    let fd;
    try { fd = openSync(file, constants.O_RDONLY | constants.O_NONBLOCK); } catch (err) { return null; }
    const info = fstatSync(fd);
    if (info.isFile()) return { fd, file, size: info.size };
    closeSync(fd);
    if (!info.isDirectory()) return null;
    file = join(file, 'index.html');
  }
  return null;
}

const server = createServer((req, res) => {
  if (req.method !== 'GET' && req.method !== 'HEAD') { res.writeHead(405, { allow: 'GET, HEAD' }); return res.end(); }
  const found = find(req.url);
  if (!found) { res.writeHead(404, { 'content-type': 'text/plain; charset=utf-8' }); return res.end('Not found\n'); }
  res.writeHead(200, { 'content-type': TYPES[extname(found.file)] || 'application/octet-stream', 'content-length': found.size, 'cache-control': 'no-store' });
  if (req.method === 'HEAD') { closeSync(found.fd); return res.end(); }
  createReadStream(found.file, { fd: found.fd }).on('error', () => res.destroy()).pipe(res);
});

// ---------------------------------------------------------------- the game
// One elf is in play at a time. A page that boots takes over from any
// page that was playing before it.
let playing = null;

function stop(text) {
  if (!playing) return;
  const { socket, game, timer } = playing;
  playing = null;
  clearInterval(timer);
  game.flush();
  if (text && socket.readyState === 1) socket.send(JSON.stringify({ e: 'bye', text }));
  socket.close();
}

function play(socket, cmd) {
  stop('This elf has been picked up from another page.');
  const send = (evt) => { if (socket.readyState === 1) socket.send(JSON.stringify(evt)); };
  const game = new GameServer({
    now: () => Date.now(),
    emit: (evt) => (evt.e === 'save' ? keepElf(evt.blob) : send(evt)),
    flag: () => flag,
  });
  const careful = (fn) => {
    try { fn(); } catch (err) { console.error(err); send({ e: 'error', text: String((err && err.message) || err) }); }
  };
  const id = /^[a-z0-9]{6,24}$/.test(cmd.id) ? cmd.id : Math.random().toString(36).slice(2, 12);
  const profile = cmd.profile && typeof cmd.profile === 'object' ? cmd.profile : null;
  playing = { socket, game, careful, timer: setInterval(() => careful(() => game.pump()), 50) };
  careful(() => game.handle({ c: 'boot', id, save: cmd.fresh ? null : loadElf(), profile }));
}

const sockets = new WebSocketServer({ server, path: '/ws', maxPayload: 64 * 1024 });
sockets.on('connection', (socket) => {
  socket.on('message', (data) => {
    let cmd;
    try { cmd = JSON.parse(data); } catch (err) { return; }
    if (!cmd || typeof cmd.c !== 'string') return;
    if (cmd.c === 'hello') {
      const elf = loadElf();
      return socket.send(JSON.stringify({ e: 'hello', elf: elf && { name: polite(elf.name), look: elf.look } }));
    }
    if (cmd.c === 'boot') return play(socket, cmd);
    if (playing && playing.socket === socket) playing.careful(() => playing.game.handle(cmd));
  });
  socket.on('close', () => { if (playing && playing.socket === socket) stop(); });
  socket.on('error', () => {});
});

server.listen(PORT, HOST, () => {
  settle();
  console.log(`Northlight is listening on ${HOST}:${PORT}`);
});
for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, () => { stop(); process.exit(0); });
