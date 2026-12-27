// The game server for one player.
//
// It owns that player's character and simulates the world around them:
// it moves them about the map, rolls their skilling and combat, runs the
// NPCs they fight, steps conversations and quests, and trades state with
// the game servers of nearby players. The page only renders what this
// server reports and sends it commands (see shared/protocol.js).
//
// It has no network of its own: `io` supplies a clock, a way to emit
// events and the flag, and main.js hosts it.

import { TICK_MS, SPAWN, VIEW_TILES, CHUNK, MAP_W, MAP_H, tileDist } from '../shared/constants.js';
import { getWorld, isVeil } from '../shared/world/gen.js';
import { buildRoutes, routePos } from '../shared/world/routes.js';
import { adjacentTo, besideRect, atTile } from '../shared/world/pathfind.js';
import { ITEMS, itemName, SLOTS } from '../shared/data/items.js';
import { NPCS } from '../shared/data/npcs.js';
import { RESOURCES, OBJECTS } from '../shared/data/resources.js';
import { RECIPES, recipesFor, STATION_TITLES, STATION_FX, SHOPS, SELL_RATE } from '../shared/data/recipes.js';
import { SKILL } from '../shared/data/skills.js';
import { OP, DIR_DX, DIR_DY, encodeDirs, MAX_CHAT } from '../shared/protocol.js';
import * as P from './player.js';
import { QUESTS, QUEST, TALK, DONE, telescope, greatTree, VEIL_LINES, WELL_LINES } from './content.js';
import { combatMethods, IDLE, MINE, THEIRS, DEAD } from './combat.js';
import { peerMethods } from './peers.js';
import { tidy } from './polite.js';

const GATHER_TICKS = 4;
const SAVE_EVERY = 20;
const GROUND_TICKS = 500;
const MAX_ROUTE = 1024;       // steps in one route
const STRANDED_TICKS = 4;     // how long an errand waits for a route before it is dropped
const ERRANDS = new Set(['npc', 'obj', 'ground', 'veil']);

export class GameServer {
  constructor(io) {
    this.io = io; // { now(): ms on the shared clock, emit(event), flag(): text }
    this.world = getWorld();
    this.routes = buildRoutes(this.world);
    this.rt = this.world.npcs.map(() => ({ mode: IDLE, x: 0, y: 0, hp: 0, owner: null, claimTick: 0, respawnAt: 0, attackAt: 0, seen: 0, stuck: 0, sent: 0 }));
    this.depleted = new Map();   // object id -> respawn tick
    this.ground = new Map();     // ground item id -> { id, item, n, x, y, until, pub }
    this.groundSeq = 1;
    this.theirs = new Map();     // things other players dropped: "peer:dropId" -> { lid, owner, gid, item, n, x, y, until }
    this.theirSeq = -1;          // they get negative local ids so the client can tell them apart
    this.peers = new Map();
    this.fx = [];
    this.p = null;
    this.tickNo = 0;
    this.dialog = null;
    this.ui = null;
    this.dirty = false;
    this.area = -1;
    this.online = 1;
    this.initCravings();
  }

  // Everything the page is shown passes through here. Players' own words are
  // tidied on the way; what goes to other players' servers is left as typed.
  emit(evt) { this.io.emit(tidy(evt)); }
  msg(text, kind = 'game') { this.emit({ e: 'msg', text, kind }); }
  sfx(name) { this.emit({ e: 'sfx', name }); }
  rnd(n) { return Math.floor(Math.random() * n); }
  roll(chance) { return Math.random() < chance; }
  get me() { return 'p:' + this.p.id; }

  // ---------------------------------------------------------------- boot
  boot({ id, save, profile }) {
    this.tickNo = Math.floor(this.io.now() / TICK_MS);
    const p = P.fromSave(id, save, this.tickNo) || P.newPlayer(id, profile);
    if (profile && profile.name && !save) p.name = P.cleanName(profile.name);
    this.p = p;
    if (this.world.blocked(p.x, p.y)) { p.x = SPAWN.x; p.y = SPAWN.y; }
    p.path = [];
    p.intent = null;
    p.act = '';
    p.face = null;
    p.attackAt = 0;
    p.eatAt = 0;
    p.gatherAt = 0;
    p.combatNpc = -1;
    p.assist = new Set();
    p.cooldowns = {};
    p.cx = Math.floor(p.x / CHUNK); p.cy = Math.floor(p.y / CHUNK);
    this.emit({
      e: 'init', id: p.id, name: p.name, look: p.look, tick: this.tickNo,
      me: this.selfState(), inv: this.invState(), equip: { ...p.equip }, xp: { ...p.xp }, stance: p.stance,
      quests: this.questState(), effects: this.effectState(), bellHung: this.q('silent_night') >= 3, fresh: !save,
    });
    this.emit({ e: 'net.at', cx: p.cx, cy: p.cy });
    this.checkArea();
    if (!save) {
      this.msg('Welcome to Northlight.', 'lore');
      this.msg('Elder Tannen is waiting by the Great Tree. Click him to talk.', 'quest');
    } else {
      this.msg(`Welcome back, ${p.name}.`, 'lore');
    }
    this.dirty = true;
  }

  // The character as it stands, for the host to keep.
  flush() {
    if (this.p) this.emit({ e: 'save', blob: P.saveBlob(this.p, this.tickNo) });
  }

  // Called often by the host; runs any ticks that are due.
  pump() {
    if (!this.p) return;
    const cur = Math.floor(this.io.now() / TICK_MS);
    if (cur - this.tickNo > 40) this.tickNo = cur - 1; // slept: skip ahead rather than replay
    while (this.tickNo < cur) this.tick(this.tickNo + 1);
  }

  // ---------------------------------------------------------------- state snapshots
  selfState() {
    const p = this.p;
    const dest = p.path.length ? p.path[p.path.length - 1] : null;
    return {
      x: p.x, y: p.y, hp: p.hp, mhp: p.maxHp, act: p.act, face: p.face, dest, route: encodeDirs(p.x, p.y, p.path), job: p.intent ? p.intent.t : '',
      tgt: p.intent && p.intent.t === 'npc' && p.intent.opt === 'attack' ? p.intent.id : -1, lvl: p.combat,
    };
  }
  invState() { return this.p.inv.map((s) => (s ? [s.id, s.n] : 0)); }
  effectState() {
    const out = [];
    for (const [kind, e] of Object.entries(this.p.effects)) if (e.until > this.tickNo) out.push([kind, e.until - this.tickNo]);
    return out;
  }
  questState() {
    const api = this.scriptApi();
    return QUESTS.map((q) => {
      const st = this.q(q.key);
      const locked = (q.needs || []).some((k) => this.q(k) !== DONE);
      const journal = st === 0 ? [locked ? 'I have a feeling I am not ready for this yet. There are other troubles to settle first.' : `I can start this by speaking to ${q.giver}, at ${q.where}.`] : q.journal(st, api);
      if (st !== DONE && q.hint && !locked) journal.push(q.hint);
      return { key: q.key, name: q.name, state: st === 0 ? 0 : st === DONE ? 2 : 1, journal };
    });
  }
  sendInv() { this.emit({ e: 'inv', inv: this.invState() }); this.dirty = true; }
  sendEquip() {
    const p = this.p;
    this.emit({ e: 'equip', equip: { ...p.equip }, bonus: P.bonuses(p) });
    this.sendNear([OP.GEAR, P.gearVis(p), p.combat]);
    this.dirty = true;
  }
  sendQuests() { this.emit({ e: 'quests', quests: this.questState() }); this.dirty = true; }
  sendEffects() { this.emit({ e: 'effects', effects: this.effectState() }); }
  sendGround() {
    const items = [...this.ground.values()].map((g) => [g.id, g.item, g.n, g.x, g.y]);
    for (const g of this.theirs.values()) items.push([g.lid, g.item, g.n, g.x, g.y]);
    this.emit({ e: 'ground', items });
  }

  // ---------------------------------------------------------------- quests & scripts
  q(key) { return this.p.quests[key] || 0; }
  setQ(key, stage) {
    const before = this.q(key);
    this.p.quests[key] = stage;
    const name = QUEST[key].name;
    if (before === 0 && stage > 0) { this.msg(`Quest started: ${name}`, 'quest'); this.sfx('queststart'); }
    if (stage === DONE) { this.msg(`Quest complete: ${name}!`, 'quest'); this.sfx('questdone'); this.emit({ e: 'questdone', name }); this.addFx(['lvl', this.me, 'quest', 0]); }
    this.sendQuests();
  }
  scriptApi() {
    const self = this, p = this.p;
    return {
      p,
      q: (k) => self.q(k),
      setQ: (k, st) => self.setQ(k, st),
      has: (id, n = 1) => P.has(p, id, n),
      count: (id) => P.count(p, id),
      take: (id, n = 1) => { const k = P.take(p, id, n); self.sendInv(); return k; },
      give: (id, n = 1) => self.award(id, n),
      hasTool: (kind) => p.inv.some((s) => s && ITEMS[s.id].tool === kind),
      xp: (skill, amt) => self.gainXp(skill, amt),
      msg: (text, kind) => self.msg(text, kind),
      openShop: (key) => self.openShop(key),
      openBank: () => self.openBank(),
      pick: (arr) => arr[self.rnd(arr.length)],
      roll: (c) => self.roll(c),
      cooldown: (key, ticks) => { if ((p.cooldowns[key] || 0) > self.tickNo) return false; p.cooldowns[key] = self.tickNo + ticks; return true; },
      bestStyle: () => ['melee', 'ranged', 'magic'].reduce((a, b) => (p.xp[b] > p.xp[a] ? b : a)),
      questsChanged: () => self.sendQuests(),
      finale: () => { self.sfx('greatbell'); self.emit({ e: 'finale' }); self.sendNear([OP.FX, [['bell']]]); },
    };
  }

  startDialog(gen) {
    this.closeUi();
    this.dialog = { gen, asking: 0 };
    this.stepDialog(undefined);
  }
  stepDialog(value) {
    const d = this.dialog;
    if (!d) return;
    let r;
    try { r = d.gen.next(value); } catch (err) { r = { done: true }; }
    if (r.done) { this.dialog = null; this.emit({ e: 'dialog', d: null }); return; }
    const y = r.value;
    d.asking = 0;
    if (y[0] === 'say') this.emit({ e: 'dialog', d: { who: y[1] === 'me' ? this.p.name : y[1], me: y[1] === 'me', text: y[2] } });
    else if (y[0] === 'note') this.emit({ e: 'dialog', d: { note: true, text: y[1] } });
    else if (y[0] === 'ask') { d.asking = y[1].length; this.emit({ e: 'dialog', d: { options: y[1] } }); }
  }
  endDialog() {
    if (!this.dialog) return;
    try { this.dialog.gen.return(); } catch (err) { /* ignore */ }
    this.dialog = null;
    this.emit({ e: 'dialog', d: null });
  }
  closeUi() {
    if (this.ui) { this.emit({ e: this.ui.t, d: null }); this.ui = null; }
  }

  // Give an item, dropping whatever does not fit at the player's feet.
  award(id, n = 1) {
    const p = this.p;
    const got = P.give(p, id, n);
    if (got < n) {
      this.dropGround(id, n - got, p.x, p.y);
      this.msg(`Your pack is full, so the ${itemName(id).toLowerCase()} is on the ground.`, 'warn');
    }
    this.sendInv();
    return got;
  }

  gainXp(skill, amount) {
    const p = this.p;
    amount = Math.round(amount);
    if (amount <= 0) return;
    const lvl = P.addXp(p, skill, amount);
    this.emit({ e: 'xp', skill, amt: amount, total: p.xp[skill], lvl: lvl || undefined, hp: p.hp, mhp: p.maxHp });
    if (lvl) {
      this.msg(`Congratulations! Your ${SKILL[skill].name} is now level ${lvl}.`, 'quest');
      this.sfx('levelup');
      this.addFx(['lvl', this.me, skill, lvl]);
      if (['melee', 'ranged', 'magic', 'defense', 'hp'].includes(skill)) this.sendNear([OP.GEAR, P.gearVis(p), p.combat]);
    }
    this.dirty = true;
  }

  // ---------------------------------------------------------------- commands from the client
  handle(cmd) {
    const p = this.p;
    if (cmd.c === 'boot') return this.boot(cmd);
    if (!p) return;
    switch (cmd.c) {
      case 'walk': return this.cmdWalk(cmd);
      case 'npc': return this.cmdNpc(cmd.id | 0, cmd.opt) && this.cmdRoute(cmd);
      case 'obj': return this.cmdObj(cmd.id | 0) && this.cmdRoute(cmd);
      case 'veil': return this.setIntent({ t: 'veil', x: cmd.vx | 0, y: cmd.vy | 0 }) && this.cmdRoute(cmd);
      case 'ground': return this.setIntent({ t: 'ground', id: cmd.id | 0 }) && this.cmdRoute(cmd);
      case 'route': return this.cmdRoute(cmd);
      case 'item': return this.cmdItem(cmd.slot | 0, cmd.opt);
      case 'swap': return this.cmdSwap(cmd.a | 0, cmd.b | 0);
      case 'unequip': return this.cmdUnequip(cmd.slot);
      case 'stance': if (['focus', 'balanced', 'guard'].includes(cmd.v)) { p.stance = cmd.v; this.emit({ e: 'stance', v: p.stance }); this.dirty = true; } return;
      case 'dlg': {
        const d = this.dialog;
        if (!d) return;
        if (d.asking) { const c = cmd.choice | 0; if (cmd.choice == null || c < 0 || c >= d.asking) return; return this.stepDialog(c); }
        return this.stepDialog(undefined);
      }
      case 'make': return this.cmdMake(cmd.recipe | 0, Math.max(1, Math.min(99, cmd.qty | 0)));
      case 'shop': return this.cmdShop(cmd.op, cmd.item, Math.max(1, Math.min(999, cmd.qty | 0)));
      case 'bank': return this.cmdBank(cmd);
      case 'close': this.closeUi(); this.endDialog(); return;
      case 'chat': return this.cmdChat(cmd.text);
      case 'emote': return this.cmdEmote(cmd.name);
      case 'net.open': return this.peerOpen(cmd.id);
      case 'net.close': return this.peerClose(cmd.id);
      case 'net.msg': return this.peerPacket(cmd.from, cmd.pkt);
      case 'net.info': this.online = cmd.online | 0; return;
      case 'net.id': return this.rename(cmd.id);
      default: return;
    }
  }

  // Stop whatever the player is doing (but leave them where they stand).
  idle(keepPath = false) {
    const p = this.p;
    p.intent = null;
    this.setAct('', null);
    if (!keepPath) this.stopMoving();
  }
  setIntent(intent) {
    if (this.p.hp <= 0) return false;
    this.endDialog();
    this.closeUi();
    this.p.intent = intent;
    this.setAct('', null);
    return true;
  }
  setAct(act, face) {
    const p = this.p;
    const same = p.act === act && ((!face && !p.face) || (face && p.face && face[0] === p.face[0] && face[1] === p.face[1]));
    if (same) return;
    p.act = act; p.face = face;
    this.sendNear([OP.ACT, act, face ? face[0] : -1, face ? face[1] : -1]);
  }
  setPath(path) {
    const p = this.p;
    p.path = path;
    if (path.length) this.sendNear([OP.MOVE, this.tickNo, p.x, p.y, encodeDirs(p.x, p.y, path)]);
  }
  stopMoving() {
    const p = this.p;
    if (p.path.length) { p.path = []; this.sendNear([OP.POS, p.x, p.y]); }
  }

  // Walk until goal(x,y) holds. Returns true once it does. An errand left
  // standing short of its goal is dropped after a moment.
  approach(goal) {
    const p = this.p, it = p.intent;
    if (goal(p.x, p.y)) { this.stopMoving(); return true; }
    if (p.path.length) { it.stranded = 0; return false; }
    it.stranded = (it.stranded || 0) + 1;
    if (it.stranded > STRANDED_TICKS) {
      this.msg("I can't reach that.", 'warn');
      this.idle();
    }
    return false;
  }

  // The tiles a route covers. A route is a tile to set out from and a
  // string of headings, one step each. Setting out from a tile the player
  // is already walking to lets them finish the walk that far first.
  plot(x, y, dirs) {
    const p = this.p;
    if (typeof dirs !== 'string' || dirs.length > MAX_ROUTE) return null;
    let kept = 0;
    if (x !== p.x || y !== p.y) {
      kept = p.path.findIndex((s) => s[0] === x && s[1] === y) + 1;
      if (!kept) return null;
    }
    const path = p.path.slice(0, kept);
    for (const ch of dirs) {
      const d = ch.charCodeAt(0) - 48;
      if (!(d >= 0 && d < 8)) return null;
      x += DIR_DX[d]; y += DIR_DY[d];
      if (x < 0 || y < 0 || x >= MAP_W || y >= MAP_H) return null;
      path.push([x, y]);
    }
    return path;
  }

  cmdWalk(cmd) {
    const p = this.p;
    if (p.hp <= 0) return;
    const path = this.plot(cmd.x | 0, cmd.y | 0, cmd.dirs);
    if (!path) return;
    this.endDialog(); this.closeUi();
    p.intent = null;
    this.setAct('', null);
    if (path.length) this.setPath(path);
    else this.stopMoving();
  }

  // A route for the errand in hand.
  cmdRoute(cmd) {
    const p = this.p;
    if (p.hp <= 0 || !p.intent || !ERRANDS.has(p.intent.t)) return;
    const path = this.plot(cmd.x | 0, cmd.y | 0, cmd.dirs);
    if (path && path.length) this.setPath(path);
  }

  cmdNpc(id, opt) {
    const n = this.world.npcs[id];
    if (!n) return;
    const def = NPCS[n.type];
    if (opt === 'attack') {
      if (!def.hp) return;
      if (this.rt[id].mode === DEAD) return;
      return this.setIntent({ t: 'npc', id, opt: 'attack' });
    }
    return !!def.talk && this.setIntent({ t: 'npc', id, opt: 'talk' });
  }

  cmdObj(id) {
    const o = this.world.objects[id];
    return !!o && this.setIntent({ t: 'obj', id });
  }

  // ---------------------------------------------------------------- inventory commands
  cmdItem(slot, opt) {
    const p = this.p, s = p.inv[slot];
    if (!s || p.hp <= 0) return;
    const it = ITEMS[s.id];
    if (opt === 'drop') {
      if (it.quest) return this.msg("That's too important to leave lying about.", 'warn');
      p.inv[slot] = null;
      this.dropGround(s.id, s.n, p.x, p.y, true); // dropped on purpose: anyone nearby may take it
      this.sfx('drop');
      return this.sendInv();
    }
    if (it.equip) return this.equip(slot);
    if (it.food) return this.eat(slot);
    if (it.potion) return this.drink(slot);
    if (it.tool === 'knife') return this.openMake('knife');
    if (s.id === 'homeward_bell') return this.ringBell();
    this.msg(it.desc || 'Nothing interesting happens.');
  }

  cmdSwap(a, b) {
    const inv = this.p.inv;
    if (a === b || a < 0 || b < 0 || a >= inv.length || b >= inv.length) return;
    [inv[a], inv[b]] = [inv[b], inv[a]];
    this.sendInv();
  }

  equip(slot) {
    const p = this.p, s = p.inv[slot], it = ITEMS[s.id], e = it.equip;
    const miss = P.meetsReq(p, e.req);
    if (miss) return this.msg(`You need ${SKILL[miss[0]].name} level ${miss[1]} to use that.`, 'warn');
    // work out what comes off
    const off = [];
    if (p.equip[e.slot]) off.push(e.slot);
    if (e.slot === 'weapon' && e.two && p.equip.shield) off.push('shield');
    if (e.slot === 'shield' && p.equip.weapon && ITEMS[p.equip.weapon].equip.two) off.push('weapon');
    if (P.freeSlots(p) + 1 < off.length) return this.msg('You need more room in your pack to swap that.', 'warn');
    p.inv[slot] = null;
    for (const sl of off) { P.give(p, p.equip[sl], 1); p.equip[sl] = null; }
    p.equip[e.slot] = s.id;
    this.sfx('equip');
    this.sendInv(); this.sendEquip();
  }

  cmdUnequip(slot) {
    const p = this.p;
    if (!SLOTS.includes(slot) || !p.equip[slot]) return;
    if (!P.freeSlots(p)) return this.msg('Your pack is full.', 'warn');
    P.give(p, p.equip[slot], 1);
    p.equip[slot] = null;
    this.sfx('equip');
    this.sendInv(); this.sendEquip();
  }

  eat(slot) {
    const p = this.p, s = p.inv[slot], it = ITEMS[s.id];
    if (this.tickNo < p.eatAt) return;
    p.eatAt = this.tickNo + 4;
    p.attackAt = Math.max(p.attackAt, this.tickNo + 3);
    p.inv[slot] = null;
    const before = p.hp;
    p.hp = Math.min(p.maxHp, p.hp + it.food.heal);
    this.msg(`You ${it.food.drink ? 'drink' : 'eat'} the ${it.name.toLowerCase()}.${p.hp > before ? ' It heals some health.' : ''}`);
    if (it.food.warm) this.applyEffect('warm', 0, it.food.warm);
    this.sfx(it.food.drink ? 'drink' : 'eat');
    this.addFx(['emote', this.me, 'eat']);
    this.sendInv();
    this.sendNear([OP.HP, p.hp, p.maxHp]);
  }

  drink(slot) {
    const p = this.p, s = p.inv[slot], it = ITEMS[s.id];
    if (this.tickNo < p.eatAt) return;
    p.eatAt = this.tickNo + 4;
    p.attackAt = Math.max(p.attackAt, this.tickNo + 3);
    p.inv[slot] = null;
    const [kind, mag, dur] = it.potion.effect;
    this.applyEffect(kind, mag, dur);
    this.msg(`You drink the ${it.name.toLowerCase()}. ${it.desc}`);
    this.sfx('drink');
    this.addFx(['emote', this.me, 'eat']);
    this.sendInv();
  }

  applyEffect(kind, mag, dur) {
    this.p.effects[kind] = { until: this.tickNo + dur, mag };
    if (kind === 'warm') { this.sfx('warm'); this.msg('A cosy warmth spreads through you.', 'game'); }
    this.sendEffects();
    this.dirty = true;
  }

  ringBell() {
    const p = this.p;
    if (p.combatNpc >= 0) return this.msg("You can't concentrate on the bell while something is trying to eat you.", 'warn');
    if (this.tickNo < p.bellAt) return this.msg(`The bell is still humming from last time. (${Math.ceil(((p.bellAt - this.tickNo) * TICK_MS) / 1000)}s)`, 'warn');
    this.setIntent({ t: 'bell', at: this.tickNo + 6 });
    this.stopMoving();
    this.setAct('cast', null);
    this.sfx('bell');
    this.msg('You ring the Homeward bell...');
  }

  // Loot is private to the player it dropped for. Things a player drops
  // on purpose are public: neighbours see them and can ask to take them.
  dropGround(item, n, x, y, pub = false) {
    const id = this.groundSeq++;
    const g = { id, item, n, x, y, until: this.tickNo + GROUND_TICKS, pub };
    this.ground.set(id, g);
    if (pub) this.sendNear([OP.DROP, id, item, n, x, y, g.until]);
    this.sendGround();
  }
  removeGround(id) {
    const g = this.ground.get(id);
    if (!g) return;
    this.ground.delete(id);
    if (g.pub) this.sendNear([OP.UNDROP, id]);
  }

  // ---------------------------------------------------------------- stations, shops, bank
  openMake(station, objId = -1) {
    const p = this.p;
    this.endDialog();
    this.ui = { t: 'make', station, objId };
    const recipes = recipesFor(station).map((r) => {
      let can = 999;
      for (const [id, n] of r.in) can = Math.min(can, Math.floor(P.count(p, id) / n));
      return { id: r.id, out: r.out[0], n: r.out[1], lvl: r.lvl, skill: r.skill, ins: r.in, group: r.group, ok: !r.skill || p.lv[r.skill] >= r.lvl, can };
    });
    this.emit({ e: 'make', d: { station, title: STATION_TITLES[station], recipes } });
  }

  cmdMake(recipeId, qty) {
    const p = this.p, r = RECIPES[recipeId];
    if (!r || !this.ui || this.ui.t !== 'make' || this.ui.station !== r.station) return;
    if (r.skill && p.lv[r.skill] < r.lvl) return this.msg(`You need ${SKILL[r.skill].name} level ${r.lvl} to make that.`, 'warn');
    const objId = this.ui.objId;
    this.closeUi();
    p.intent = { t: 'craft', recipe: recipeId, left: qty, at: this.tickNo + 2, objId };
    const o = this.world.objects[objId];
    this.setAct(STATION_FX[r.station][0], o ? [o.x, o.y] : null);
  }

  craftTick() {
    const p = this.p, it = p.intent, r = RECIPES[it.recipe];
    if (this.tickNo < it.at) return;
    for (const [id, n] of r.in) {
      if (!P.has(p, id, n)) { if (it.made) this.msg('You have run out of materials.'); else this.msg(`You need ${r.in.map(([i, k]) => `${k} ${itemName(i).toLowerCase()}`).join(', ')}.`, 'warn'); return this.idle(); }
    }
    for (const [id, n] of r.in) P.take(p, id, n);
    let out = r.out[0], xp = r.xp;
    if (r.burn && r.skill) {
      const chance = Math.max(0, Math.min(0.5, (r.burn - p.lv[r.skill]) * 0.035));
      if (this.roll(chance)) { out = r.burnt; xp = 0; this.msg(out ? `You accidentally burn the ${itemName(r.out[0]).toLowerCase()}.` : 'You burn them to a crisp.'); this.sfx('burn'); }
    }
    if (out) {
      if (!P.canHold(p, out, r.out[1])) { this.dropGround(out, r.out[1], p.x, p.y); this.msg('Your pack is full.', 'warn'); it.left = 1; }
      else P.give(p, out, r.out[1]);
      if (xp) { this.msg(`You make ${/^[aeiou]/i.test(itemName(out)) ? 'an' : 'a'} ${itemName(out).toLowerCase()}.`); this.sfx(STATION_FX[r.station][1]); }
    }
    this.sendInv();
    if (xp && r.skill) this.gainXp(r.skill, xp);
    it.made = (it.made || 0) + 1;
    it.left--;
    it.at = this.tickNo + r.ticks;
    if (it.left <= 0) this.idle();
  }

  openShop(key) {
    const shop = SHOPS[key];
    if (!shop) return;
    this.ui = { t: 'shop', key };
    this.emit({ e: 'shop', d: { key, name: shop.name, stock: shop.stock, rate: SELL_RATE } });
  }

  cmdShop(op, item, qty) {
    const p = this.p;
    if (!this.ui || this.ui.t !== 'shop' || !ITEMS[item]) return;
    const shop = SHOPS[this.ui.key];
    if (op === 'buy') {
      const entry = shop.stock.find((s) => s[0] === item);
      if (!entry) return;
      const afford = Math.floor(P.count(p, 'coins') / entry[1]);
      const room = ITEMS[item].stack ? (P.canHold(p, item) ? qty : 0) : P.freeSlots(p);
      const n = Math.min(qty, afford, room);
      if (n <= 0) return this.msg(afford <= 0 ? "You can't afford that." : 'Your pack is full.', 'warn');
      P.take(p, 'coins', n * entry[1]);
      P.give(p, item, n);
      this.sfx('coins');
    } else if (op === 'sell') {
      const it = ITEMS[item];
      if (it.quest || item === 'coins' || !it.value) return this.msg("The shopkeeper doesn't want that.", 'warn');
      const n = Math.min(qty, P.count(p, item));
      if (n <= 0) return;
      const price = Math.max(1, Math.floor(it.value * SELL_RATE));
      P.take(p, item, n);
      P.give(p, 'coins', n * price);
      this.sfx('coins');
    }
    this.sendInv();
  }

  openBank() {
    this.ui = { t: 'bank' };
    this.sendBank();
    this.sfx('bank');
  }
  sendBank() { this.emit({ e: 'bank', d: { items: this.p.bank.map((s) => [s.id, s.n]) } }); this.dirty = true; }

  cmdBank(cmd) {
    const p = this.p;
    if (!this.ui || this.ui.t !== 'bank') return;
    const qty = Math.max(1, cmd.qty | 0);
    if (cmd.op === 'dep') {
      const s = p.inv[cmd.slot | 0];
      if (!s) return;
      const n = Math.min(qty, P.count(p, s.id));
      if (!P.bankAdd(p, s.id, n)) return this.msg('The Depot has no more shelves.', 'warn');
      P.take(p, s.id, n);
    } else if (cmd.op === 'depall') {
      for (let i = 0; i < p.inv.length; i++) {
        const s = p.inv[i];
        if (!s || s.id === 'homeward_bell') continue;
        if (P.bankAdd(p, s.id, s.n)) p.inv[i] = null;
      }
    } else if (cmd.op === 'wd') {
      const it = ITEMS[cmd.item];
      const entry = p.bank.find((s) => s.id === cmd.item);
      if (!it || !entry) return;
      let n = Math.min(qty, entry.n);
      if (!it.stack) n = Math.min(n, P.freeSlots(p));
      else if (!P.canHold(p, cmd.item)) n = 0;
      if (n <= 0) return this.msg('Your pack is full.', 'warn');
      P.bankTake(p, cmd.item, n);
      P.give(p, cmd.item, n);
    }
    this.sendInv(); this.sendBank();
  }

  // ---------------------------------------------------------------- chat
  cmdChat(text) {
    const p = this.p;
    text = String(text || '').replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, MAX_CHAT);
    if (!text) return;
    this.emit({ e: 'chat', id: p.id, name: p.name, text });
    this.addFx(['say', this.me, text], false);
    this.sendNear([OP.CHAT, text]);
  }

  cmdEmote(name) {
    if (name !== 'wave') return;
    const p = this.p;
    this.addFx(['emote', this.me, 'wave']);
    // Santa is a polite man.
    const santa = this.world.npcs.find((n) => n.type === 'santa');
    if (santa && tileDist(p.x, p.y, santa.x, santa.y) <= 16 && (this.q('silent_night') >= 3 || this.roll(0.25))) {
      this.addFx(['emote', 'n:' + santa.id, 'wave']);
      this.msg('Santa waves back.', 'lore');
      this.sfx('santa');
    }
  }

  // Visual events. Everything queued here goes to our own client with the
  // next tick and, unless told otherwise, to nearby peers as well.
  addFx(fx, share = true) {
    this.fx.push(fx);
    if (share) (this.fxOut ||= []).push(fx);
  }

  // ---------------------------------------------------------------- the tick
  tick(n) {
    this.tickNo = n;
    const p = this.p;
    p.played++;

    this.tickEffects();
    this.tickWorld();
    if (p.hp > 0) {
      this.tickMove();
      this.tickIntent();
    }
    this.tickCombat();
    this.tickCravings();
    this.tickPeers();

    if (this.fxOut && this.fxOut.length) { this.sendNear([OP.FX, this.fxOut]); this.fxOut = []; }
    this.emit({ e: 'tick', t: n, me: this.selfState(), npcs: this.visibleNpcs(), players: this.visiblePlayers(), fx: this.fx, online: this.online });
    this.fx = [];

    if (this.dirty && n % SAVE_EVERY === 0) { this.dirty = false; this.emit({ e: 'save', blob: P.saveBlob(p, n) }); }
  }

  tickEffects() {
    const p = this.p, t = this.tickNo;
    let changed = false;
    for (const k of Object.keys(p.effects)) {
      if (p.effects[k].until <= t) { delete p.effects[k]; changed = true; if (k === 'warm') this.msg('The warmth fades. You feel the cold creeping back.', 'warn'); }
    }
    if (changed) this.sendEffects();
    if (p.hp <= 0) return;
    // natural healing
    if (t % (p.combatNpc >= 0 ? 60 : 30) === 0 && p.hp < p.maxHp) this.heal(1);
    if (p.effects.regen && t % 6 === 0 && p.hp < p.maxHp) this.heal(1);
    // the cold
    const area = this.world.areaAt(p.x, p.y);
    if (area.cold && !p.effects.warm && t % 10 === 0) {
      const dmg = area.key === 'hollow' ? 2 : 1;
      if (!p.coldWarned || t - p.coldWarned > 100) { this.msg('The cold bites into you! You need something warming: cocoa, tea or a tonic.', 'warn'); p.coldWarned = t; }
      this.sfx('frostbite');
      this.hurt(dmg, null);
    }
  }

  heal(n) {
    const p = this.p;
    p.hp = Math.min(p.maxHp, p.hp + n);
    this.sendNear([OP.HP, p.hp, p.maxHp]);
  }

  tickWorld() {
    const t = this.tickNo;
    for (const [id, until] of this.depleted) {
      if (until <= t) { this.depleted.delete(id); this.emit({ e: 'res', id, gone: false }); }
    }
    let changed = false;
    for (const [id, g] of this.ground) if (g.until <= t) { this.removeGround(id); changed = true; }
    for (const [key, g] of this.theirs) if (g.until <= t) { this.theirs.delete(key); changed = true; }
    if (changed) this.sendGround();
  }

  tickMove() {
    const p = this.p;
    if (!p.path.length) return;
    const [x, y] = p.path.shift();
    p.x = x; p.y = y;
    const cx = Math.floor(x / CHUNK), cy = Math.floor(y / CHUNK);
    if (cx !== p.cx || cy !== p.cy) { p.cx = cx; p.cy = cy; this.chunkChanged(); }
    this.checkArea();
    this.dirty = true;
  }

  checkArea() {
    const p = this.p, a = this.world.area[p.y * this.world.w + p.x];
    if (a === this.area) return;
    this.area = a;
    const def = this.world.areaAt(p.x, p.y);
    this.emit({ e: 'area', key: def.key, name: def.name, amb: def.amb, cold: !!def.cold });
  }

  tickIntent() {
    const p = this.p, it = p.intent;
    if (!it) return;
    switch (it.t) {
      case 'npc': return it.opt === 'attack' ? this.attackTick(it) : this.talkTick(it);
      case 'obj': return this.objTick(it);
      case 'ground': return this.groundTick(it);
      case 'veil': return this.veilTick(it);
      case 'craft': return this.craftTick();
      case 'bell':
        if (this.tickNo >= it.at) {
          p.bellAt = this.tickNo + 400;
          this.teleport(SPAWN.x, SPAWN.y);
          this.msg('The hearth calls you home.', 'lore');
          this.idle();
        }
        return;
      default: p.intent = null;
    }
  }

  teleport(x, y) {
    this.addFx(['tele', this.me, x, y]);
    this.sfx('teleport');
    this.placeAt(x, y);
  }

  // Shove the player up to `tiles` tiles along (dx, dy).
  knockback(dx, dy, tiles) {
    const p = this.p;
    dx = Math.sign(dx); dy = Math.sign(dy);
    if (p.hp <= 0 || (!dx && !dy)) return false;
    for (let step = tiles; step >= 1; step--) {
      const x = p.x + dx * step, y = p.y + dy * step;
      if (this.world.blocked(x, y)) continue;
      this.placeAt(x, y);
      return true;
    }
    return false;
  }

  placeAt(x, y) {
    const p = this.p;
    p.path = [];
    p.x = x; p.y = y;
    const cx = Math.floor(x / CHUNK), cy = Math.floor(y / CHUNK);
    if (cx !== p.cx || cy !== p.cy) { p.cx = cx; p.cy = cy; this.chunkChanged(); }
    this.sendNear([OP.POS, x, y]);
    this.checkArea();
    this.dirty = true;
  }

  talkTick(it) {
    const n = this.world.npcs[it.id], def = NPCS[n.type];
    const [nx, ny] = this.npcPos(n);
    if (!this.approach(adjacentTo(nx, ny), nx, ny)) return;
    this.p.intent = null;
    this.setAct('', [nx, ny]);
    const script = TALK[def.talk];
    if (script) this.startDialog(script(this.scriptApi(), n));
  }

  groundTick(it) {
    const p = this.p;
    if (it.id < 0) { // something another player put down: ask them for it
      const g = [...this.theirs.values()].find((x) => x.lid === it.id);
      if (!g) return this.idle(true);
      if (!this.approach(atTile(g.x, g.y), g.x, g.y)) return;
      if (!P.canHold(p, g.item, 1)) { this.msg('Your pack is full.', 'warn'); return this.idle(); }
      g.asked = this.tickNo;
      this.sendTo(g.owner, [OP.TAKE, g.gid]);
      return this.idle();
    }
    const g = this.ground.get(it.id);
    if (!g) return this.idle(true);
    if (!this.approach(atTile(g.x, g.y), g.x, g.y)) return;
    if (!P.canHold(p, g.item, 1)) { this.msg('Your pack is full.', 'warn'); return this.idle(); }
    const got = P.give(p, g.item, g.n);
    g.n -= got;
    if (g.n <= 0) this.removeGround(g.id);
    this.sfx(g.item === 'coins' ? 'coins' : 'pickup');
    this.sendInv(); this.sendGround();
    this.idle();
  }

  veilTick(it) {
    const p = this.p;
    if (!isVeil(this.world, it.x, it.y)) return this.idle();
    // the Veil is two tiles deep, so "next to it" means within reach of either row
    if (!this.approach((x, y) => Math.max(Math.abs(x - it.x), Math.abs(y - it.y)) <= 2, it.x, it.y)) return;
    this.setAct('', [it.x, it.y]);
    p.intent = null;
    this.sfx('veil');
    this.addFx(['veil', it.x, it.y]);
    this.msg(VEIL_LINES[this.rnd(VEIL_LINES.length)], 'lore');
  }

  objTick(it) {
    const p = this.p, o = this.world.objects[it.id];
    if (!this.approach(besideRect(o.x, o.y, o.w, o.h), o.x, o.y)) return;
    const face = [o.x + (o.w - 1) / 2, o.y + (o.h - 1) / 2];
    if (o.res) return this.gatherTick(it, o, face);
    p.intent = null;
    this.setAct('', face);
    const use = OBJECTS[o.type].use;
    if (use.startsWith('make:')) return this.openMake(use.slice(5), o.id);
    switch (use) {
      case 'bank': return this.openBank();
      case 'sign': return this.msg(`The sign reads: "${o.text}"`, 'lore');
      case 'great_tree': return this.startDialog(greatTree(this.scriptApi()));
      case 'telescope': return this.startDialog(telescope(this.scriptApi()));
      case 'flag': {
        const santa = this.world.npcs.find((n) => n.type === 'santa');
        this.addFx(['flag', o.x, o.y]);
        if (santa) this.addFx(['emote', 'n:' + santa.id, 'wave']);
        this.sfx('levelup'); this.sfx('santa');
        this.emit({ e: 'flag' });
        this.msg('You haul on the halyard, and the great banner comes down the Pole and into your arms.', 'lore');
        return this.msg(`Stitched along the hem: ${this.io.flag()}`, 'quest');
      }
      case 'well':
        if (P.take(p, 'coins', 1)) { this.sendInv(); this.sfx('coins'); this.msg(WELL_LINES[this.rnd(WELL_LINES.length)], 'lore'); }
        else this.msg('You have no coin to wish on.', 'warn');
        return;
      case 'toy_door':
        if (!P.has(p, 'toyworks_key')) return this.msg('The door is locked. The keyhole is shaped like a gear.', 'warn');
        this.sfx('door');
        this.msg('The key turns with a clatter of gears.');
        return this.teleport(o.x, p.y > o.y ? o.y - 2 : o.y + 1);
      case 'hollow_gate':
        if (this.q('silent_night') < 2) return this.msg('The gate is shut fast, and so cold it burns to touch. Warden Rime keeps it.', 'warn');
        this.sfx('door');
        this.msg(p.y > o.y ? "You slip through the gate into Krampus' Hollow." : 'You slip back through the gate onto the glacier.', 'lore');
        return this.teleport(o.x + 1, p.y > o.y ? o.y - 2 : o.y + 2);
      default: return this.msg(OBJECTS[o.type].examine, 'lore');
    }
  }

  gatherTick(it, o, face) {
    const p = this.p, def = RESOURCES[o.type];
    if (!it.begun) {
      if (this.depleted.has(o.id)) { this.msg(def.skill === 'woodcutting' ? 'There is only a stump left. Give it a little while.' : 'There is nothing left here just now.', 'warn'); return this.idle(); }
      if (p.lv[def.skill] < def.lvl) { this.msg(`You need ${SKILL[def.skill].name} level ${def.lvl} to do that.`, 'warn'); return this.idle(); }
      if (def.tool && P.bestTool(p, def.tool) < 0) {
        this.msg({ hatchet: 'You need a hatchet to chop trees. Bauble sells them in the village.', pickaxe: 'You need a pickaxe to mine. Bauble sells them in the village.', rod: 'You need a fishing rod. Old Finn at the bay has them.' }[def.tool], 'warn');
        return this.idle();
      }
      if (!P.canHold(p, def.item)) { this.msg('Your pack is full.', 'warn'); return this.idle(); }
      it.begun = true;
      p.gatherAt = this.tickNo + GATHER_TICKS;
      this.setAct({ woodcutting: 'chop', mining: 'mine', fishing: 'fish', foraging: 'forage' }[def.skill], face);
      this.msg({ woodcutting: 'You swing your hatchet at the tree.', mining: 'You swing your pickaxe at the rock.', fishing: 'You cast your line.', foraging: 'You search carefully.' }[def.skill]);
      if (def.skill === 'fishing') this.sfx('cast');
      return;
    }
    if (this.depleted.has(o.id)) return this.idle();
    if (this.tickNo < p.gatherAt) return;
    p.gatherAt = this.tickNo + GATHER_TICKS;
    this.sfx({ woodcutting: 'chop', mining: 'mine', fishing: '', foraging: 'pick' }[def.skill]);
    const tier = def.tool ? Math.max(0, P.bestTool(p, def.tool)) : 0;
    let chance = 0.3 + (p.lv[def.skill] - def.lvl) * 0.012 + tier * 0.05;
    if (p.effects.gather) chance += 0.15;
    if (def.skill === 'fishing' && P.hasPerk(p, 'fishing')) chance += 0.1;
    if (!this.roll(Math.max(0.1, Math.min(0.9, chance)))) return;
    P.give(p, def.item, 1);
    this.sendInv();
    this.msg(`You get ${{ woodcutting: 'some', mining: 'some', fishing: 'a', foraging: 'some' }[def.skill]} ${itemName(def.item).toLowerCase()}.`);
    if (def.skill === 'fishing') this.sfx('catch');
    this.gainXp(def.skill, def.xp);
    if (def.deplete && this.roll(def.deplete)) {
      const until = this.tickNo + def.respawn + this.rnd(Math.ceil(def.respawn / 3));
      this.depleted.set(o.id, until);
      this.emit({ e: 'res', id: o.id, gone: true });
      this.sendNear([OP.RES, o.id, until]);
      if (def.skill === 'woodcutting') { this.sfx('treefall'); this.msg('The tree comes down.'); }
      else if (def.skill === 'mining') { this.sfx('rockbreak'); this.msg('The rock is mined out.'); }
      return this.idle();
    }
    if (!P.canHold(p, def.item)) { this.msg('Your pack is full.', 'warn'); return this.idle(); }
  }

  // ---------------------------------------------------------------- what the client can see
  npcPos(n) {
    const rt = this.rt[n.id];
    if (rt.mode === MINE || rt.mode === THEIRS) return [rt.x, rt.y];
    return this.cravingAt(n) || routePos(this.world, this.routes, n, this.tickNo);
  }

  visibleNpcs() {
    const p = this.p, out = [];
    for (const n of this.world.npcs) {
      const rt = this.rt[n.id];
      if (rt.mode === DEAD) continue;
      const [x, y] = this.npcPos(n);
      if (Math.abs(x - p.x) > VIEW_TILES || Math.abs(y - p.y) > VIEW_TILES) continue;
      const def = NPCS[n.type], fighting = rt.mode === MINE || rt.mode === THEIRS;
      out.push([n.id, x, y, fighting ? rt.hp : def.hp || 0, def.hp || 0, fighting ? 1 : 0]);
    }
    return out;
  }
}

Object.assign(GameServer.prototype, combatMethods, peerMethods);
