# Handoff prompt: König.io bot strategy (incremental capture + tail hunting)

Copy this text as the task for a new agent.

---

You are improving a bot for the CTF King-of-the-Hill challenge **König.io**
(`https://riscio.nitectf.com`). A bot is a RISC-V RV32IM `.s` program that plays
a Tron-like territory game. Work only on strategy and local evaluation.
**Do not submit anything to the server and do not modify `bot.s`** (see Rules
below).

## Where things are

Project dir: `/home/thinh/ctf/nite/challenges/KoTH_/K__nig.io/`

- `bot.s` — **live on the server** as submission 1231 (rating ~369, team rank
  ~19). Treat as read-only.
- `bot_aggressive.s` — earlier large-loop variant (worse against strong teams).
- `bot_noheal.s` — fallback without the `k_heal` library call.
- `kc.py` — a small C-like compiler to this ABI. **Finished and tested**:
  `tests/semtest.py` passes 50/50 semantic checks against the real VM. Language
  reference, builtins and performance guidance: `COMPILER.md`.
  ```bash
  python3 kc.py bot.k --build              # -> bot.s/.o/.elf/.bin
  PYTHONPATH=koth python3 kc.py bot.k --eval koth/duel529
  python3 tests/semtest.py                 # run after any codegen change
  ```
  Write strategies in `.k`, not in assembly. Caveat: generated code costs
  ~110 cycles for a one-pose, one-scan, one-move tick, versus ~22 for the
  hand-written `bot.s`, so keep each tick small (see `COMPILER.md`).
- `bot_fast.k` — worked example: the shipped route written for `kc.py`, one
  decision per tick, waypoints in arrays.
- `bot_hunt.k` — the same loop plus the three-part strategy: incremental rings
  (7 squares growing by 3), gated tail hunt (exposure test via `scan_owner` on
  the tail's four neighbours), and recovery to the nearest owned cell when
  infected. It builds and runs (92 land on the test replay) but is speed-bound.
- `bot_route.k` — earlier, naive `kc.py` port kept as a second example.
- `hello.k` — minimal compiler smoke test.
- `tests/semtest.py` — compiler test suite (expressions, control flow, calls).
- `koth.zip` — teammate snapshot (route bot, arena model, verification harness).
- `README.md` — strategy notes and server results.

Local harness (may live in a `/tmp` scratch dir, **copy it into the project
first so it survives cleanup**):

- `arena.py` — approximate model of the published rules (capture, infection,
  flood fill). Opponents replay recorded moves only.
- `dbgvm.py` — Unicorn RV32IM VM implementing the tick budget (128 cycles),
  syscalls 1–9, and library calls (`k_heal`, `k_player_info`, `k_find_home`,
  `k_find_nearest_tail`, `k_is_move_safe`) via ecall numbers 100–104.
- `libfull.s` / `libfull.o` — local stubs for those library symbols; link them
  when building locally.
- `cand_eval.py` — `evaluate(binary, replay_paths, workers=8)` and
  `summarize(results)`: runs the real machine code in the harness for all four
  spawn seats of each replay.
- Replay sets: `replays/`, `leader_replays/`, `replays_more/` (84 matches,
  336 scenarios), `duel529/` (6 matches against the current top team),
  `strong.txt` (55 replays where the winner scored >= 40k).
- Builder helpers: `gen2.py`, `gen4.py`, `gen_hunt2.py` generate assembly from
  waypoint lists; `make_final.py` builds the shipped route.

Typical evaluation loop:

```bash
cd <project>
cp -r <scratch>/koth ./koth && cd koth     # one time, so replays survive
python3 -c "
import pathlib
from cand_eval import evaluate, summarize
duel = sorted(pathlib.Path('duel529').glob('*.json'))
print(summarize(evaluate('candidate.bin', duel, workers=8)))
"
```

`summarize` returns `games, wins, mean_rank, mean_score, mean_land, alive`.
"wins" counts a run where our final score is the highest of the four seats.

## The game, minimal rules

28×28 grid, walls on the edge. Four bots, spawns (4,4), (23,4), (4,23),
(23,23), each with a 3×3 home square. 128 cycles per tick.

- `move()` ends the tick. Turns are free.
- Moving leaves a tail. Stepping back onto **your own land** captures the tail
  and every cell it encloses.
- 1 point per owned cell per tick.
- Stepping onto **enemy land** infects you. Someone crossing **your tail**
  infects you. Two bots bumping infect each other.
- Infected: you lose your tail and cannot capture. Recover by reaching your own
  land, or `heal()` (512-cycle freeze, ~4 ticks).
- Match ends at tick 280, or when one bot holds >50% of playable cells for 20
  consecutive ticks, or when one bot remains.

## The strategy to implement

Three parts, in priority order.

**1. Incremental capture.** Expand by eating neighbouring cells in small closed
loops rather than one big rectangle. Each loop must start and end on land we
already own, so the captured corridor can be reused and the enclosure is
guaranteed. Grow outward step by step.

**2. Opportunistic tail cutting.** Most opponents are passive: they drag long
tails far from their own land. For a candidate enemy tail cell:

- find the nearest enemy tail (`nearest_tail_x()`, `nearest_tail_y()`),
- confirm by scanning that cell that it really is a tail (`scan_tail(dx,dy)`),
- check whether that tail's owner is *close to its own land*. The API cannot
  give "enemy distance to home", so estimate it by scanning the cells around
  the tail cell for territory belonging to the same owner. If the owner's land
  is adjacent (or unknown / outside scan range), the enemy can close faster
  than we can arrive: **do not attack**. If there is no adjacent owner land,
  the tail is exposed: **go cut it**.
- We win the race only if our distance to the tail is smaller than the enemy's
  distance from the tail to its own land. Enforce that comparison; a prototype
  that only checked adjacency attacked constantly and lost.
- Crossing an enemy tail infects its owner (they lose their tail and cannot
  capture) and lets our payload replace one of their library calls.

**3. Recover when our tail is cut.** On infection, immediately head for the
nearest cell we own (`find_home_x()`/`find_home_y()`) and restart the loop. If
home is far (say >3 steps), `heal()` is cheaper: 4 ticks of freeze versus a long
walk. Implement both and pick by distance.

## Hard-won gotchas (read this twice)

- **Exact geometry matters.** A hand-written variant that detoured to attack
  never closed its loops again: a one-cell detour desynchronises the waypoint
  index and the bot then walks to stale waypoints. Any excursion must return
  *exactly* to the cell it left (store it), and only then resume the route.
- **Measure, do not assume.** Prototypes that hunted aggressively scored worse:
  5/24 duel wins and mean land 151, versus 19/24 and 245 for the plain route
  bot. `summarize` is the arbiter.
- **Cycle budget.** 128 cycles per tick, and an instruction only runs if it
  fits. Cost: ALU/branch 1, load/store 2, mul 3, div/rem 8, ecall 4, plus the
  library call cost (`k_player_info` 24, `k_find_nearest_tail` 24,
  `k_find_home` 16, `k_get_nearby_blocks` 8, `k_is_move_safe`/`k_heal` 0).
  Checking tail candidates every tick starves the movement code. Gate expensive
  checks behind a counter (every 4th or 8th call).
- **`k_heal` freezes 512 cycles.** Never call it on the same tick you intend to
  move while heading home.
- **Only `.text`.** No `.data`, `.rodata`, `.bss`, no heap. Globals must live in
  the stack frame. Stack limit 4 KiB, code limit 4 KiB, `.option norvc`,
  `fence`/`ebreak` disabled.
- **Addressing.** `k_scan(dx,dy,out)` only sees ±3 in both axes; beyond that it
  returns 0 and writes all-`0xffffffff`. Off-map reads as a wall. Buffers must
  be on the stack and word aligned.
- **Spawn symmetry.** Mirror every waypoint into the upper-left frame using the
  pose read at start (`27 - x` and/or `27 - y`), so one route works from all
  four corners.
- **Payload.** At most one, named `konig_payload_for_<symbol>`. The shipped bot
  defines `konig_payload_for_k_is_move_safe` returning 1, so infected opponents
  think every direction is safe and often crash.
- **Server may link against the real library, not your stubs.** Locally you must
  link `libfull.o`; on the server just define the symbol usage and let it link.

## Baselines to beat

Local harness, 336 scenarios (84 replays × 4 seats), recorded opponents:

| bot | wins | mean rank | mean score | mean land |
|---|---:|---:|---:|---:|
| `bot.s` (live, small first loop) | 222 (66%) | 1.47 | 46,966 | 245 |
| `bot_aggressive.s` | 272 (81%) | 1.27 | 48,860 | 274 |
| teammate 549 route | 246 (73%) | 1.41 | 44,321 | 239 |

Against `duel529/` (six matches vs the current top team) the live bot wins
19/24 at mean land 245; the aggressive route wins 13/24.

On the real server the live bot peaked at rating 382 / rank 13 and had an
8-match win streak, but loses 2nd/3rd to teams 486, 12 and 568 (they end at
200–290 cells while it stalls near 156–190).

## Deliverable

1. A strategy source (a `.k` file compiled with `kc.py`, or hand-written `.s`
   in a **new** file such as `bot_hunt.s`) implementing sections 1–3.
2. Harness numbers for it against `duel529/`, `strong.txt` replays, and the
   full 336-scenario set, compared to the baselines above.
3. A short note on what triggered, how often, and where it still loses.
4. If you fix or extend `kc.py`, keep its documented subset honest (ints only,
   no recursion, static per-function frames) and say what changed.

Do not submit. The previous agent owns the live submission and will handle
uploading after review.
