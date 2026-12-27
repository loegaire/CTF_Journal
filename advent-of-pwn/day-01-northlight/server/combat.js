// Combat, and the NPCs this player's server is responsible for.
//
// An idle NPC needs no simulation at all: it follows its route (see
// shared/world/routes.js). The moment a player engages one, that player's
// server takes it over ("claims" it), simulates the fight, and tells the
// neighbours where it is and how hurt. Anyone nearby may join in: their
// hits are sent to the owning server, which applies them.
//
// Some NPCs have a favourite treat, and this server also looks after
// those: see "treats" below.

import { tileDist, VIEW_TILES } from '../shared/constants.js';
import { routePos } from '../shared/world/routes.js';
import { findPath, adjacentTo, withinRange, lineOfSight, atTile, canStep } from '../shared/world/pathfind.js';
import { ITEMS } from '../shared/data/items.js';
import { NPCS, TRIANGLE } from '../shared/data/npcs.js';
import { OP, DIR_DX, DIR_DY } from '../shared/protocol.js';
import { SPAWN } from '../shared/constants.js';
import * as P from './player.js';
import { onKill } from './content.js';

export const IDLE = 0, MINE = 1, THEIRS = 2, DEAD = 3;

const triangle = (att, def) => (TRIANGLE[att] === def ? 1.2 : TRIANGLE[def] === att ? 0.85 : 1);
const hitChance = (att, def) => (att > def ? 1 - (def + 2) / (2 * (att + 1)) : att / (2 * (def + 1)));
// treats
const SNIFF = 10;           // tiles: how far off a treat catches the nose
const FED_TICKS = 33;       // after one it goes on looking for about ten seconds
const REST_TICKS = 50;      // then stands about for fifteen to twenty
const WINDUP_TICKS = 3;
const CHARGE_TICKS = 5;     // at two tiles a tick
const CHARGE_RANGE = 6;
const SHOVE = 3;
const heading = ([dx, dy]) => DIR_DX.findIndex((x, i) => x === dx && DIR_DY[i] === dy);

const NPC_PROJECTILE = { coal_imp: ['ember', '#ff7a2a'], toy_soldier: ['cork', '#c8a040'], krampling: ['coal', '#2b2b30'], frost_wisp: ['bolt', '#b9f2ff'] };

export const combatMethods = {
  // ---------------------------------------------------------------- the player attacks
  attackTick(it) {
    const p = this.p, n = this.world.npcs[it.id], def = NPCS[n.type], rt = this.rt[n.id];
    if (rt.mode === DEAD) return this.idle(true);
    const [nx, ny] = this.npcPos(n);
    const w = P.weaponOf(p);
    const goal = w.range > 1 ? withinRange(this.world, nx, ny, w.range) : adjacentTo(nx, ny);
    if (!this.approach(goal, nx, ny)) return;
    this.setAct('', [nx, ny]);
    if (rt.mode === IDLE) this.claim(n);
    if (this.tickNo < p.attackAt) return;
    p.attackAt = this.tickNo + w.speed;

    const b = P.bonuses(p), style = b.style;
    const lvl = P.boosted(p, style, this.tickNo);
    const tri = triangle(style, def.style);
    const attRoll = (lvl + 8) * (b.acc + 64) * tri;
    const defRoll = (def.def + 8) * ((def.defBonus || 0) + 64);
    let maxHit = Math.floor(1.3 + ((lvl + 8) * (b.pow + 64)) / 640);
    if (tri > 1) maxHit = Math.ceil(maxHit * 1.1);
    let dmg = this.roll(hitChance(attRoll, defRoll)) ? 1 + this.rnd(maxHit) : 0;
    dmg = Math.min(dmg, rt.hp);

    const ref = 'n:' + n.id;
    let delay = 0;
    this.addFx(['atk', this.me, style, ref]);
    if (style !== 'melee') {
      const wi = ITEMS[p.equip.weapon];
      delay = 90 * tileDist(p.x, p.y, nx, ny);
      this.addFx(['proj', this.me, ref, style === 'ranged' ? 'arrow' : 'bolt', (wi && wi.vis && wi.vis[2]) || '#cfe6ff']);
      this.sfx(style === 'ranged' ? 'bow' : 'spell');
    } else {
      this.sfx(dmg ? 'hit' : 'miss');
    }
    this.addFx(['hit', ref, dmg, delay]);

    if (dmg > 0) {
      const base = dmg * 4;
      if (p.stance === 'focus') this.gainXp(style, base);
      else if (p.stance === 'balanced') { this.gainXp(style, base / 2); this.gainXp('defense', base / 2); }
      else this.gainXp('defense', base);
      this.gainXp('hp', dmg * 1.33);
    }
    if (rt.mode === MINE) this.damageNpc(n, dmg);
    else if (rt.mode === THEIRS) {
      p.assist.add(n.id);
      rt.hp = Math.max(1, rt.hp - dmg);
      if (dmg > 0) this.sendTo(rt.owner, [OP.NPC_HIT, n.id, dmg]);
    }
  },

  claim(n) {
    const p = this.p, rt = this.rt[n.id], def = NPCS[n.type];
    if (p.combatNpc >= 0 && p.combatNpc !== n.id) this.freeNpc(p.combatNpc);
    const [x, y] = routePos(this.world, this.routes, n, this.tickNo);
    rt.mode = MINE; rt.x = x; rt.y = y; rt.hp = def.hp; rt.owner = null;
    rt.claimTick = this.tickNo; rt.attackAt = this.tickNo + 2; rt.stuck = 0;
    p.combatNpc = n.id;
    this.sendNpc(n.id);
  },

  sendNpc(id) {
    const rt = this.rt[id];
    rt.sent = this.tickNo;
    this.sendNear([OP.NPC, id, rt.x, rt.y, rt.hp, rt.claimTick]);
  },

  freeNpc(id) {
    const rt = this.rt[id];
    if (rt.mode === MINE) { rt.mode = IDLE; this.sendNear([OP.NPC_FREE, id]); }
    if (this.p.combatNpc === id) this.p.combatNpc = -1;
  },

  damageNpc(n, dmg) {
    const rt = this.rt[n.id];
    if (rt.mode !== MINE) return;
    rt.hp -= dmg;
    if (rt.hp <= 0) this.killNpc(n);
    else if (dmg > 0) this.sendNpc(n.id);
  },

  killNpc(n) {
    const p = this.p, rt = this.rt[n.id], def = NPCS[n.type];
    this.addFx(['die', 'n:' + n.id]);
    rt.mode = DEAD;
    rt.respawnAt = this.tickNo + def.respawn;
    this.sendNear([OP.NPC_DEAD, n.id, rt.respawnAt]);
    if (p.combatNpc === n.id) p.combatNpc = -1;
    this.lootFor(n, rt.x, rt.y);
    this.sfx('npcdie');
    if (p.intent && p.intent.t === 'npc' && p.intent.id === n.id) this.idle(true);
  },

  // Loot is personal: everyone who helped rolls their own.
  lootFor(n, x, y) {
    const p = this.p, def = NPCS[n.type];
    p.kills++;
    if (this.world.blocked(x, y)) { x = p.x; y = p.y; }
    for (const [item, lo, hi, chance] of def.drops || []) {
      if (this.roll(chance)) this.dropGround(item, lo + this.rnd(hi - lo + 1), x, y);
    }
    for (const [item, qty] of onKill(this.scriptApi(), n.type)) {
      this.dropGround(item, qty, x, y);
      this.msg(`The ${def.name} drops ${ITEMS[item].name}!`, 'quest');
    }
    this.dirty = true;
  },

  // ---------------------------------------------------------------- NPCs attack the player
  tickCombat() {
    const p = this.p, t = this.tickNo;
    for (const rt of this.rt) {
      if (rt.mode === DEAD && rt.respawnAt <= t) rt.mode = IDLE;
      else if (rt.mode === THEIRS && t - rt.seen > 40) rt.mode = IDLE;
    }
    if (p.hp <= 0) {
      if (t >= p.respawnAt) this.respawn();
      return;
    }
    if (p.combatNpc >= 0) this.npcTick(this.world.npcs[p.combatNpc]);
    else if (t % 2 === 0) this.aggroScan();
  },

  npcTick(n) {
    const p = this.p, t = this.tickNo, rt = this.rt[n.id], def = NPCS[n.type];
    if (rt.mode !== MINE) { p.combatNpc = -1; return; }
    const d = tileDist(rt.x, rt.y, p.x, p.y);
    if (d > 15 || tileDist(rt.x, rt.y, n.x, n.y) > 14 + (n.wander || 0)) return this.loseInterest(n);
    const inRange = def.range > 1 ? d <= def.range && lineOfSight(this.world, rt.x, rt.y, p.x, p.y) : d <= 1;
    if (inRange) {
      rt.stuck = 0;
      if (t >= rt.attackAt) { rt.attackAt = t + def.speed; this.npcAttack(n); }
    } else {
      const goal = def.range > 1 ? withinRange(this.world, p.x, p.y, def.range) : adjacentTo(p.x, p.y);
      const path = findPath(this.world, rt.x, rt.y, goal, { max: 2500 });
      if (path && path.length) { rt.x = path[0][0]; rt.y = path[0][1]; rt.stuck = 0; this.sendNpc(n.id); }
      else if (++rt.stuck > 16) return this.loseInterest(n);
    }
    if (t - rt.sent >= 10) this.sendNpc(n.id);
  },

  loseInterest(n) {
    const p = this.p;
    this.freeNpc(n.id);
    if (p.intent && p.intent.t === 'npc' && p.intent.id === n.id) { this.idle(); this.msg(`The ${NPCS[n.type].name} loses interest.`); }
  },

  npcAttack(n) {
    const p = this.p, rt = this.rt[n.id], def = NPCS[n.type], ref = 'n:' + n.id;
    const b = P.bonuses(p);
    const tri = triangle(def.style, b.style);
    const attRoll = (def.att + 8) * 64 * tri;
    const defRoll = (P.boosted(p, 'defense', this.tickNo) + 8) * (b.def + 64);
    const dmg = this.roll(hitChance(attRoll, defRoll)) ? 1 + this.rnd(def.maxHit) : 0;
    let delay = 0;
    this.addFx(['atk', ref, def.style, this.me]);
    const proj = NPC_PROJECTILE[n.type];
    if (def.range > 1 && proj) {
      delay = 90 * tileDist(p.x, p.y, rt.x, rt.y);
      this.addFx(['proj', ref, this.me, proj[0], proj[1]]);
    }
    this.addFx(['hit', this.me, dmg, delay]);
    if (dmg > 0) this.hurt(dmg, n);
    else this.sfx('block');
    // fight back unless busy with something else
    if (p.hp > 0 && !p.intent && !this.dialog && !this.ui && !p.path.length) p.intent = { t: 'npc', id: n.id, opt: 'attack' };
  },

  aggroScan() {
    const p = this.p;
    for (const n of this.world.npcs) {
      const def = NPCS[n.type];
      if (!def.aggro || this.rt[n.id].mode !== IDLE) continue;
      if (p.combat > def.lvl * 2) continue; // not worth its while
      const [x, y] = routePos(this.world, this.routes, n, this.tickNo);
      if (tileDist(x, y, p.x, p.y) > def.aggro || !lineOfSight(this.world, x, y, p.x, p.y)) continue;
      this.claim(n);
      return;
    }
  },

  hurt(dmg, n) {
    const p = this.p;
    if (p.hp <= 0) return;
    p.hp = Math.max(0, p.hp - dmg);
    if (!n) this.addFx(['hit', this.me, dmg, 0]);
    this.sfx('hurt');
    this.sendNear([OP.HP, p.hp, p.maxHp]);
    this.dirty = true;
    if (p.hp <= 0) this.die(n);
  },

  die(n) {
    const p = this.p;
    this.endDialog(); this.closeUi();
    p.intent = null;
    this.setAct('', null);
    this.stopMoving();
    if (p.combatNpc >= 0) this.freeNpc(p.combatNpc);
    p.assist.clear();
    p.respawnAt = this.tickNo + 9;
    this.addFx(['die', this.me]);
    this.sfx('death');
    this.msg(n ? `Oh dear. The ${NPCS[n.type].name} has got the better of you.` : 'Oh dear. The cold has got the better of you.', 'warn');
    this.emit({ e: 'death' });
  },

  respawn() {
    const p = this.p;
    p.hp = p.maxHp;
    p.effects = {};
    this.sendEffects();
    this.teleport(SPAWN.x, SPAWN.y);
    this.sendNear([OP.HP, p.hp, p.maxHp]);
    this.addFx(['up', this.me]);
    this.msg('You wake beside the hearth under the Great Tree. Someone has tucked a blanket round you.', 'lore');
    this.emit({ e: 'respawn' });
  },

  // ---------------------------------------------------------------- treats
  // An NPC with a favourite treat (`treat` on its placement) keeps to its
  // round until one turns up within sniffing distance, then follows a trail
  // of them for as long as it lasts. Once it has had one it wants another,
  // and if there is none to be found but the elf who has been feeding it is
  // close by with more on them, it comes and gets them. When the treats run
  // out it stands about for a while, then wanders home. Every player has
  // their own, so only treats on this server's own ground count.
  initCravings() {
    this.cravings = new Map();
    for (const n of this.world.npcs) {
      if (n.treat) this.cravings.set(n.id, { id: n.id, treat: n.treat, mode: 'roam', x: n.x, y: n.y, path: [], target: 0, fedUntil: 0, restUntil: 0, dir: null, left: 0 });
    }
  },

  // Where an NPC is while a craving has taken it off its round; null while
  // it keeps to it.
  cravingAt(n) {
    const c = this.cravings.get(n.id);
    return c && c.mode !== 'roam' ? [c.x, c.y] : null;
  },

  tickCravings() {
    for (const c of this.cravings.values()) this.tickCraving(c, this.world.npcs[c.id]);
  },

  tickCraving(c, n) {
    const t = this.tickNo;
    switch (c.mode) {
      case 'roam': {
        const [x, y] = routePos(this.world, this.routes, n, t);
        const found = this.sniffTreat(c, x, y);
        if (!found) return;
        c.x = x; c.y = y;
        this.cravingNews(c, `${n.name}'s ears prick up.`);
        return this.cravingSeek(c, found);
      }
      case 'seek': {
        const g = this.ground.get(c.target);
        if (!g) return this.cravingLost(c, t);
        if (!c.path.length) {
          const path = findPath(this.world, c.x, c.y, atTile(g.x, g.y), { max: 4000 });
          if (!path) return this.cravingLost(c, t);
          c.path = path;
        }
        if (c.path.length) [c.x, c.y] = c.path.shift();
        if (c.x === g.x && c.y === g.y) this.cravingEat(c, n, g);
        return;
      }
      case 'fed': {
        const found = this.sniffTreat(c, c.x, c.y);
        if (found) return this.cravingSeek(c, found);
        if (this.cravingWants(c)) return this.cravingWindup(c, n);
        if (t >= c.fedUntil) this.cravingRest(c, t);
        return;
      }
      case 'windup':
        if (--c.left > 0) return;
        c.mode = 'charge'; c.left = CHARGE_TICKS;
        this.sfx('swing');
        return;
      case 'charge': {
        const p = this.p, d = heading(c.dir);
        for (let step = 0; step < 2; step++) {
          if (p.hp > 0 && tileDist(c.x, c.y, p.x, p.y) <= 1) return this.cravingHit(c, n);
          if (!canStep(this.world, c.x, c.y, d)) return this.cravingRest(c, t);
          c.x += c.dir[0]; c.y += c.dir[1];
        }
        if (p.hp > 0 && tileDist(c.x, c.y, p.x, p.y) <= 1) return this.cravingHit(c, n);
        if (--c.left <= 0) this.cravingRest(c, t);
        return;
      }
      case 'rest': {
        const found = this.sniffTreat(c, c.x, c.y);
        if (found) return this.cravingSeek(c, found);
        if (t >= c.restUntil) { c.mode = 'home'; c.path = []; }
        return;
      }
      case 'home': {
        const found = this.sniffTreat(c, c.x, c.y);
        if (found) return this.cravingSeek(c, found);
        if (!c.path.length) {
          const path = findPath(this.world, c.x, c.y, atTile(n.x, n.y), { max: 40000 });
          if (!path || !path.length) { c.mode = 'roam'; return; }
          c.path = path;
        }
        [c.x, c.y] = c.path.shift();
        if (c.x === n.x && c.y === n.y) c.mode = 'roam';
        return;
      }
      default: c.mode = 'roam';
    }
  },

  // The nearest treat on this server's ground that the NPC can walk to from
  // (x, y), and the way there.
  sniffTreat(c, x, y) {
    const near = [...this.ground.values()]
      .filter((g) => g.item === c.treat && tileDist(x, y, g.x, g.y) <= SNIFF)
      .sort((a, b) => tileDist(x, y, a.x, a.y) - tileDist(x, y, b.x, b.y));
    for (const g of near) {
      const path = findPath(this.world, x, y, atTile(g.x, g.y), { max: 4000 });
      if (path) return { g, path };
    }
    return null;
  },

  cravingSeek(c, { g, path }) {
    c.mode = 'seek'; c.target = g.id; c.path = path;
  },

  // The treat it was after has gone.
  cravingLost(c, t) {
    const found = this.sniffTreat(c, c.x, c.y);
    if (found) return this.cravingSeek(c, found);
    c.path = [];
    if (t < c.fedUntil) c.mode = 'fed';
    else this.cravingRest(c, t);
  },

  cravingEat(c, n, g) {
    this.removeGround(g.id);
    this.sendGround();
    this.addFx(['emote', 'n:' + n.id, 'eat'], false);
    this.cravingNews(c, `${n.name} crunches up the ${ITEMS[c.treat].name.toLowerCase()}.`);
    c.mode = 'fed'; c.fedUntil = this.tickNo + FED_TICKS; c.path = [];
  },

  // Whether it will come for the treats the player has on them.
  cravingWants(c) {
    const p = this.p;
    if (p.hp <= 0 || (c.x === p.x && c.y === p.y)) return false;
    return tileDist(c.x, c.y, p.x, p.y) <= CHARGE_RANGE && P.count(p, c.treat) > 0;
  },

  cravingWindup(c, n) {
    const p = this.p;
    c.mode = 'windup'; c.left = WINDUP_TICKS;
    c.dir = [Math.sign(p.x - c.x), Math.sign(p.y - c.y)];
    this.addFx(['say', 'n:' + n.id, '!'], false);
    this.cravingNews(c, `${n.name} lowers his head and paws at the ground!`, 'warn');
  },

  cravingHit(c, n) {
    this.addFx(['atk', 'n:' + n.id, 'melee', this.me], false);
    this.sfx('hit');
    this.msg(`${n.name} barrels into you!`, 'warn');
    this.knockback(c.dir[0], c.dir[1], SHOVE);
    this.cravingRest(c, this.tickNo);
  },

  cravingRest(c, t) {
    c.mode = 'rest'; c.restUntil = t + REST_TICKS + this.rnd(17); c.path = [];
  },

  // News of the NPC, for a player who can see it.
  cravingNews(c, text, kind = 'game') {
    const p = this.p;
    if (tileDist(c.x, c.y, p.x, p.y) <= VIEW_TILES) this.msg(text, kind);
  },
};
