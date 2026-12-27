// Breadth-first pathfinding on the tile grid. Eight directions, no
// cutting corners. Only static world geometry blocks movement, so every
// peer finds the same paths.

import { MAP_W as W, MAP_H as H } from '../constants.js';

const DX = [0, 1, 0, -1, 1, 1, -1, -1];
const DY = [-1, 0, 1, 0, -1, 1, 1, -1];
const N = W * H;
const seen = new Uint32Array(N);
const prev = new Int32Array(N);
const queue = new Int32Array(N);
let stampId = 0;

// Can you step from (x,y) in direction d?
export function canStep(world, x, y, d) {
  const nx = x + DX[d], ny = y + DY[d];
  if (nx < 0 || ny < 0 || nx >= W || ny >= H) return false;
  const b = world.block;
  if (b[ny * W + nx]) return false;
  if (d >= 4) { // diagonal: both orthogonal neighbours must be open
    if (b[y * W + nx] || b[ny * W + x]) return false;
  }
  return true;
}

// Returns an array of [x, y] steps from (sx,sy) to the first tile for
// which isGoal(x, y) is true (start excluded; [] if already there), or
// null when no such tile is reachable within `max` expanded nodes.
// If opts.nearest is given as [tx, ty], an unreachable goal yields the
// path to the reachable tile closest to it instead of null.
export function findPath(world, sx, sy, isGoal, opts = {}) {
  if (isGoal(sx, sy)) return [];
  const max = opts.max || N;
  stampId++;
  if (stampId === 0xffffffff) { seen.fill(0); stampId = 1; }
  let head = 0, tail = 0;
  const start = sy * W + sx;
  seen[start] = stampId;
  prev[start] = -1;
  queue[tail++] = start;
  let best = start, bestD = Infinity;
  const near = opts.nearest;
  if (near) bestD = Math.max(Math.abs(sx - near[0]), Math.abs(sy - near[1]));
  let found = -1;
  while (head < tail && head < max) {
    const cur = queue[head++];
    const x = cur % W, y = (cur / W) | 0;
    for (let d = 0; d < 8; d++) {
      if (!canStep(world, x, y, d)) continue;
      const nx = x + DX[d], ny = y + DY[d], ni = ny * W + nx;
      if (seen[ni] === stampId) continue;
      seen[ni] = stampId;
      prev[ni] = cur;
      if (isGoal(nx, ny)) { found = ni; head = tail; break; }
      if (near) {
        const dd = Math.max(Math.abs(nx - near[0]), Math.abs(ny - near[1]));
        if (dd < bestD) { bestD = dd; best = ni; }
      }
      queue[tail++] = ni;
    }
  }
  if (found < 0) {
    if (!near || best === start) return near ? [] : null;
    found = best;
  }
  const path = [];
  for (let c = found; c !== start; c = prev[c]) path.push([c % W, (c / W) | 0]);
  path.reverse();
  return path;
}

// All tiles reachable from (sx,sy) within `steps` moves, in BFS order.
export function floodWithin(world, sx, sy, steps) {
  stampId++;
  const out = [[sx, sy]];
  const depth = [0];
  seen[sy * W + sx] = stampId;
  for (let h = 0; h < out.length; h++) {
    const [x, y] = out[h];
    if (depth[h] >= steps) continue;
    for (let d = 0; d < 8; d++) {
      if (!canStep(world, x, y, d)) continue;
      const nx = x + DX[d], ny = y + DY[d], ni = ny * W + nx;
      if (seen[ni] === stampId) continue;
      seen[ni] = stampId;
      out.push([nx, ny]);
      depth.push(depth[h] + 1);
    }
  }
  return out;
}

// Goal helpers ------------------------------------------------------

// Standing next to (not on) a rectangle of tiles.
export const adjacentTo = (rx, ry, rw = 1, rh = 1) => (x, y) =>
  x >= rx - 1 && x <= rx + rw && y >= ry - 1 && y <= ry + rh && !(x >= rx && x < rx + rw && y >= ry && y < ry + rh);

// Orthogonally next to a rectangle (no diagonals): for objects.
export const besideRect = (rx, ry, rw = 1, rh = 1) => (x, y) =>
  ((x === rx - 1 || x === rx + rw) && y >= ry && y < ry + rh) || ((y === ry - 1 || y === ry + rh) && x >= rx && x < rx + rw);

export const atTile = (tx, ty) => (x, y) => x === tx && y === ty;

// Straight line of sight for projectiles: only tall things (walls, cliffs) stop it.
export function lineOfSight(world, x0, y0, x1, y1) {
  let dx = Math.abs(x1 - x0), dy = Math.abs(y1 - y0);
  const sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1;
  let err = dx - dy, x = x0, y = y0;
  for (let guard = 0; guard < 64; guard++) {
    if (x === x1 && y === y1) return true;
    if (!(x === x0 && y === y0) && world.tall(x, y)) return false;
    const e2 = 2 * err;
    if (e2 > -dy) { err -= dy; x += sx; }
    if (e2 < dx) { err += dx; y += sy; }
  }
  return false;
}

export const withinRange = (world, tx, ty, range) => (x, y) =>
  Math.max(Math.abs(x - tx), Math.abs(y - ty)) <= range && !(x === tx && y === ty) && lineOfSight(world, x, y, tx, ty);
