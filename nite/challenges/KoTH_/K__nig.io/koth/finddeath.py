import json
import pathlib

import dbgvm
from arena import Game, frames


def main():
    binary = 'bot_route5.bin'
    replays = sorted(pathlib.Path('replays_more').glob('*.json'))
    for replay in replays:
        try:
            data = json.loads(replay.read_text())
        except (OSError, json.JSONDecodeError) as err:
            raise SystemExit(f'cannot read replay {replay}: {err}') from None
        trace = frames(data)
        for seat in range(4):
            game = Game()
            vm = dbgvm.VM(game, seat)
            vm.load(binary)
            died = None
            for tick in range(1, 281):
                moves = list(trace[tick])
                moves[seat] = vm.step()
                game.step(moves)
                if not game.alive[seat]:
                    died = tick
                    break
            if died is not None:
                print(replay.name, 'seat', seat, 'died tick', died,
                      'pos', game.pos[seat], 'counts', game.counts)
                return


if __name__ == '__main__':
    main()
