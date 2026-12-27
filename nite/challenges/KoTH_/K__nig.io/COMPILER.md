# kc.py — a small compiler for König.io bots

`kc.py` compiles a C-like language straight to RV32IM assembly for the
König.io bot ABI. It exists so strategies are written once, read easily, and
never hand-patched in assembly again.

```bash
python3 kc.py bot.k                  # bot.k -> bot.s
python3 kc.py bot.k --build          # -> bot.s, bot.o, bot.elf, bot.bin
PYTHONPATH=../koth python3 kc.py bot.k --eval ../koth/duel529
python3 tests/semtest.py             # 50 semantic checks against the real VM
```

`--build` links `libfull.o` when present (the local library stubs), otherwise
`libstub.o`, otherwise no stubs (server-style linking).

## Language

```c
int g = 3;                 // global, lives in the stack frame (.data is banned)
int a[16];                 // global array
int b[4] = {1, 2, 3, 4};   // with an initialiser list

void helper(int x) { }     // up to 4 arguments, no recursion
int  add(int a, int b) { return a + b; }

void main() {              // entry point; the body is wrapped in an endless
    while (1) {            // loop, so `main` need not loop itself
        move();
    }
}

payload is_move_safe() {   // optional: konig_payload_for_k_is_move_safe
    return 1;
}
```

Statements: declaration with optional initialiser, assignment (`x = e`,
`a[i] = e`), `if`/`else`, `while`, `for (init; cond; step)`, `break`,
`continue`, `return v`, blocks, expression statements.
Comments: `//` and `#`.

Expressions, by precedence (low → high):
`||`, `&&`, `|`, `^`, `&`, `==` `!=`, `<` `<=` `>` `>=`, `<<` `>>`,
`+` `-`, `*` `/` `%`, unary `-` `!` `~`, calls, indexing.
Types: int32 only, two's complement. Division truncates toward zero.

### Builtins

| call | meaning |
| --- | --- |
| `pose_x()` `pose_y()` `pose_dir()` | syscall 6 |
| `scan(dx, dy, which)` | syscall 4; `which`: 0 flags, 1 territory, 2 tail, 3 player |
| `scan_flags(dx,dy)` `scan_owner(dx,dy)` `scan_tail(dx,dy)` `scan_player(dx,dy)` | one word each |
| `scan_into(dx, dy, arr)` | one syscall 4, all four words into `arr[0..3]` |
| `pose_into(arr)` | one syscall 6, `arr[0..2]` = x, y, direction |
| `move()` `turn_left()` `turn_right()` | syscalls 1, 2, 3 |
| `self_id()` `time_left()` `rnd()` | syscalls 5, 7, 8 |
| `grid_w()` `grid_h()` | syscall 9 |
| `is_move_safe(rel)` | `k_is_move_safe`, rel: 0 ahead, 1 left, 2 right |
| `find_home_x()` `find_home_y()` `find_home()` | `k_find_home` |
| `home_into(arr)` | `k_find_home` into `arr[0..1]` |
| `nearest_tail_x()` `nearest_tail_y()` `nearest_tail()` | `k_find_nearest_tail` |
| `tail_into(arr)` | `k_find_nearest_tail` into `arr[0..1]` |
| `player_terr(id)` `player_infected(id)` `player_attacker(id)` `player_alive(id)` | `k_player_info` |
| `player_into(id, arr)` | `k_player_info` into `arr[0..3]` |
| `heal()` `score()` `tail_len(x, y)` | `k_heal`, `k_score`, `k_tail_length` |
| `navigate(tx, ty, sid)` | fast builtin: one tick toward an absolute cell |
| `go(tx, ty, sid)` | hand-speed goto loop: moves across ticks until arrival or a hard block |

Prefer the `*_into` forms: one syscall fills an array that you can read many
times, instead of paying for a syscall per word.

## How it compiles

- One static frame per function (parameters, locals, saved `ra`, temporaries).
  `sp` is set once at `_start`; calls never move it, so there is no recursion
  and no re-entrancy.
- Globals and arrays live in the same frame, because only `.text` is allowed.
- The return value of an expression is in `a0`. `a1`/`a2` carry arguments.
  `t0`–`t1` are scratch. `s0`,`s1`,`s11` are not touched (the library stubs and
  payload code may use them).
- Simple operands (`number`, variable, constant index) load straight into a
  register. Anything else spills to a temporary slot, so nested calls and deep
  expressions stay correct.
- Comparisons in `if`/`while`/`for` become direct conditional branches; no
  0/1 materialisation.
- `main` is emitted first and wrapped: `Lmain: <body> j Lmain`. A `return`
  inside `main` jumps back to `Lmain` instead of returning into the loader.
- Code size and stack size are checked: 4 KiB code (warning), 4000-byte frame
  (hard error).

## Performance notes (important)

The tick budget is 128 cycles, and an instruction only runs if it fits. The
generated code is correct but not tight. A typical per-tick decision in
`bot_fast.k` (one pose, one scan, a few comparisons, one move) costs **~110
cycles**, so a compiled bot moves roughly every second tick and loses to bots
that cut tails at one move per tick. The hand-written `bot.s` needs ~22.

Guidance for strategy work:

1. Keep the per-tick body short: one `pose_into`, one `scan_into`, one `move`.
   Do expensive work (`nearest_tail`, `player_into`, extra scans) every N-th
   tick behind a counter.
2. Do all turns inside one tick (turning is free). Compute the turn count with
   `n = (want - dir) & 3`, then `turn_left()` once for 3, else `turn_right()`
   1–2 times.
3. Cache targets in globals and refresh them only when arriving, instead of
   recomputing mirrored waypoints every tick.
4. Do not call a function twice per tick for the same data; the call overhead
   plus the re-read is what pushes a tick past 128.
5. Measure rather than guess:

```python
import dbgvm, json, pathlib
from arena import Game, frames
trace = frames(json.loads(pathlib.Path('koth/duel529/<id>.json').read_text()))
game = Game(); vm = dbgvm.VM(game, 0); vm.load('bot.bin')
for tick in range(1, 200):
    moves = list(trace[tick]); moves[0] = vm.step(); game.step(moves)
    print(tick, vm.spent)     # 128 means the tick ran out of budget
```

## Known limitations

- No pointers, structs, floats, `switch`, recursion, or function pointers.
- `for`-init may declare a variable, but its scope is the whole function
  (static frames), like all locals.
- Array indices may be any expression; constant indices compile to a single
  load/store, dynamic ones to address arithmetic.
- Globals can only be initialised with constant-ish expressions; they are
  written at `_start`, not in `.data`.
- The comparison-branch and spill-order bugs found by `tests/semtest.py` are
  fixed; run the test after changing codegen.

## Hand-speed `go`

`go(tx, ty, sid)` is the escape hatch for the 128-cycle budget. It is the
hand-written `goto` loop from the proven `bot.s`, emitted as one assembly
routine and called from compiled code. It saves and restores every s-register
it borrows, so compiled globals survive the call, and it moves only when the
cycle budget allows. `bot_route5.k` uses it and reaches **70 cycles/tick**,
versus **65** for the hand-written bot; the pure-compiled movement path was
115-120.

## Tests

`tests/semtest.py` compiles ~50 expressions and control-flow snippets, runs the
real machine code, and compares the values against Python. It covers both
boundaries of every comparison (`4 <= 4`, `4 >= 4`, `3 >= 4`, …), which is how
the comparison-branch bug was caught.

```text
50/50 semantic checks pass
```
