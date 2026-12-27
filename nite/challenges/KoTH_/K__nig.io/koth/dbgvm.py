"""Local RV32IM harness for König.io bots.

Runs the real machine code under Unicorn with the published 128-cycle tick
budget and implements syscalls 1-9 plus the library calls through the stubs in
libfull.s (ecall numbers 100-104).
"""

import pathlib
import struct

from unicorn import UC_ARCH_RISCV, UC_HOOK_CODE, UC_MODE_RISCV32
from unicorn.riscv_const import (
    UC_RISCV_REG_A0,
    UC_RISCV_REG_A1,
    UC_RISCV_REG_A2,
    UC_RISCV_REG_A7,
    UC_RISCV_REG_PC,
    UC_RISCV_REG_SP,
)
from unicorn.unicorn import Uc, UcError

from arena import Game

CODE = 0x10000
CODE_SIZE = 4096
STACK = 0x20000
STACK_SIZE = 4096
STACK_TOP = STACK + STACK_SIZE

# documented cycle costs
CALL_COST = {4: 8, 100: 0, 101: 24, 102: 16, 103: 24, 104: 0}

DIRS = [(0, -1), (1, 0), (0, 1), (-1, 0)]


class VM:
    def __init__(self, game: Game, seat: int, verbose: bool = False):
        self.game = game
        self.seat = seat
        self.verbose = verbose
        self.uc = Uc(UC_ARCH_RISCV, UC_MODE_RISCV32)
        self.uc.mem_map(CODE, CODE_SIZE)
        self.uc.mem_map(STACK, STACK_SIZE)
        self.uc.reg_write(UC_RISCV_REG_PC, CODE)
        self.uc.reg_write(UC_RISCV_REG_SP, STACK_TOP)
        self.direction = 3 if seat & 1 else 1
        self.calls = []
        self.freeze = 0
        self.budget = 128
        self.spent = 0
        self.move = game.pos[seat]
        self.uc.hook_add(UC_HOOK_CODE, self.hook)

    # -- helpers
    def load(self, binary):
        data = pathlib.Path(binary).read_bytes() if isinstance(binary, str) else binary
        self.uc.mem_write(CODE, data)

    def _charge(self, cost):
        if self.budget < cost:
            return False
        self.budget -= cost
        self.spent += cost
        return True

    def _move_target(self, direction):
        x, y = self.game.pos[self.seat]
        dx, dy = DIRS[direction]
        return (x + dx, y + dy)

    # -- the instruction hook
    def hook(self, uc, address, size, user):
        word = int.from_bytes(uc.mem_read(address, 4), 'little')
        opcode = word & 0x7f
        cost = 2 if opcode in (3, 35) else 1
        if opcode == 0x33 and (word >> 25) == 1:          # mul/div/rem
            cost = 8 if (word >> 12) & 7 >= 4 else 3
        if opcode == 0x73:                                 # ecall
            cost = CALL_COST.get(uc.reg_read(UC_RISCV_REG_A7), 4)
        if not self._charge(cost):
            uc.emu_stop()
            return
        if opcode != 0x73:
            return
        self._syscall(uc, address)

    # -- system calls
    def _syscall(self, uc, address):
        number = uc.reg_read(UC_RISCV_REG_A7)
        self.calls.append(number)
        x, y = self.game.pos[self.seat]

        if number == 1:
            self.move = self._move_target(self.direction)
            uc.reg_write(UC_RISCV_REG_PC, address + 4)
            uc.emu_stop()
            return
        if number in (2, 3):
            self.direction = (self.direction + (1 if number == 3 else -1)) % 4
        elif number in (6, 9):
            out = uc.reg_read(UC_RISCV_REG_A0)
            values = (x, y, self.direction) if number == 6 else (28, 28)
            uc.mem_write(out, struct.pack('<' + 'I' * len(values), *values))
            uc.reg_write(UC_RISCV_REG_A0, 1)
        elif number == 4:
            self._scan(uc)
        elif number == 5:
            uc.reg_write(UC_RISCV_REG_A0, self.seat)
        elif number == 7:
            uc.reg_write(UC_RISCV_REG_A0, 280 - self.game.tick)
        elif number in CALL_COST:
            self._library(uc, number)
        else:
            raise AssertionError(f'unsupported ecall {number}')
        uc.reg_write(UC_RISCV_REG_PC, address + 4)

    def _scan(self, uc):
        dx = _signed(uc.reg_read(UC_RISCV_REG_A0))
        dy = _signed(uc.reg_read(UC_RISCV_REG_A1))
        out = uc.reg_read(UC_RISCV_REG_A2)
        x, y = self.game.pos[self.seat]
        xx, yy = x + dx, y + dy
        flags = owner = tail = player = -1
        flags = 0
        if abs(dx) <= 3 and abs(dy) <= 3:
            if not (1 <= xx <= 26 and 1 <= yy <= 26):
                flags = 1
            else:
                index = yy * 28 + xx
                owner = self.game.land[index]
                tail = self.game.tail[index]
                player = next((q for q in range(4)
                               if self.game.alive[q] and self.game.pos[q] == (xx, yy)), -1)
                flags = ((2 if owner >= 0 else 0) | (4 if tail >= 0 else 0) |
                         (8 if player >= 0 else 0))
        uc.mem_write(out, struct.pack('<4I', flags, owner & 0xffffffff,
                                      tail & 0xffffffff, player & 0xffffffff))
        uc.reg_write(UC_RISCV_REG_A0, int(0 <= xx < 28 and 0 <= yy < 28))

    def _library(self, uc, number):
        me = self.seat
        a0 = uc.reg_read(UC_RISCV_REG_A0)
        a1 = uc.reg_read(UC_RISCV_REG_A1)

        if number == 100:                                   # k_heal
            if self.game.infected[me]:
                self.game.infected[me] = False
                self.freeze = 4
                uc.reg_write(UC_RISCV_REG_A0, 1)
                uc.reg_write(UC_RISCV_REG_PC, uc.reg_read(UC_RISCV_REG_PC) + 4)
                uc.emu_stop()
                return
            uc.reg_write(UC_RISCV_REG_A0, 0)
        elif number == 101:                                 # k_player_info
            uc.mem_write(a1, struct.pack('<4I', self.game.counts[me],
                                         1 if self.game.infected[me] else 0,
                                         0xffffffff, 0xffffffff))
            uc.reg_write(UC_RISCV_REG_A0, 1)
        elif number == 102:                                 # k_find_home
            best = _nearest((i % 28, i // 28) for i, o in enumerate(self.game.land)
                            if o == me)
            self._write_point(uc, a0, best)
        elif number == 103:                                 # k_find_nearest_tail
            best = _nearest((i % 28, i // 28) for i, t in enumerate(self.game.tail)
                            if t >= 0 and t != me and self.game.alive[t])
            self._write_point(uc, a0, best)
        elif number == 104:                                 # k_is_move_safe
            rel = a0
            direction = (self.direction + (1 if rel == 2 else -1 if rel == 1 else 0)) % 4
            dx, dy = DIRS[direction]
            x, y = self.game.pos[me]
            xx, yy = x + dx, y + dy
            safe = 1
            if not (1 <= xx <= 26 and 1 <= yy <= 26):
                safe = 0
            else:
                index = yy * 28 + xx
                if self.game.land[index] >= 0 and self.game.land[index] != me:
                    safe = 0
                if self.game.tail[index] == me:
                    safe = 0
                if any(q != me and self.game.alive[q] and self.game.pos[q] == (xx, yy)
                       for q in range(4)):
                    safe = 0
            uc.reg_write(UC_RISCV_REG_A0, safe)

    def _write_point(self, uc, out, point):
        if point is None:
            uc.mem_write(out, struct.pack('<2I', 0xffffffff, 0xffffffff))
            uc.reg_write(UC_RISCV_REG_A0, 0)
        else:
            uc.mem_write(out, struct.pack('<2I', point[0], point[1]))
            uc.reg_write(UC_RISCV_REG_A0, 1)

    # -- one tick
    def step(self):
        if self.freeze > 0:
            self.freeze -= 1
            return self.game.pos[self.seat]
        self.budget = 128
        self.spent = 0
        self.move = self.game.pos[self.seat]
        try:
            self.uc.emu_start(self.uc.reg_read(UC_RISCV_REG_PC), CODE + CODE_SIZE,
                              count=4096)
        except UcError as err:
            raise RuntimeError(f'fault at 0x{self.uc.reg_read(UC_RISCV_REG_PC):x}: {err}') from None
        return self.move


def _signed(value):
    return value if value < 2 ** 31 else value - 2 ** 32


def _nearest(points):
    best = None
    for point in points:
        if best is None or point < best:
            best = point
    return best
