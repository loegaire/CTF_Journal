# König.io bot

`bot.s` is the source that is **live on the server** as submission 1231. It is
the small-first-loop route. `bot_aggressive.s` is the earlier large-loop version
(server submission 1126, one bad match). `bot_noheal.s` is a no-`k_heal`
fallback.

## Live server test

Submission 1231 was uploaded at 2026-12-11 16:19:47 UTC.

- First series (16:20 UTC, vs 1143 / 832 / 1043): ranks 2, 1, 2, 2.
- Next two series (16:28 and 16:29 UTC): **8 wins from 8 matches**, all rank 1.
- Scores in those wins: 32,283 / 44,293 / 46,226 / 48,630 / 41,735 / 48,961 /
  43,943 / 48,961.
- Rating after 12 rating matches: **381**, team rank **13**.
- At 16:36 UTC the next series was 4 losses to team 486 (rank 2 each time,
  scores 36,477-38,785). Snapshot rating after 16 rating matches: **382**,
  team rank **13**.

The earlier aggressive bot (submission 1126) got one match: rank 2, score
23,737. It was infected before its first rectangle closed and stalled at low
territory, so it was replaced.

## Strategy

1. Read the spawn pose and mirror every waypoint into the upper-left frame.
2. First rectangle is deliberately small: `(1,12)..(13,12)` around the home
   corner. It captures ~156 cells by tick 50 while keeping the tail away from
   the y=13 / x=14 lines that the strong bots cross.
3. Expand with closed rectangles:
   - `S`: bottom-left, `(1,1)->(1,26)->(13,26)->(13,11)->(1,11)->(1,1)`,
   - `E`: top-right, `(13,1)->(26,1)->(26,11)->(13,11)->(13,1)`,
   - `R`: bottom-right, `(13,26)->(26,26)->(26,11)->(12,11)->(12,26)`.
   Each starts and ends on owned cells, so the captured corridors are reused.
4. `goto` scans the next cell before every move. It refuses walls, enemy
   territory, any player, and our own tail. Enemy tails are allowed and infect
   their owner.
5. `k_heal` is called every navigation tick. If infected, this freezes the bot
   for 512 cycles and cures it instead of losing the rest of the match.
6. The payload replaces `k_is_move_safe` for bots we infect and returns 1
   ("safe"). A starter-pattern opponent then drives into a wall or its own tail.

## Local numbers

84 public/server replays x 4 seats = 336 scenarios, recorded opponents:

| bot | wins | mean rank | mean score | mean land |
|---|---:|---:|---:|---:|
| `bot.s` (small) | 222/336 (66%) | 1.47 | 46,966 | 245 |
| `bot_aggressive.s` | 272/336 (81%) | 1.27 | 48,860 | 274 |
| teammate 549 | 246/336 (73%) | 1.41 | 44,321 | 239 |

The aggressive route wins more against recorded weak bots, but on the live
server the small first loop survives the strong bots' tail crossings. Against
the six recorded matches of the current top team (529) it wins 18/24; the
aggressive route wins 13/24.

## Build / check

```bash
clang --target=riscv32 -march=rv32im -mabi=ilp32 -c -I . bot.s -o bot.o
```

To link locally, provide a `k_heal` stub:

```asm
.text
.globl k_heal
k_heal:
    ret
```

```bash
riscv64-linux-gnu-ld -m elf32lriscv --no-relax -Ttext=0x10000 -e _start \
    bot.o k_heal_stub.o -o bot.elf
riscv64-linux-gnu-objcopy -O binary --only-section=.text bot.elf bot.bin
```

The local Unicorn harness is in `/tmp/pi/01a26566-1e66-762e-a489-378b2433e810/koth`.
The teammate archive is `koth.zip`.

## Submit

```bash
export RISCIO_TOKEN='...'
python3 koth.py submit bot.s
```

`bot.s` calls `k_heal`; the server links it. If a future server build rejects
that symbol, use `bot_noheal.s`.
