#!/usr/bin/env python3
"""Semantic tests for kc.py: compile expressions, run them, compare with Python."""

import importlib
import pathlib
import re
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'koth'))

kc = importlib.import_module('kc')

CASES = [
    # arithmetic
    ('3 + 4', 7), ('10 - 3', 7), ('6 * 7', 42), ('20 / 3', 6), ('20 % 3', 2),
    ('-5 + 3', -2), ('2 * -3', -6), ('(2 + 3) * 4', 20), ('100 / -7', -14),
    # bitwise and shifts
    ('6 & 3', 2), ('6 | 3', 7), ('6 ^ 3', 5), ('1 << 5', 32), ('-16 >> 2', -4),
    ('~0', -1),
    # comparisons, both boundary and non-boundary
    ('3 < 4', 1), ('4 < 4', 0), ('4 <= 4', 1), ('5 <= 4', 0),
    ('5 > 4', 1), ('4 > 4', 0), ('4 >= 4', 1), ('3 >= 4', 0),
    ('4 == 4', 1), ('4 == 5', 0), ('4 != 5', 1), ('4 != 4', 0),
    ('-1 < 0', 1), ('0 > -1', 1), ('-3 >= -3', 1), ('-4 >= -3', 0),
    # logical operators
    ('1 && 0', 0), ('1 && 2', 1), ('0 || 3', 1), ('0 || 0', 0),
    ('!0', 1), ('!5', 0),
    # nested and mixed
    ('(3 < 4) && (5 > 4)', 1), ('(3 > 4) || (5 > 4)', 1),
    ('1 + 2 * 3 - 4 / 2', 5),
]

CONTROL_CASES = [
    ('if_else', 'if (1) { r = 11; } else { r = 22; }', 11),
    ('if_else_false', 'if (0) { r = 11; } else { r = 22; }', 22),
    ('while_sum', 'int i = 0; int s = 0; while (i < 5) { s = s + i; i = i + 1; } r = s;', 10),
    ('for_sum', 'int s = 0; for (int i = 0; i < 5; i = i + 1) { s = s + i; } r = s;', 10),
    ('break', 'int i = 0; while (1) { i = i + 1; if (i == 3) { break; } } r = i;', 3),
    ('continue', 'int i = 0; int s = 0; while (i < 5) { i = i + 1; if (i == 3) { continue; } s = s + i; } r = s;', 12),
    ('nested_if', 'if (1) { if (0) { r = 1; } else { r = 2; } }', 2),
]

FUNC_CASES = '''
int helper_add(int a, int b) {
    return a + b;
}

int helper_max(int a, int b) {
    if (a > b) { return a; }
    return b;
}

int helper_fact(int n) {
    int r = 1;
    while (n > 1) { r = r * n; n = n - 1; }
    return r;
}
'''


def build_source(exprs, control):
    lines = ['int res[' + str(len(exprs) + len(control)) + '];', 'int r;', FUNC_CASES, 'void main() {']
    for index, (expr, _expected) in enumerate(exprs):
        lines.append(f'    res[{index}] = {expr};')
    base = len(exprs)
    for offset, (_name, stmt, _expected) in enumerate(control):
        lines.append('    r = 0;')
        lines.append('    ' + stmt)
        lines.append(f'    res[{base + offset}] = r;')
    lines.append(f'    res[{base + len(control)}] = helper_add(20, 22);')
    lines.append(f'    res[{base + len(control) + 1}] = helper_max(3, 9);')
    lines.append(f'    res[{base + len(control) + 2}] = helper_fact(5);')
    lines.append('    while (1) { }')
    lines.append('}')
    return '\n'.join(lines) + '\n'


def run(binary, words):
    dbgvm = importlib.import_module('dbgvm')
    arena = importlib.import_module('arena')
    game = arena.Game()
    vm = dbgvm.VM(game, 0)
    vm.load(str(binary))
    # the test body is longer than one tick's 128 cycles; keep ticking until
    # the program reaches its trailing ``while (1) { }``.
    for _ in range(60):
        vm.step()
    asm = pathlib.Path(str(binary).replace('.bin', '.s')).read_text()
    match = re.search(r'addi sp, sp, -(\d+)', asm)
    if match is None:
        raise SystemExit('could not find the stack frame in the generated assembly')
    sp = dbgvm.STACK_TOP - int(match.group(1))
    base = sp + kc.IO_WORDS * 4
    data = vm.uc.mem_read(base, 4 * words)
    return list(struct.unpack(f'<{words}I', bytes(data)))


def main():
    total = len(CASES) + len(CONTROL_CASES)
    src = pathlib.Path(HERE / 'semantics.k')
    src.write_text(build_source(CASES, CONTROL_CASES))
    binary = kc.build(src, HERE / 'semantics', quiet=True)
    expected_count = len(CASES) + len(CONTROL_CASES) + 3
    got = run(binary, expected_count)
    expected = [value for _expr, value in CASES] + [value for _n, _s, value in CONTROL_CASES]
    expected += [42, 9, 120]
    failures = []
    for index, want in enumerate(expected):
        value = got[index]
        if value >= 2 ** 31:
            value -= 2 ** 32
        if value != want:
            label = CASES[index][0] if index < len(CASES) else (
                CONTROL_CASES[index - len(CASES)][0] if index < total else 'function call')
            failures.append((index, label, want, value))
    print(f'{len(expected) - len(failures)}/{len(expected)} semantic checks pass')
    for index, label, want, value in failures:
        print(f'  FAIL [{index}] {label}: want {want}, got {value}')
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
