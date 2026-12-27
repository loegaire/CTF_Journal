// Talking to the game servers of other players.
//
// The net layer is a plain mesh: it tells us when a link to a peer opens
// or closes and carries packets. Everything about what to send, to whom,
// and what to believe lives here.

import { INTEREST_RADIUS, CHUNK, MAP_W, MAP_H, chunkDist } from '../shared/constants.js';
import { NPCS } from '../shared/data/npcs.js';
import { ITEMS } from '../shared/data/items.js';
import { OP, DIR_DX, DIR_DY, encodeDirs, MAX_CHAT } from '../shared/protocol.js';
import * as P from './player.js';
import { IDLE, MINE, THEIRS, DEAD } from './combat.js';

const HEARTBEAT = 16;      // ticks between PRESENCE heartbeats
const PEER_TIMEOUT = 120;  // ticks of silence before a peer is dropped
const clampX = (x) => Math.max(0, Math.min(MAP_W - 1, x | 0));
const clampY = (y) => Math.max(0, Math.min(MAP_H - 1, y | 0));
const str = (s, max) => String(s == null ? '' : s).slice(0, max);
// Tick numbers are far larger than 32 bits, so they must never go through "| 0".
const tick = (v) => (Number.isFinite(+v) ? Math.trunc(+v) : 0);

export const peerMethods = {
  // ---------------------------------------------------------------- sending
  sendTo(id, pkt) { if (this.peers.has(id)) this.emit({ e: 'net.send', to: [id], pkt }); },
  sendNear(pkt) {
    const to = [];
    for (const r of this.peers.values()) if (r.near) to.push(r.id);
    if (to.length) this.emit({ e: 'net.send', to, pkt });
  },
  sendAll(pkt) {
    if (this.peers.size) this.emit({ e: 'net.send', to: [...this.peers.keys()], pkt });
  },

  statePacket() {
    const p = this.p;
    return [OP.STATE, {
      name: p.name, look: p.look, gear: P.gearVis(p), lvl: p.combat,
      x: p.x, y: p.y, hp: p.hp, mhp: p.maxHp, act: p.act, face: p.face,
      mt: this.tickNo, dirs: encodeDirs(p.x, p.y, p.path),
    }];
  },

  worldPacket() {
    const dead = [];
    this.rt.forEach((rt, id) => { if (rt.mode === DEAD) dead.push([id, rt.respawnAt]); });
    const drops = [];
    for (const g of this.ground.values()) if (g.pub) drops.push([g.id, g.item, g.n, g.x, g.y, g.until]);
    return [OP.WORLD, dead, [...this.depleted], drops];
  },

  // ---------------------------------------------------------------- links
  // The player has a new identity among the other players (they have joined
  // the room again). Everyone who knew the old one is a stranger for now.
  rename(id) {
    if (typeof id !== 'string' || !/^[A-Za-z0-9_-]{1,64}$/.test(id) || id === this.p.id) return;
    for (const peer of [...this.peers.keys()]) this.peerClose(peer);
    this.p.id = id;
  },

  peerOpen(id) {
    if (!this.p || id === this.p.id) return;
    this.peers.set(id, {
      id, known: false, near: false, cx: -99, cy: -99, seen: this.tickNo, asked: 0,
      name: 'Elf', look: {}, gear: {}, lvl: 1, x: 0, y: 0, hp: 10, mhp: 10, act: '', face: null, dirs: '', mt: 0, step: 0,
    });
    this.sendTo(id, [OP.PRESENCE, this.p.cx, this.p.cy]);
  },

  peerClose(id) {
    const r = this.peers.get(id);
    if (!r) return;
    this.peers.delete(id);
    if (r.near) this.emit({ e: 'pgone', id });
    this.forgetPeer(id);
  },

  // Whatever a peer was responsible for goes back to normal when they leave.
  forgetPeer(id) {
    for (const rt of this.rt) if (rt.mode === THEIRS && rt.owner === id) rt.mode = IDLE;
    let changed = false;
    for (const [key, g] of this.theirs) if (g.owner === id) { this.theirs.delete(key); changed = true; }
    if (changed) this.sendGround();
  },

  // My chunk changed: tell the page and every linked peer, then work
  // out afresh who is in range.
  chunkChanged() {
    const p = this.p;
    this.emit({ e: 'net.at', cx: p.cx, cy: p.cy });
    this.sendAll([OP.PRESENCE, p.cx, p.cy]);
    for (const r of this.peers.values()) this.evalNear(r);
  },

  evalNear(r) {
    const p = this.p;
    const near = chunkDist(p.cx, p.cy, r.cx, r.cy) <= INTEREST_RADIUS;
    if (near && !r.near) {
      r.near = true;
      this.sendTo(r.id, this.statePacket());
      this.sendTo(r.id, this.worldPacket());
      if (p.combatNpc >= 0) { const rt = this.rt[p.combatNpc]; this.sendTo(r.id, [OP.NPC, p.combatNpc, rt.x, rt.y, rt.hp, rt.claimTick]); }
    } else if (!near && r.near) {
      r.near = false;
      r.known = false;
      this.emit({ e: 'pgone', id: r.id });
      this.forgetPeer(r.id);
    }
  },

  tickPeers() {
    const t = this.tickNo, p = this.p;
    if (t % HEARTBEAT === 0) this.sendAll([OP.PRESENCE, p.cx, p.cy]);
    for (const r of this.peers.values()) {
      if (t - r.seen > PEER_TIMEOUT) { this.peerClose(r.id); continue; }
      // walk remote players along the path they announced
      while (r.step < r.dirs.length && r.mt + r.step < t) {
        const d = r.dirs.charCodeAt(r.step) - 48;
        r.x = clampX(r.x + DIR_DX[d]); r.y = clampY(r.y + DIR_DY[d]);
        r.step++;
      }
    }
  },

  visiblePlayers() {
    const out = [];
    for (const r of this.peers.values()) {
      if (!r.near || !r.known) continue;
      out.push([r.id, r.x, r.y, r.act, r.face ? r.face[0] : -1, r.face ? r.face[1] : -1, r.hp, r.mhp]);
    }
    return out;
  },

  pinfo(r) { this.emit({ e: 'pinfo', id: r.id, name: r.name, look: r.look, gear: r.gear, lvl: r.lvl }); },

  // ---------------------------------------------------------------- receiving
  peerPacket(from, pkt) {
    const r = this.peers.get(from);
    if (!r || !Array.isArray(pkt)) return;
    r.seen = this.tickNo;
    try { this.onPacket(r, pkt); } catch (err) { /* a malformed packet is simply dropped */ }
  },

  onPacket(r, pkt) {
    const t = this.tickNo, p = this.p;
    const op = pkt[0];
    if (op === OP.PRESENCE) {
      r.cx = pkt[1] | 0; r.cy = pkt[2] | 0;
      return this.evalNear(r);
    }
    if (op === OP.REQ) return this.sendTo(r.id, this.statePacket());
    if (op === OP.STATE) {
      const s = pkt[1] || {};
      r.name = P.cleanName(s.name); r.look = s.look && typeof s.look === 'object' ? s.look : {};
      r.gear = s.gear && typeof s.gear === 'object' ? s.gear : {}; r.lvl = s.lvl | 0;
      r.x = clampX(s.x); r.y = clampY(s.y); r.hp = s.hp | 0; r.mhp = Math.max(1, s.mhp | 0);
      r.act = str(s.act, 12); r.face = Array.isArray(s.face) ? [+s.face[0] || 0, +s.face[1] || 0] : null;
      this.setRemotePath(r, s.mt, r.x, r.y, s.dirs);
      r.cx = Math.floor(r.x / CHUNK); r.cy = Math.floor(r.y / CHUNK);
      r.known = true;
      this.evalNear(r);
      if (r.near) this.pinfo(r);
      return;
    }
    // Everything below only matters for peers we can see.
    if (!r.near) return;
    if (!r.known && op !== OP.WORLD && op !== OP.RES && op !== OP.NPC_DEAD) {
      if (t - r.asked > 10) { r.asked = t; this.sendTo(r.id, [OP.REQ]); }
      return;
    }
    switch (op) {
      case OP.MOVE: return this.setRemotePath(r, pkt[1], pkt[2], pkt[3], pkt[4]);
      case OP.POS: r.x = clampX(pkt[1]); r.y = clampY(pkt[2]); r.dirs = ''; r.step = 0; return;
      case OP.ACT: r.act = str(pkt[1], 12); r.face = pkt[2] >= 0 ? [+pkt[2] || 0, +pkt[3] || 0] : null; return;
      case OP.GEAR: r.gear = pkt[1] && typeof pkt[1] === 'object' ? pkt[1] : {}; r.lvl = pkt[2] | 0; return this.pinfo(r);
      case OP.LOOK: r.name = P.cleanName(pkt[1]); r.look = pkt[2] && typeof pkt[2] === 'object' ? pkt[2] : {}; return this.pinfo(r);
      case OP.HP: r.hp = pkt[1] | 0; r.mhp = Math.max(1, pkt[2] | 0); return;
      case OP.CHAT: {
        const text = str(pkt[1], MAX_CHAT).replace(/[\u0000-\u001f]/g, ' ').trim();
        if (!text) return;
        this.emit({ e: 'chat', id: r.id, name: r.name, text });
        this.fx.push(['say', 'p:' + r.id, text]);
        return;
      }
      case OP.FX: {
        if (!Array.isArray(pkt[1])) return;
        for (const fx of pkt[1].slice(0, 12)) {
          if (!Array.isArray(fx) || typeof fx[0] !== 'string') continue;
          if (fx[0] === 'bell') { this.emit({ e: 'bell', name: r.name }); continue; }
          this.fx.push(fx.slice(0, 6));
        }
        return;
      }
      case OP.NPC: return this.onPeerNpc(r, pkt[1] | 0, pkt[2], pkt[3], pkt[4] | 0, tick(pkt[5]));
      case OP.NPC_FREE: {
        const rt = this.rt[pkt[1] | 0];
        if (rt && rt.mode === THEIRS && rt.owner === r.id) { rt.mode = IDLE; p.assist.delete(pkt[1] | 0); }
        return;
      }
      case OP.NPC_DEAD: return this.onPeerNpcDead(r, pkt[1] | 0, tick(pkt[2]));
      case OP.NPC_HIT: {
        const n = this.world.npcs[pkt[1] | 0];
        if (n && this.rt[n.id].mode === MINE) this.damageNpc(n, Math.max(0, Math.min(99, pkt[2] | 0)));
        return;
      }
      case OP.RES: return this.onPeerRes(pkt[1] | 0, tick(pkt[2]));
      case OP.WORLD: {
        if (Array.isArray(pkt[1])) for (const d of pkt[1].slice(0, 400)) if (Array.isArray(d)) this.onPeerNpcDead(null, d[0] | 0, tick(d[1]));
        if (Array.isArray(pkt[2])) for (const d of pkt[2].slice(0, 800)) if (Array.isArray(d)) this.onPeerRes(d[0] | 0, tick(d[1]));
        if (Array.isArray(pkt[3])) for (const d of pkt[3].slice(0, 60)) if (Array.isArray(d)) this.onPeerDrop(r, d);
        return;
      }
      case OP.DROP: return this.onPeerDrop(r, pkt.slice(1));
      case OP.UNDROP: if (this.theirs.delete(r.id + ':' + (pkt[1] | 0))) this.sendGround(); return;
      case OP.TAKE: {
        const g = this.ground.get(pkt[1] | 0);
        if (!g || !g.pub) return;
        this.sendTo(r.id, [OP.GIVE, g.id, g.item, g.n]); // before the UNDROP that removeGround announces
        this.removeGround(g.id);
        this.sendGround();
        return;
      }
      case OP.GIVE: {
        const key = r.id + ':' + (pkt[1] | 0), g = this.theirs.get(key);
        if (!g || !g.asked) return; // only what we asked for
        this.theirs.delete(key);
        this.award(g.item, g.n);
        this.sfx(g.item === 'coins' ? 'coins' : 'pickup');
        this.sendGround();
        return;
      }
      default: return;
    }
  },

  setRemotePath(r, mt, x, y, dirs) {
    const t = this.tickNo;
    r.x = clampX(x); r.y = clampY(y);
    r.dirs = typeof dirs === 'string' && /^[0-7]*$/.test(dirs) ? dirs.slice(0, 600) : '';
    r.mt = Math.abs(tick(mt) - t) <= 20 ? tick(mt) : t;
    r.step = 0;
  },

  onPeerNpc(r, id, x, y, hp, claimTick) {
    const n = this.world.npcs[id], rt = this.rt[id], p = this.p;
    if (!n || !NPCS[n.type].hp) return;
    if (rt.mode === MINE) {
      // We both claimed it. The earlier claim keeps it; ties go to the lower id.
      const theyWin = claimTick < rt.claimTick || (claimTick === rt.claimTick && r.id < p.id);
      if (!theyWin) return this.sendTo(r.id, [OP.NPC, id, rt.x, rt.y, rt.hp, rt.claimTick]);
      if (p.combatNpc === id) p.combatNpc = -1;
    }
    rt.mode = THEIRS; rt.owner = r.id;
    rt.x = clampX(x); rt.y = clampY(y);
    rt.hp = Math.max(1, Math.min(NPCS[n.type].hp, hp));
    rt.claimTick = claimTick; rt.seen = this.tickNo;
  },

  onPeerNpcDead(r, id, respawnAt) {
    const n = this.world.npcs[id], rt = this.rt[id], p = this.p, t = this.tickNo;
    if (!n || !NPCS[n.type].hp || rt.mode === MINE) return;
    if (respawnAt <= t || respawnAt > t + 2000) return;
    const [x, y] = rt.mode === THEIRS ? [rt.x, rt.y] : this.npcPos(n);
    rt.mode = DEAD; rt.respawnAt = respawnAt;
    if (r && p.assist.has(id)) {
      p.assist.delete(id);
      this.lootFor(n, x, y);
    }
    if (p.intent && p.intent.t === 'npc' && p.intent.id === id) this.idle(true);
  },

  onPeerDrop(r, d) {
    const gid = d[0] | 0, item = String(d[1]), n = Math.max(1, Math.min(1e7, d[2] | 0)), until = tick(d[5]), t = this.tickNo;
    if (!ITEMS[item] || ITEMS[item].quest || until <= t || this.theirs.size > 200) return;
    this.theirs.set(r.id + ':' + gid, { lid: this.theirSeq--, owner: r.id, gid, item, n, x: clampX(d[3]), y: clampY(d[4]), until: Math.min(until, t + 600) });
    this.sendGround();
  },

  onPeerRes(id, until) {
    const o = this.world.objects[id], t = this.tickNo;
    if (!o || !o.res || until <= t || until > t + 1000) return;
    if (!this.depleted.has(id)) this.emit({ e: 'res', id, gone: true });
    this.depleted.set(id, until);
    const it = this.p.intent;
    if (it && it.t === 'obj' && it.id === id && it.begun) { this.msg('Someone else got there first.'); this.idle(); }
  },
};
