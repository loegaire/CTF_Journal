import json
import pathlib

import dbgvm
from arena import Game, frames
from unicorn.riscv_const import (
    UC_RISCV_REG_PC,
    UC_RISCV_REG_S2,
    UC_RISCV_REG_S3,
)

REPLAY = pathlib.Path('replays_more/6b1c0505c2174007.json')
SEAT = 1
BINARY = 'bot_route5.bin'


def main():
    try:
        trace = frames(json.loads(REPLAY.read_text()))
    except (OSError, json.JSONDecodeError) as err:
        raise SystemExit(f'cannot read {REPLAY}: {err}') from None
    game = Game()
    vm = dbgvm.VM(game, SEAT)
    vm.load(BINARY)
    history = []
    for tick in range(1, 281):
        moves = list(trace[tick])
        moves[SEAT] = vm.step()
        history.append((tick, game.pos[SEAT], vm.direction,
                        vm.uc.reg_read(UC_RISCV_REG_S2),
                        vm.uc.reg_read(UC_RISCV_REG_S3),
                        vm.uc.reg_read(UC_RISCV_REG_PC)))
        game.step(moves)
        if not game.alive[SEAT]:
            print('died at', tick, 'counts', game.counts)
            for row in history[-25:]:
                print(' tick', row[0], 'pos', row[1], 'dir', row[2],
                      's2', row[3], 's3', row[4], 'pc', hex(row[5]))
            return
    print('survived, counts', game.counts)


if __name__ == '__main__':
    main()
