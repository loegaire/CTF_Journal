import json
import pathlib

import dbgvm
from arena import Game, frames


def play(binary, replay, seat):
    try:
        data = json.loads(pathlib.Path(replay).read_text())
    except (OSError, json.JSONDecodeError) as err:
        raise SystemExit(f'cannot read replay {replay}: {err}') from None
    trace = frames(data)
    game = Game()
    vm = dbgvm.VM(game, seat)
    vm.load(binary)
    rows = []
    for tick in range(1, 281):
        moves = list(trace[tick])
        moves[seat] = vm.step()
        game.step(moves)
        if tick % 20 == 0:
            rows.append((tick, game.pos[seat], game.counts[seat],
                         sum(1 for t in game.tail if t == seat),
                         game.infected[seat]))
    return game, rows


def main():
    replay = sorted(pathlib.Path('duel529').glob('*.json'))[0]
    for binary in ('bot_route3.bin', 'bot_small.bin'):
        game, rows = play(binary, replay, 0)
        print(binary, 'final', game.counts[0], game.scores[0])
        for row in rows:
            print(' ', row)


if __name__ == '__main__':
    main()
