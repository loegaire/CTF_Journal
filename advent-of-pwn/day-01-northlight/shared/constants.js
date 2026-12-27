// Shared constants for client, server and net layers.

export const TICK_MS = 300;          // one game tick
export const MAP_W = 192;
export const MAP_H = 192;
export const CHUNK = 16;             // tiles per chunk edge
export const CHUNKS_X = MAP_W / CHUNK;
export const CHUNKS_Y = MAP_H / CHUNK;

export const INTEREST_RADIUS = 1;    // chunks around a player that it cares about (3x3)
export const LINK_RADIUS = 2;        // chunks within which peers hold a connection (5x5)
export const VIEW_TILES = 22;        // how far the server reports entities to its client

export const INV_SIZE = 30;
export const BANK_SIZE = 150;
export const MAX_LEVEL = 50;

export const POLE = { x: 96, y: 96 };
export const VEIL_RADIUS = 9;        // tiles; the Northlight Veil ring
export const SPAWN = { x: 96, y: 133 };

export const chunkOf = (x, y) => ({ cx: Math.floor(x / CHUNK), cy: Math.floor(y / CHUNK) });
export const chunkDist = (ax, ay, bx, by) => Math.max(Math.abs(ax - bx), Math.abs(ay - by));
export const tileDist = (ax, ay, bx, by) => Math.max(Math.abs(ax - bx), Math.abs(ay - by));
export const inMap = (x, y) => x >= 0 && y >= 0 && x < MAP_W && y < MAP_H;
