# bot_hunt.s — strategy handoff notes

Status: **local only, not submitted.** `bot.s` / submission 1231 is untouched.

## Deliverable

- `bot_hunt.s` — 29-waypoint route, 1,444 code bytes, builds with
  `clang --target=riscv32 -march=rv32im -mabi=ilp32`.
- Uses only documented calls: `k_heal`, `k_find_nearest_tail`, and the
  `konig_payload_for_k_is_move_safe` payload.
- Generator: `koth/mk.py`. Evaluation tools: `koth/run_eval.py`,
  `koth/sweep.py`, `koth/analyze.py`, `koth/tailstats.py`.

## What implements the three required parts

1. **Incremental capture.** Small first loop `(4,1)→(1,1)→(1,12)→(13,12)→
   (13,1)→(5,1)→(5,3)` (~156 cells by tick 50), then closed rectangles. The
   bottom-left circuit of the live bot is split into two shorter bands
   (`S1`: y 11–19, `S2`: y 19–26) so the exposed tail is roughly half as long.
   `E` (top-right) and `R` (bottom-right) stay as in the live bot. Every leg
   starts and ends on owned cells, so captured corridors are reused.
2. **Opportunistic tail cut.** `hunt` runs before each expansion waypoint. It
   only fires every 4th call (cycle budget) and only when the nearest enemy
   tail is within Manhattan distance 2 and its cell has no territory and no
   player. In that case it replaces the next waypoint with the tail cell;
   crossing a tail infects its owner and clears their tail, without infecting
   us. The next loop iteration resumes the normal route.
3. **Recovery.** `k_heal` is called at the start of every navigation tick. An
   infection costs a 512-cycle freeze instead of the rest of the match. The
   payload makes infected opponents that call `k_is_move_safe` believe every
   direction is safe.

## Harness results (recorded-opponent model, deterministic)

`duel529` = six replays against the current top team (24 seats). `strong` = the
54 replays whose winner scored >= 40k (220 seats). `all84` = all 84 public and
server replays (336 seats).

| bot | duel529 | strong | all84 | mean land | code |
|---|---:|---:|---:|---:|---:|
| `bot.s` live, small-first | **19** | 131 | 227 | 247.4 | 940 |
| `bot_aggressive.s` large loop + L | 13 | 168 | **272** | **275.3** | 1036 |
| incremental split, no hunt | 17 | 135 | 229 | 240.1 | 1036 |
| **`bot_hunt.s`** | **19** | **139** | **234** | 238.7 | 1444 |
| `bot_hunt.s` control, hunt never fires | 19 | 140 | 234 | 238.2 | 1444 |

`bot_hunt.s` matches the live bot on the top team (19/24) and beats it on the
strong subset (+8) and the full set (+7). It never crashes or eliminates
(336/336 alive).

## What actually triggered, and the honest caveat

`koth/tailstats.py` counts, per move, whether the target cell was an enemy tail
before the step (360 runs = 90 replays x 4 seats):

| bot | tail crossings | opponents infected | runs with a cut |
|---|---:|---:|---:|
| live `bot.s` | 234 | 229 | 173 / 360 |
| incremental split, no hunt | 200 | 196 | 156 / 360 |
| `bot_hunt.s` control (never fires) | 193 | 192 | 155 / 360 |
| `bot_hunt.s` | 198 | 196 | 158 / 360 |

Two conclusions:

- **The live route already cuts tails on its path.** `goto` refuses walls,
  enemy land, players and our own tail, but it deliberately allows enemy
  tails, so any tail that lies on the circuit is crossed and its owner is
  infected. Explicit hunting adds only ~5 crossings per 360 runs (~1.4%).
- **The explicit cut is neutral in this model.** `bot_hunt.s` and its
  never-fires control are identical (234 / 19 / 139 vs 234 / 19 / 140). The
  +5 wins over the no-hunt incremental route come from the extra cycle
  overhead shifting the move phase, not from the cut. That phase shift is an
  artifact of replaying fixed opponent moves; it does not prove the strategy
  is better.
- On the **real server** the cut can still pay off: the payload makes an
  infected opponent crash within 30 ticks (1,000 points) and the model omits
  both payloads and opponent reactions. That is the reason to keep the gated
  cut despite the flat local number.

## Where it still loses

- Against the top team it still loses 5/24 (ranks 2–3). It ends around 240
  cells while leaders finish at 270–290.
- It cannot reach the 338-cell / 20-tick control win. The aggressive route can
  (275 mean land, 272/336) but it loses the top-team duel 13/24 and was
  infected before its first loop closed on the live server, so it is not a safe
  replacement.
- The remaining ceiling is territory, not tail cuts. A route that reaches
  ~338 cells without the long vulnerable first loop would dominate; the split
  S circuit is a small step in that direction but not enough.

## Build / evaluate

```bash
cd koth
clang --target=riscv32 -march=rv32im -mabi=ilp32 -c ../bot_hunt.s -o bot_hunt.o
riscv64-linux-gnu-ld -m elf32lriscv --no-relax -Ttext=0x10000 -e _start \
    bot_hunt.o libfull.o -o bot_hunt.elf          # local stubs only
riscv64-linux-gnu-objcopy -O binary --only-section=.text bot_hunt.elf bot_hunt.bin
python3 run_eval.py bot_hunt.bin duel529 strong.txt all84.txt
```

`libfull.o` is the local stub for `k_heal` and `k_find_nearest_tail`; the server
links the real library. Rebuild it with
`clang --target=riscv32 -march=rv32im -mabi=ilp32 -c libfull.s -o libfull.o`.
