// Idle wandering for NPCs, as a pure function of the global tick.
//
// Each NPC gets a looping "route": its tile for every tick of a cycle a
// few minutes long, generated once from the map and the NPC's id. Since
// every peer builds the same routes and shares the same clock, everyone
// sees idle NPCs in the same place without a single packet being sent.

import { makeRng, hash2 } from '../rng.js';
import { findPath, floodWithin, atTile } from './pathfind.js';
import { MAP_W as W } from '../constants.js';

const STEP_TICKS = 2; // idle NPCs amble at half walking speed

export function buildRoutes(world) {
  const routes = new Array(world.npcs.length);
  for (const n of world.npcs) {
    if (!n.wander) { routes[n.id] = null; continue; }
    const rng = makeRng(hash2(n.x, n.y, 7000 + n.id));
    const spots = floodWithin(world, n.x, n.y, n.wander);
    const allowed = new Set(spots.map(([x, y]) => y * W + x));
    // a leg is cut short if the shortest path would leave the wander area
    const pathTo = (fx, fy, tx, ty) => findPath(world, fx, fy, atTile(tx, ty), { max: 4000 }) || [];
    const ticks = [];
    let cx = n.x, cy = n.y;
    const idle = (k) => { for (let i = 0; i < k; i++) ticks.push(cy * W + cx); };
    idle(rng.range(4, 14));
    const legs = spots.length > 1 ? 10 : 0;
    for (let leg = 0; leg <= legs; leg++) {
      const [tx, ty] = leg === legs ? [n.x, n.y] : spots[rng.int(spots.length)];
      for (const [px, py] of pathTo(cx, cy, tx, ty)) {
        if (!allowed.has(py * W + px)) break;
        cx = px; cy = py;
        for (let s = 0; s < STEP_TICKS; s++) ticks.push(cy * W + cx);
      }
      idle(rng.range(6, 22));
    }
    // make sure the loop closes where it began
    if (cx !== n.x || cy !== n.y) {
      for (const [px, py] of pathTo(cx, cy, n.x, n.y)) { for (let s = 0; s < STEP_TICKS; s++) ticks.push(py * W + px); }
    }
    routes[n.id] = { ticks: Int32Array.from(ticks), phase: hash2(n.id, 77, 3) % ticks.length };
  }
  return routes;
}

// Where an idle NPC stands at a given global tick.
export function routePos(world, routes, npc, tick) {
  const r = routes[npc.id];
  if (!r) return [npc.x, npc.y];
  const i = r.ticks[(tick + r.phase) % r.ticks.length];
  return [i % W, (i / W) | 0];
}
