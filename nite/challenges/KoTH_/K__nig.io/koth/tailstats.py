"""Count how often a bot crosses enemy tails and infects opponents."""

import json
import multiprocessing as mp
import pathlib
import sys

import dbgvm
from arena import Game, frames


def _load(replay):
    try:
        return json.loads(pathlib.Path(replay).read_text())
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"cannot read replay {replay}: {exc}") from exc


def one(args):
    binpath, replay, seat = args
    trace = frames(_load(replay))
    game = Game()
    vm = dbgvm.VM(game, seat)
    vm.uc.mem_write(0x10000, pathlib.Path(binpath).read_bytes())
    cross = 0
    caused = 0
    for tick in range(1, 281):
        moves = list(trace[tick])
        moves[seat] = vm.step()
        x, y = moves[seat]
        if 1 <= x <= 26 and 1 <= y <= 26:
            i = y * 28 + x
            t = game.tail[i]
            if t >= 0 and t != seat and not game.infected[t]:
                cross += 1
                before = list(game.infected)
                ended = game.step(moves)
                if game.infected[t] and not before[t]:
                    caused += 1
                if ended:
                    break
                continue
        if game.step(moves):
            break
    return {"replay": replay, "seat": seat, "cross": cross, "caused": caused,
            "land": game.counts[seat], "score": game.scores[seat]}


def main():
    binp = sys.argv[1]
    paths = []
    for name in sys.argv[2:]:
        paths += [str(p) for p in sorted(pathlib.Path(name).glob("*.json"))]
    jobs = [(binp, p, s) for p in paths for s in range(4)]
    with mp.get_context("fork").Pool(8) as pool:
        res = pool.map(one, jobs)
    cross = sum(r["cross"] for r in res)
    caused = sum(r["caused"] for r in res)
    runs = sum(1 for r in res if r["cross"] > 0)
    print(f"{binp}: runs={len(res)} cross={cross} opp_infected_by_us={caused} runs_with_cross={runs}")


if __name__ == "__main__":
    main()
