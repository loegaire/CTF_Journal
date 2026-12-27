import json
import pathlib

import dbgvm
from arena import Game, frames


def run(binary, replay, seat):
    data = json.loads(pathlib.Path(replay).read_text())
    trace = frames(data)
    game = Game()
    vm = dbgvm.VM(game, seat)
    vm.load(binary)
    rows = []
    for tick in range(1, 281):
        moves = list(trace[tick])
        moves[seat] = vm.step()
        game.step(moves)
        rows.append((tick, game.pos[seat], vm.direction,
                     vm.uc.reg_read(dbgvm.UC_RISCV_REG_S2) if False else 0))
    return game, rows


def main():
    replay = sorted(pathlib.Path('duel529').glob('*.json'))[0]
    ga, ra = run('bot_route3.bin', replay, 0)
    gb, rb = run('bot_small.bin', replay, 0)
    for i in range(280):
        if ra[i][1] != rb[i][1]:
            print('first divergence tick', ra[i][0])
            for j in range(max(0, i - 3), min(280, i + 6)):
                print(' ', ra[j][1], rb[j][1])
            break
    print('final land', ga.counts[0], gb.counts[0])


if __name__ == '__main__':
    main()
