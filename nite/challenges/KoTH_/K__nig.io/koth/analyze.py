"""Replay a bot in the arena model and log infections, captures and land."""

import json
import pathlib
import sys

import dbgvm
from arena import Game, frames


def _load(replay):
    try:
        return json.loads(pathlib.Path(replay).read_text())
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"cannot read replay {replay}: {exc}") from exc


def run(binpath, replay, seat):
    trace = frames(_load(replay))
    game = Game()
    vm = dbgvm.VM(game, seat)
    vm.uc.mem_write(0x10000, pathlib.Path(binpath).read_bytes())
    events = []
    for tick in range(1, 281):
        before_inf = game.infected[seat]
        before_count = game.counts[seat]
        moves = list(trace[tick])
        moves[seat] = vm.step()
        ended = game.step(moves)
        if not before_inf and game.infected[seat]:
            x, y = game.pos[seat]
            i = y * 28 + x
            if game.tail[i] == seat:
                cause = "own-tail"
            elif game.land[i] >= 0 and game.land[i] != seat:
                cause = "enemy-land"
            else:
                cause = "unknown"
            events.append(("infect", tick, (x, y), cause, game.land[i], game.tail[i]))
        if game.counts[seat] > before_count:
            events.append(("capture", tick, game.counts[seat]))
        if ended:
            break
    return {
        "replay": replay,
        "seat": seat,
        "score": game.scores[seat],
        "land": game.counts[seat],
        "alive": game.alive[seat],
        "events": events,
        "final_tick": game.tick,
    }


def main():
    binp = sys.argv[1]
    base = sys.argv[2] if len(sys.argv) > 2 else "live.bin"
    replay = sys.argv[3] if len(sys.argv) > 3 else None
    paths = [pathlib.Path(replay)] if replay else sorted(pathlib.Path(base).glob("*.json"))
    for p in paths:
        for s in range(4):
            r = run(binp, str(p), s)
            events = r["events"]
            inf = [(e[1], e[3], e[5]) for e in events if e[0] == "infect"]
            cap = [(e[1], e[2]) for e in events if e[0] == "capture"]
            print(
                f"{p.name} seat{s} score={r['score']} land={r['land']} "
                f"end={r['final_tick']} infects={inf} captures={cap}"
            )


if __name__ == "__main__":
    main()
