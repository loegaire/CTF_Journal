// Wire formats.
//
// There are three conversations in Northlight:
//
//   client  <->  server      commands and events between the page (renderer,
//                            UI) and the game server that simulates this
//                            player, over a WebSocket.
//
//   server  <->  peers       packets between one player's game server and
//                            another's. Each server hands its packets to its
//                            own page, which passes them through the room all
//                            the players share.
//
//   page    <->  room        where each player is, so that the pages can work
//                            out who is near whom (see net/mesh.js).
//
// ---------------------------------------------------------------------------
// Peer packets are small JSON arrays: [opcode, ...fields].
//
// Interest management: the map is cut into 16x16-tile chunks. A peer only
// sends its movement, actions, chat and combat to peers standing within one
// chunk of it (a 3x3 block). PRESENCE is the only thing sent to every linked
// peer, and it is how each side knows who is in range.

export const OP = {
  PRESENCE: 1,  // [1, cx, cy]                          my chunk; sent on link-up, on chunk change, and as a heartbeat
  REQ: 2,       // [2]                                  please send me your STATE
  STATE: 3,     // [3, {name, look, gear, lvl, x, y, hp, mhp, act, face, npc}]   full character snapshot
  MOVE: 4,      // [4, tick, x, y, dirs]                I start walking from (x,y) at tick; dirs is a string of 0-7 steps
  POS: 5,       // [5, x, y]                            I am standing here (correction / keep-alive)
  ACT: 6,       // [6, act, fx, fy]                     what I am doing ('', chop, mine, fish, forage, craft, cast, ...) and the tile I face
  GEAR: 7,      // [7, gear, lvl]                       my worn equipment changed
  HP: 8,        // [8, hp, mhp]
  CHAT: 9,      // [9, text]
  FX: 10,       // [10, [fx...]]                        visual events near me (hit splats, swings, projectiles, level-ups)
  NPC: 11,      // [11, npcId, x, y, hp, claimTick]     an NPC I am fighting: where it is and how hurt
  NPC_FREE: 12, // [12, npcId]                          I let it go; it returns to its idle route
  NPC_DEAD: 13, // [13, npcId, respawnTick]
  NPC_HIT: 14,  // [14, npcId, damage]                  I hit an NPC that you are fighting
  RES: 15,      // [15, objectId, respawnTick]          a tree fell / a rock was mined out
  WORLD: 16,    // [16, [[npcId, respawnTick]...], [[objectId, respawnTick]...], [drops...]]   what I know is gone, and what I have dropped
  LOOK: 17,     // [17, name, look]                     my name or appearance changed
  DROP: 18,     // [18, dropId, itemId, qty, x, y, untilTick]   I put something down where anyone can take it
  UNDROP: 19,   // [19, dropId]                         it is gone (taken, or melted into the snow)
  TAKE: 20,     // [20, dropId]                         may I have that thing you dropped?
  GIVE: 21,     // [21, dropId, itemId, qty]            yes: it is yours
};

// Directions for MOVE.dirs: index into these deltas.
export const DIR_DX = [0, 1, 0, -1, 1, 1, -1, -1];
export const DIR_DY = [-1, 0, 1, 0, -1, 1, 1, -1];

export function encodeDirs(x, y, path) {
  let s = '';
  for (const [nx, ny] of path) {
    const dx = nx - x, dy = ny - y;
    let d = 0;
    for (let i = 0; i < 8; i++) if (DIR_DX[i] === dx && DIR_DY[i] === dy) { d = i; break; }
    s += d;
    x = nx; y = ny;
  }
  return s;
}

export const MAX_CHAT = 90;

// ---------------------------------------------------------------------------
// Client -> server commands: { c: name, ...fields }
//
//   hello     {}                     before anything else: is there an elf here already?
//   boot      { id, fresh, profile:{name, look} }
//   walk      { x, y, dirs }         a route: set out from (x,y) and take these steps
//   npc       { id, opt, x, y, dirs }   opt: attack | talk
//   obj       { id, x, y, dirs }     use a resource node or station
//   veil      { vx, vy, x, y, dirs } reach out and touch the Veil at (vx,vy)
//   ground    { id, x, y, dirs }     pick up a ground item
//   route     { x, y, dirs }         a fresh route for the errand in hand
//   item      { slot, opt }          opt: use | drop
//   swap      { a, b }               rearrange the pack
//   unequip   { slot }
//   stance    { v }                  focus | balanced | guard
//   dlg       { choice }             continue a conversation / pick an option
//   make      { recipe, qty }
//   shop      { op, item, qty }      op: buy | sell
//   bank      { op, slot, item, qty} op: dep | wd | depall
//   close     {}                     close whatever window is open
//   chat      { text }
//   emote     { name }
//   net.open  { id }                 a peer link came up
//   net.close { id }
//   net.msg   { from, pkt }
//   net.info  { online }             how many players are in the room
//   net.id    { id }                 the player's identity among the others has changed
//
// Server -> client events: { e: name, ...fields }
//
//   hello     { elf }                the elf that lives here ({name, look}), or null
//   init      everything the client needs to draw the player and the UI
//   tick      { t, me, npcs, players, fx }   once per game tick
//   inv, equip, skills, quests, effects, ground, res, pinfo, pgone
//   msg       { text, kind }         kind: game | chat | quest | warn | lore
//   chat      { id, name, text }
//   xp        { skill, amt, lvl }    lvl present on a level-up
//   dialog    { who, text, options } or null to close
//   shop, bank, make                 open (or refresh) a window; null closes
//   sfx       { name }
//   area      { name, amb }
//   save      { blob }               for the host to keep; never sent on to the page
//   bye       { text }               this connection is over
//   net.send  { to:[peerIds], pkt }
//   net.at    { cx, cy }             the chunk I am in, for the other players
