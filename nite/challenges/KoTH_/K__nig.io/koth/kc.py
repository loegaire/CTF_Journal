#!/usr/bin/env python3
"""kc.py - a tiny compiler for König.io bots.

C-like language -> RV32IM assembly for the König.io bot ABI (.text only).

    python3 kc.py bot.k                  # write bot.s
    python3 kc.py bot.k --build          # bot.s, bot.o, bot.elf, bot.bin
    KC_HARNESS=../koth python3 kc.py bot.k --eval ../koth/duel529

Language
    int g = 3;                  global (kept in the stack frame, no .data allowed)
    int a[16];                  global array
    void helper(int x) { ... }  function, up to 4 args, no recursion
    void main() { ... }         entry point; the body is wrapped in an endless loop

    if (c) {...} else {...}
    while (c) {...}             break / continue
    for (init; c; step) {...}
    x = expr;  a[i] = expr;
    return v;
    payload is_move_safe() { return 1; }    -> konig_payload_for_k_is_move_safe

Builtins
    pose_x() pose_y() pose_dir()
    scan(dx, dy, which)          which: 0 flags, 1 territory, 2 tail, 3 player
    scan_flags(dx,dy) scan_owner(dx,dy) scan_tail(dx,dy) scan_player(dx,dy)
    move() turn_left() turn_right()
    self_id() time_left() rnd()
    grid_w() grid_h()
    is_move_safe(rel)            rel: 0 ahead, 1 left, 2 right
    find_home_x() find_home_y() find_home()
    nearest_tail_x() nearest_tail_y() nearest_tail()
    player_terr(id) player_infected(id) player_attacker(id) player_alive(id)
    heal() score()
    tail_len(x, y)

Limitations
    ints only, no pointers, no recursion (each call shares one static frame),
    and a function must not be called from two nesting levels at once.
"""

import argparse
import importlib
import pathlib
import subprocess
import sys

KEYWORDS = {'int', 'void', 'if', 'else', 'while', 'for', 'return', 'break',
            'continue', 'payload'}

IO_WORDS = 16            # scratch buffer shared by every syscall with out params
MAX_STACK_WORDS = 1000   # 4000 bytes, under the 4 KiB stack limit


# ------------------------------------------------------------------ lexer

class Tok:
    __slots__ = ('kind', 'val', 'line')

    def __init__(self, kind, val, line):
        self.kind, self.val, self.line = kind, val, line


def lex(src):
    toks, i, line, n = [], 0, 1, len(src)
    while i < n:
        c = src[i]
        if c == '\n':
            line += 1
            i += 1
        elif c in ' \t\r':
            i += 1
        elif c == '#' or src[i:i + 2] == '//':
            while i < n and src[i] != '\n':
                i += 1
        elif c.isdigit():
            start = i
            while i < n and (src[i].isalnum() or src[i] in 'xX'):
                i += 1
            toks.append(Tok('num', int(src[start:i], 0), line))
        elif c.isalpha() or c == '_':
            start = i
            while i < n and (src[i].isalnum() or src[i] == '_'):
                i += 1
            word = src[start:i]
            toks.append(Tok('kw' if word in KEYWORDS else 'id', word, line))
        elif src[i:i + 2] in ('==', '!=', '<=', '>=', '&&', '||', '<<', '>>'):
            toks.append(Tok('op', src[i:i + 2], line))
            i += 2
        elif c in '+-*/%(){}[];,<>=!&|^~':
            toks.append(Tok('op', c, line))
            i += 1
        else:
            raise SyntaxError(f'line {line}: unexpected character {c!r}')
    toks.append(Tok('eof', None, line))
    return toks


# ----------------------------------------------------------------- parser

BINPREC = [('||',), ('&&',), ('|',), ('^',), ('&',),
           ('==', '!='), ('<', '<=', '>', '>='), ('<<', '>>'),
           ('+', '-'), ('*', '/', '%')]


class Parser:
    def __init__(self, toks):
        self.t = toks
        self.p = 0

    def peek(self, k=0):
        return self.t[self.p + k]

    def next(self):
        tok = self.t[self.p]
        self.p += 1
        return tok

    def expect(self, val):
        tok = self.next()
        if tok.val != val:
            raise SyntaxError(f'line {tok.line}: expected {val!r}, got {tok.val!r}')
        return tok

    def accept(self, val):
        if self.peek().val == val:
            self.p += 1
            return True
        return False

    def parse_unit(self):
        out = []
        while self.peek().kind != 'eof':
            out.append(self.parse_decl())
        return out

    def parse_decl(self):
        is_payload = self.accept('payload')
        typ = self.next()
        if typ.val not in ('int', 'void'):
            raise SyntaxError(f'line {typ.line}: expected int or void')
        name = self.next()
        if name.kind != 'id':
            raise SyntaxError(f'line {name.line}: expected a name')
        if self.accept('('):
            params = []
            if not self.accept(')'):
                while True:
                    self.next()                     # type
                    params.append(self.next().val)  # name
                    if self.accept(','):
                        continue
                    self.expect(')')
                    break
            body = self.parse_block()
            return ('func', name.val, params, body, typ.val == 'void', is_payload)
        items = []
        while True:
            size = None
            if self.accept('['):
                size = self.parse_expr()
                self.expect(']')
            init = None
            if self.accept('='):
                if self.accept('{'):
                    values = []
                    if not self.accept('}'):
                        while True:
                            values.append(self.parse_expr())
                            if self.accept(','):
                                continue
                            self.expect('}')
                            break
                    init = ('list', values)
                else:
                    init = self.parse_expr()
            items.append((name.val, size, init))
            if self.accept(','):
                name = self.next()
                continue
            self.expect(';')
            return ('gdecl', items)

    def parse_block(self):
        self.expect('{')
        stmts = []
        while not self.accept('}'):
            stmts.append(self.parse_stmt())
        return ('block', stmts)

    def parse_stmt(self):
        tok = self.peek()
        if tok.val == '{':
            return self.parse_block()
        if tok.val == 'int':
            node = self.parse_local()
            self.expect(';')
            return node
        if tok.val == 'if':
            self.next()
            self.expect('(')
            cond = self.parse_expr()
            self.expect(')')
            then = self.parse_stmt()
            other = self.parse_stmt() if self.accept('else') else None
            return ('if', cond, then, other)
        if tok.val == 'while':
            self.next()
            self.expect('(')
            cond = self.parse_expr()
            self.expect(')')
            return ('while', cond, self.parse_stmt())
        if tok.val == 'for':
            self.next()
            self.expect('(')
            if self.accept(';'):
                init = None
            elif self.peek().val == 'int':
                init = self.parse_local()
                self.expect(';')
            else:
                init = self.parse_simple_stmt()
                self.expect(';')
            cond = None
            if not self.accept(';'):
                cond = self.parse_expr()
                self.expect(';')
            if self.accept(')'):
                step = None
            else:
                step = self.parse_simple_stmt()
                self.expect(')')
            return ('for', init, cond, step, self.parse_stmt())
        if tok.val == 'return':
            self.next()
            val = None if self.accept(';') else self.parse_expr()
            if val is not None:
                self.expect(';')
            return ('return', val)
        if tok.val == 'break':
            self.next()
            self.expect(';')
            return ('break',)
        if tok.val == 'continue':
            self.next()
            self.expect(';')
            return ('continue',)
        if tok.val == ';':
            self.next()
            return ('block', [])
        stmt = self.parse_simple_stmt()
        self.expect(';')
        return stmt

    def parse_local(self):
        self.expect('int')
        name = self.next().val
        size = None
        if self.accept('['):
            size = self.parse_expr()
            self.expect(']')
        init = self.parse_expr() if self.accept('=') else None
        return ('local', name, size, init)

    def parse_simple_stmt(self):
        lhs = self.parse_expr()
        if self.accept('='):
            rhs = self.parse_expr()
            return ('assign', lhs, rhs)
        return ('expr', lhs)

    def parse_expr(self):
        return self.parse_bin(0)

    def parse_bin(self, level):
        if level >= len(BINPREC):
            return self.parse_unary()
        left = self.parse_bin(level + 1)
        while True:
            tok = self.peek()
            if tok.kind == 'op' and tok.val in BINPREC[level]:
                self.next()
                left = ('bin', tok.val, left, self.parse_bin(level + 1))
            else:
                return left

    def parse_unary(self):
        tok = self.peek()
        if tok.val in ('-', '!', '~'):
            self.next()
            return ('un', tok.val, self.parse_unary())
        return self.parse_postfix()

    def parse_postfix(self):
        node = self.parse_primary()
        while True:
            if self.accept('('):
                args = []
                if not self.accept(')'):
                    while True:
                        args.append(self.parse_expr())
                        if self.accept(','):
                            continue
                        self.expect(')')
                        break
                node = ('call', node, args)
            elif self.accept('['):
                idx = self.parse_expr()
                self.expect(']')
                node = ('index', node, idx)
            else:
                return node

    def parse_primary(self):
        tok = self.next()
        if tok.kind == 'num':
            return ('num', tok.val)
        if tok.kind == 'id':
            return ('id', tok.val)
        if tok.val == '(':
            node = self.parse_expr()
            self.expect(')')
            return node
        raise SyntaxError(f'line {tok.line}: unexpected {tok.val!r}')


# ---------------------------------------------------------------- codegen

class Func:
    """One static frame: params, locals, a saved ra, and expression temporaries."""

    def __init__(self, name, params, void, is_main=False):
        self.name, self.params, self.void, self.is_main = name, params, void, is_main
        self.base = 0
        self.ra_slot = 0
        self.slots = {}
        self.next_slot = 0
        self.tmp = 0
        self.size = 0


class Compiler:
    def __init__(self, decls):
        self.decls = decls
        self.lines = []
        self.globals = {}
        self.funcs = []
        self.by_name = {}
        self.label_no = 0
        self.loops = []
        self.next_base = IO_WORDS
        self.gvar_inits = []
        self.cur = Func('__init', [], True)
        self.init_func = self.cur
        self.reg_globals = {}   # name -> s-register
        self.reg_inits = []     # (register, initial value)
        self.uses_nav = False
        self.uses_go = False

    # -- emit
    def emit(self, *lines):
        for line in lines:
            self.lines.append('    ' + line)

    def label(self, name):
        self.lines.append(name + ':')

    def new_label(self, tag='L'):
        self.label_no += 1
        return f'{tag}{self.label_no}'

    # -- layout
    def layout(self):
        for decl in self.decls:
            if decl[0] == 'gdecl':
                for name, size, init in decl[1]:
                    count = 1
                    if size is not None:
                        if size[0] != 'num':
                            raise SyntaxError('global array size must be a constant')
                        count = max(1, int(size[1]))
                    base = self.next_base
                    self.globals[name] = (base, count)
                    self.next_base += count
                    if init is not None:
                        if init[0] == 'list':
                            for index, value in enumerate(init[1]):
                                if index >= count:
                                    raise SyntaxError(f'{name}[{index}] is past the end')
                                self.gvar_inits.append((base + index, value))
                        else:
                            self.gvar_inits.append((base, init))
            else:
                _, name, params, body, void, is_payload = decl
                self.funcs.append((name, params, body, void, is_payload))
        # a frame for global initialisers
        self.init_func.base = self.next_base
        self.init_func.ra_slot = 0
        self.next_base += 8
        for name, params, body, _void, _payload in self.funcs:
            func = Func(name, params, _void, is_main=(name == 'main'))
            self.by_name[name] = func
            self.cur = func
            for pname in params:
                func.slots[pname] = (func.next_slot, 1)
                func.next_slot += 1
            self.collect_locals(body)
            func.base = self.next_base
            func.ra_slot = func.next_slot
            func.size = func.next_slot + 1 + 4
            self.next_base += func.size
        self.allocate_registers()
        self.cur = self.init_func

    def count_uses(self, node, counts):
        if isinstance(node, tuple):
            if node and node[0] == 'id':
                counts[node[1]] = counts.get(node[1], 0) + 1
            for item in node:
                if isinstance(item, (tuple, list)):
                    self.count_uses(item, counts)
        elif isinstance(node, list):
            for item in node:
                self.count_uses(item, counts)

    def allocate_registers(self):
        """Keep the hottest scalar globals in callee-saved s-registers."""
        counts = {}
        for decl in self.decls:
            if decl[0] == 'func':
                self.count_uses(decl[3], counts)
        candidates = []
        for name, (offset, length) in self.globals.items():
            if length != 1:
                continue
            init = None
            for index, node in self.gvar_inits:
                if index == offset:
                    init = node
            if init is not None and init[0] != 'num':
                continue
            candidates.append((counts.get(name, 0), name, init))
        candidates.sort(reverse=True)
        for slot, (count, name, init) in enumerate(candidates[:9]):
            if count == 0:
                break
            register = f's{2 + slot}'
            self.reg_globals[name] = register
            self.reg_inits.append((register, init))

    def collect_locals(self, node):
        kind = node[0]
        if kind == 'block':
            for stmt in node[1]:
                self.collect_locals(stmt)
        elif kind == 'local':
            _, name, size, _init = node
            count = 1
            if size is not None:
                if size[0] != 'num':
                    raise SyntaxError('array size must be a constant')
                count = max(1, int(size[1]))
            if name not in self.cur.slots:
                self.cur.slots[name] = (self.cur.next_slot, count)
                self.cur.next_slot += count
        elif kind == 'if':
            self.collect_locals(node[2])
            if node[3] is not None:
                self.collect_locals(node[3])
        elif kind == 'while':
            self.collect_locals(node[2])
        elif kind == 'for':
            if node[1] is not None:
                self.collect_locals(node[1])
            self.collect_locals(node[4])

    # -- addresses
    def slot_addr(self, name):
        func = self.cur
        if name in func.slots:
            return 4 * (func.base + func.slots[name][0])
        if name in self.globals:
            return 4 * self.globals[name][0]
        raise SyntaxError(f'unknown variable {name!r}')

    def array_base(self, name):
        func = self.cur
        if name in func.slots:
            return 4 * (func.base + func.slots[name][0])
        if name in self.globals:
            return 4 * self.globals[name][0]
        raise SyntaxError(f'unknown array {name!r}')

    def push_tmp(self):
        func = self.cur
        offset = 4 * (func.base + func.ra_slot + 1 + func.tmp)
        func.tmp += 1
        if func.ra_slot + 1 + func.tmp > func.size:
            raise SystemExit(f'{func.name}: expression too deep, raise the +4 temp reserve')
        return offset

    def pop_tmp(self):
        self.cur.tmp -= 1

    def is_leaf(self, node):
        return (node[0] in ('num', 'id') or
                (node[0] == 'index' and node[2][0] == 'num'))

    def gen_into(self, reg, node):
        # Value of node in reg, without a memory round trip when it is simple.
        kind = node[0]
        if kind == 'num':
            value = int(node[1])
            if -2048 <= value <= 2047:
                self.emit(f'li {reg}, {value}')
            else:
                self.emit(f'lui {reg}, {value >> 12}', f'addi {reg}, {reg}, {value & 0xfff}')
            return
        if kind == 'id':
            if node[1] in self.cur.slots:
                self.emit(f'lw {reg}, {4 * (self.cur.base + self.cur.slots[node[1]][0])}(sp)')
            elif node[1] in self.reg_globals:
                source = self.reg_globals[node[1]]
                if source != reg:
                    self.emit(f'mv {reg}, {source}')
            else:
                self.emit(f'lw {reg}, {self.slot_addr(node[1])}(sp)')
            return
        if kind == 'index' and node[2][0] == 'num':
            base = self.array_base(node[1][1])
            self.emit(f'lw {reg}, {base + 4 * int(node[2][1])}(sp)')
            return
        self.gen_expr(node)
        if reg != 'a0':
            self.emit(f'mv {reg}, a0')

    # -- expressions: result in a0
    def gen_expr(self, node):
        kind = node[0]
        if kind == 'num':
            value = int(node[1])
            if -2048 <= value <= 2047:
                self.emit(f'li a0, {value}')
            else:
                self.emit(f'lui a0, {value >> 12}', f'addi a0, a0, {value & 0xfff}')
        elif kind == 'id':
            if node[1] in self.cur.slots:
                self.emit(f'lw a0, {4 * (self.cur.base + self.cur.slots[node[1]][0])}(sp)')
            elif node[1] in self.reg_globals:
                self.emit(f'mv a0, {self.reg_globals[node[1]]}')
            else:
                self.emit(f'lw a0, {self.slot_addr(node[1])}(sp)')
        elif kind == 'index':
            if node[1][0] != 'id':
                raise SyntaxError('only named arrays can be indexed')
            base = self.array_base(node[1][1])
            if node[2][0] == 'num':
                self.emit(f'lw a0, {base + 4 * int(node[2][1])}(sp)')
                return
            self.gen_expr(node[2])
            self.emit('slli a0, a0, 2', f'addi a0, a0, {base}', 'add a0, a0, sp', 'lw a0, 0(a0)')
        elif kind == 'un':
            self.gen_expr(node[2])
            op = node[1]
            self.emit({' -': 'sub a0, zero, a0'}.get(' ' + op, {'!': 'seqz a0, a0',
                                                              '~': 'xori a0, a0, -1',
                                                              '-': 'sub a0, zero, a0'}[op]))
        elif kind == 'bin':
            self.gen_bin(node)
        elif kind == 'call':
            self.gen_call(node)
        elif kind == 'assign':
            self.gen_assign(node[1], node[2])
        else:
            raise SyntaxError(f'bad expression node {kind}')

    def gen_bin(self, node):
        op = node[1]
        if op in ('&&', '||'):
            done = self.new_label('Lbool')
            self.gen_expr(node[2])
            if op == '&&':
                self.emit(f'beqz a0, {done}')
                self.gen_expr(node[3])
                self.emit('snez a0, a0')
            else:
                self.emit(f'bnez a0, {done}')
                self.gen_expr(node[3])
                self.emit('snez a0, a0')
            self.label(done)
            return
        simple = self.is_leaf(node[2]) and self.is_leaf(node[3])
        if simple:
            self.gen_into('t0', node[2])
            self.gen_expr(node[3])
        else:
            save = self.push_tmp()
            self.gen_expr(node[2])
            self.emit(f'sw a0, {save}(sp)')
            self.gen_expr(node[3])
            self.emit(f'lw t0, {save}(sp)')
            self.pop_tmp()
        table = {
            '+': ['add a0, t0, a0'],
            '-': ['sub a0, t0, a0'],
            '*': ['mul a0, t0, a0'],
            '/': ['div a0, t0, a0'],
            '%': ['rem a0, t0, a0'],
            '&': ['and a0, t0, a0'],
            '|': ['or a0, t0, a0'],
            '^': ['xor a0, t0, a0'],
            '<<': ['sll a0, t0, a0'],
            '>>': ['sra a0, t0, a0'],
            '<': ['slt a0, t0, a0'],
            '>': ['slt a0, a0, t0'],
            '<=': ['slt a0, a0, t0', 'xori a0, a0, 1'],
            '>=': ['slt a0, t0, a0', 'xori a0, a0, 1'],
            '==': ['sub a0, t0, a0', 'seqz a0, a0'],
            '!=': ['sub a0, t0, a0', 'snez a0, a0'],
        }
        if op not in table:
            raise SyntaxError(f'bad operator {op!r}')
        self.emit(*table[op])

    def gen_assign(self, lhs, rhs):
        if lhs[0] == 'id':
            self.gen_expr(rhs)
            if lhs[1] in self.cur.slots:
                self.emit(f'sw a0, {4 * (self.cur.base + self.cur.slots[lhs[1]][0])}(sp)')
            elif lhs[1] in self.reg_globals:
                self.emit(f'mv {self.reg_globals[lhs[1]]}, a0')
            else:
                self.emit(f'sw a0, {self.slot_addr(lhs[1])}(sp)')
        elif lhs[0] == 'index':
            base = self.array_base(lhs[1][1])
            if lhs[2][0] == 'num':
                self.gen_expr(rhs)
                self.emit(f'sw a0, {base + 4 * int(lhs[2][1])}(sp)')
                return
            save = self.push_tmp()
            self.gen_expr(lhs[2])
            self.emit('slli a0, a0, 2', f'addi a0, a0, {base}', 'add t0, a0, sp',
                      f'sw t0, {save}(sp)')
            self.gen_expr(rhs)
            self.emit(f'lw t0, {save}(sp)', 'sw a0, 0(t0)')
            self.pop_tmp()
        else:
            raise SyntaxError('invalid assignment target')

    def gen_args(self, args, regs=('a0', 'a1', 'a2')):
        if args and all(a[0] in ('num', 'id') for a in args) and len(args) <= len(regs):
            for index in range(len(args) - 1, 0, -1):
                self.gen_expr(args[index])
                self.emit(f'mv {regs[index]}, a0')
            self.gen_expr(args[0])
            return
        slots = []
        for arg in args:
            offset = self.push_tmp()
            self.gen_expr(arg)
            self.emit(f'sw a0, {offset}(sp)')
            slots.append(offset)
        if len(slots) > len(regs):
            raise SyntaxError(f'too many arguments ({len(slots)})')
        for reg, offset in zip(regs[:len(slots)], slots, strict=True):
            self.emit(f'lw {reg}, {offset}(sp)')
        for _ in slots:
            self.pop_tmp()

    def gen_call(self, node):
        if node[1][0] != 'id':
            raise SyntaxError('indirect calls are not supported')
        name, args = node[1][1], node[2]
        handler = BUILTINS.get(name)
        if handler is not None:
            handler(self, args)
            return
        if name not in self.by_name:
            raise SyntaxError(f'unknown function {name!r}')
        self.gen_args(args)
        self.emit(f'call {name}')

    # -- statements
    def simple_operand(self, node):
        if node[0] == 'num':
            return ('imm', int(node[1]))
        if node[0] == 'id':
            name = node[1]
            if name in self.cur.slots:
                return None
            if name in self.reg_globals:
                return ('reg', self.reg_globals[name])
        return None

    def gen_cond(self, node, label, on_false=True):
        """Jump to label when the condition is false (or true with on_false=False)."""
        kind = node[0]
        if kind == 'num':
            if bool(int(node[1])) != on_false:
                self.emit(f'j {label}')
            return
        if kind == 'un' and node[1] == '!':
            self.gen_cond(node[2], label, not on_false)
            return
        if kind == 'bin' and node[1] in ('&&', '||'):
            op = node[1]
            if (op == '&&') == on_false:
                self.gen_cond(node[2], label, on_false)
                self.gen_cond(node[3], label, on_false)
            else:
                skip = self.new_label('Lskip')
                self.gen_cond(node[2], skip, not on_false)
                self.gen_cond(node[3], label, on_false)
                self.label(skip)
            return
        if kind == 'bin' and node[1] in ('==', '!=', '<', '<=', '>', '>='):
            if self.is_leaf(node[2]) and self.is_leaf(node[3]):
                self.gen_into('t0', node[2])
                self.gen_into('t1', node[3])
            else:
                save = self.push_tmp()
                self.gen_expr(node[2])
                self.emit(f'sw a0, {save}(sp)')
                self.gen_expr(node[3])
                self.emit('mv t1, a0', f'lw t0, {save}(sp)')
                self.pop_tmp()
            table = {
                ('==', True): ('bne', 't0', 't1'), ('==', False): ('beq', 't0', 't1'),
                ('!=', True): ('beq', 't0', 't1'), ('!=', False): ('bne', 't0', 't1'),
                ('<', True): ('bge', 't0', 't1'), ('<', False): ('blt', 't0', 't1'),
                ('<=', True): ('blt', 't1', 't0'), ('<=', False): ('bge', 't1', 't0'),
                ('>', True): ('bge', 't1', 't0'), ('>', False): ('blt', 't1', 't0'),
                ('>=', True): ('blt', 't0', 't1'), ('>=', False): ('bge', 't0', 't1'),
            }
            branch, left, right = table[(node[1], on_false)]
            self.emit(f'{branch} {left}, {right}, {label}')
            return
        self.gen_expr(node)
        self.emit(f'{"beqz" if on_false else "bnez"} a0, {label}')

    def gen_stmt(self, node):
        kind = node[0]
        if kind == 'block':
            for stmt in node[1]:
                self.gen_stmt(stmt)
        elif kind == 'local':
            _, name, _size, init = node
            if init is not None:
                self.gen_expr(init)
                self.emit(f'sw a0, {self.slot_addr(name)}(sp)')
        elif kind == 'assign':
            self.gen_assign(node[1], node[2])
        elif kind == 'expr':
            self.gen_expr(node[1])
        elif kind == 'if':
            other = self.new_label('Lelse')
            done = self.new_label('Lend')
            self.gen_cond(node[1], other)
            self.gen_stmt(node[2])
            if node[3] is not None:
                self.emit(f'j {done}')
                self.label(other)
                self.gen_stmt(node[3])
                self.label(done)
            else:
                self.label(other)
        elif kind == 'while':
            top = self.new_label('Ltop')
            done = self.new_label('Lend')
            self.label(top)
            self.gen_cond(node[1], done)
            self.loops.append((done, top))
            self.gen_stmt(node[2])
            self.loops.pop()
            self.emit(f'j {top}')
            self.label(done)
        elif kind == 'for':
            _, init, cond, step, body = node
            if init is not None:
                self.gen_stmt(init)
            top = self.new_label('Ltop')
            done = self.new_label('Lend')
            cont = self.new_label('Lcont')
            self.label(top)
            if cond is not None:
                self.gen_cond(cond, done)
            self.loops.append((done, cont))
            self.gen_stmt(body)
            self.loops.pop()
            self.label(cont)
            if step is not None:
                self.gen_expr(step)
            self.emit(f'j {top}')
            self.label(done)
        elif kind == 'return':
            if node[1] is not None:
                self.gen_expr(node[1])
            self.emit_return()
        elif kind == 'break':
            self.emit(f'j {self.loops[-1][0]}')
        elif kind == 'continue':
            self.emit(f'j {self.loops[-1][1]}')
        else:
            raise SyntaxError(f'bad statement {kind!r}')

    def emit_return(self):
        if self.cur.is_main:
            self.emit('j Lmain')
            return
        func = self.cur
        self.emit(f'lw t0, {4 * (func.base + func.ra_slot)}(sp)', 'jalr zero, t0, 0')

    # -- whole program
    def compile(self):
        self.layout()
        total = self.next_base
        if total > MAX_STACK_WORDS:
            raise SystemExit(f'stack frame too large: {4 * total} bytes')

        prologue = ['# generated by kc.py', '.text', '.option norvc',
                    '.option norelax', '.globl _start', '_start:',
                    f'    addi sp, sp, -{4 * total}']
        self.lines = []
        self.cur = self.init_func
        for register, init in self.reg_inits:
            value = int(init[1]) if init is not None else 0
            self.emit(f'li {register}, {value}')
        for offset, init in self.gvar_inits:
            if any(4 * offset == 4 * self.globals[name][0]
                   for name in self.reg_globals):
                continue
            self.gen_expr(init)
            self.emit(f'sw a0, {4 * offset}(sp)')
        init_code = self.lines

        main_func = self.by_name.get('main')
        if main_func is None:
            raise SystemExit('no main() found')
        self.cur = main_func
        self.lines = []
        main_ast = next(f[2] for f in self.funcs if f[0] == 'main')
        self.gen_stmt(main_ast)
        loop_code = self.lines

        func_code = []
        for name, params, body, _void, is_payload in self.funcs:
            if name == 'main':
                continue
            func = self.by_name[name]
            self.cur = func
            self.lines = []
            self.gen_stmt(body)
            self.emit_return()
            body_code = self.lines
            symbol = f'konig_payload_for_{name}' if is_payload else name
            func_code.append(f'.globl {symbol}')
            func_code.append(f'{symbol}:')
            func_code.append(f'    sw ra, {4 * (func.base + func.ra_slot)}(sp)')
            for index, pname in enumerate(params):
                func_code.append(f'    sw a{index}, {4 * (func.base + func.slots[pname][0])}(sp)')
            func_code.extend(body_code)

        text = prologue + init_code + ['Lmain:'] + loop_code + ['    j Lmain'] + func_code
        if self.uses_nav:
            text += NAVIGATE_ROUTINE.splitlines()
        if self.uses_go:
            text += GO_ROUTINE.splitlines()
        return '\n'.join(optimize(text)) + '\n'


GO_ROUTINE = '''
# __kc_go(tx=a0, ty=a1, sid=a2): the hand-written goto loop, absolute target.
# Saves/restores the s-registers we borrow, so compiler globals survive.
.globl __kc_go
__kc_go:
    addi sp, sp, -80
    sw ra, 64(sp)
    sw s2, 0(sp)
    sw s3, 4(sp)
    sw s4, 8(sp)
    sw s5, 12(sp)
    sw s6, 16(sp)
    sw s7, 20(sp)
    sw s10, 24(sp)
    sw s11, 28(sp)
    mv s2, a0
    mv s3, a1
    mv s11, a2
    sw zero, 60(sp)
__kc_go_loop:
    call k_heal
    addi a0, sp, 32
    li a7, 6
    ecall
    lw s4, 32(sp)
    lw s5, 36(sp)
    lw s6, 40(sp)
    beq s4, s2, __kc_go_xeq
    blt s4, s2, __kc_go_east
    li s7, 3
    j __kc_go_face
__kc_go_east:
    li s7, 1
    j __kc_go_face
__kc_go_xeq:
    beq s5, s3, __kc_go_done
    blt s5, s3, __kc_go_south
    li s7, 0
    j __kc_go_face
__kc_go_south:
    li s7, 2
__kc_go_face:
    sub t0, s7, s6
    andi t0, t0, 3
    beqz t0, __kc_go_scan
    li t1, 3
    beq t0, t1, __kc_go_left
    li a7, 3
    ecall
    li t1, 2
    beq t0, t1, __kc_go_twice
    j __kc_go_scan
__kc_go_twice:
    ecall
    j __kc_go_scan
__kc_go_left:
    li a7, 2
    ecall
__kc_go_scan:
    mv s6, s7
    li a0, 0
    li a1, -1
    beqz s7, __kc_go_doscan
    li t1, 2
    beq s7, t1, __kc_go_sets
    li a1, 0
    li a0, 1
    li t1, 1
    beq s7, t1, __kc_go_doscan
    li a0, -1
    j __kc_go_doscan
__kc_go_sets:
    li a1, 1
__kc_go_doscan:
    addi a2, sp, 44
    li a7, 4
    ecall
    lw t0, 44(sp)
    lw t1, 48(sp)
    lw t2, 52(sp)
    lw t3, 56(sp)
    andi t0, t0, 1
    bnez t0, __kc_go_blocked
    li t0, -1
    beq t1, t0, __kc_go_chktail
    bne t1, s11, __kc_go_blocked
__kc_go_chktail:
    beq t2, s11, __kc_go_blocked
    bne t3, t0, __kc_go_blocked
    li a7, 1
    ecall
    j __kc_go_loop
__kc_go_blocked:
    lw t0, 60(sp)
    bnez t0, __kc_go_done
    andi t0, s7, 1
    beqz t0, __kc_go_done
    beq s5, s3, __kc_go_done
    li s7, 2
    blt s5, s3, __kc_go_fb
    li s7, 0
__kc_go_fb:
    li t0, 1
    sw t0, 60(sp)
    j __kc_go_face
__kc_go_done:
    lw ra, 64(sp)
    lw s2, 0(sp)
    lw s3, 4(sp)
    lw s4, 8(sp)
    lw s5, 12(sp)
    lw s6, 16(sp)
    lw s7, 20(sp)
    lw s10, 24(sp)
    lw s11, 28(sp)
    li a0, 1
    addi sp, sp, 80
    ret
'''

NAVIGATE_ROUTINE = '''
# __kc_navigate(tx=a0, ty=a1, sid=a2)
# One tick of motion toward an absolute cell. Returns 1 moved, 2 arrived,
# 0 blocked/turned. Uses s11 for sid; the compiler never allocates s11.
.globl __kc_navigate
__kc_navigate:
    mv s11, a2
    mv t6, a0
    mv t5, a1
    mv a0, sp
    li a7, 6
    ecall
    lw t0, 0(sp)
    lw t1, 4(sp)
    lw t2, 8(sp)
    beq t0, t6, __kc_nav_xeq
    blt t0, t6, __kc_nav_east
    li t3, 3
    j __kc_nav_turn
__kc_nav_east:
    li t3, 1
    j __kc_nav_turn
__kc_nav_xeq:
    beq t1, t5, __kc_nav_arrived
    blt t1, t5, __kc_nav_south
    li t3, 0
    j __kc_nav_turn
__kc_nav_south:
    li t3, 2
__kc_nav_turn:
    sub t4, t3, t2
    andi t4, t4, 3
    beqz t4, __kc_nav_scan
    li a2, 3
    beq t4, a2, __kc_nav_left
    li a7, 3
    ecall
    li a2, 2
    beq t4, a2, __kc_nav_twice
    j __kc_nav_scan
__kc_nav_twice:
    ecall
    j __kc_nav_scan
__kc_nav_left:
    li a7, 2
    ecall
__kc_nav_scan:
    li a0, 0
    li a1, -1
    beqz t3, __kc_nav_doscan
    li a2, 2
    beq t3, a2, __kc_nav_sets
    li a1, 0
    li a0, 1
    li a2, 1
    beq t3, a2, __kc_nav_doscan
    li a0, -1
    j __kc_nav_doscan
__kc_nav_sets:
    li a1, 1
__kc_nav_doscan:
    mv a2, sp
    li a7, 4
    ecall
    lw a3, 0(sp)
    lw a4, 4(sp)
    lw a5, 8(sp)
    lw a6, 12(sp)
    andi a3, a3, 1
    bnez a3, __kc_nav_blocked
    li a3, -1
    beq a4, a3, __kc_nav_chktail
    bne a4, s11, __kc_nav_blocked
__kc_nav_chktail:
    beq a5, s11, __kc_nav_blocked
    bne a6, a3, __kc_nav_blocked
    li a7, 1
    ecall
    li a0, 1
    ret
__kc_nav_blocked:
    andi a2, t3, 1
    beqz a2, __kc_nav_ret0
    beq t1, t5, __kc_nav_ret0
    li t3, 2
    blt t1, t5, __kc_nav_turn
    li t3, 0
    j __kc_nav_turn
__kc_nav_ret0:
    li a0, 0
    ret
__kc_nav_arrived:
    li a0, 2
    ret
'''

# ---------------------------------------------------------------- peephole

WRITES_DEST = {
    'li', 'lui', 'mv', 'add', 'addi', 'sub', 'and', 'andi', 'or', 'ori', 'xor',
    'xori', 'slt', 'slti', 'sltu', 'sll', 'slli', 'sra', 'srai', 'srl', 'srli',
    'mul', 'div', 'rem', 'neg', 'not', 'seqz', 'snez', 'lw', 'lbu', 'lb', 'la',
}

BRANCHES = {
    'beq', 'bne', 'blt', 'bge', 'bltu', 'bgeu', 'j', 'jal', 'jalr', 'bnez',
    'beqz', 'ret',
}


def optimize(lines):
    """Drop redundant stack loads and register copies inside straight-line code.

    Only `sp`-relative loads are tracked. The map is cleared at labels, calls
    and syscalls, because those can rewrite memory or registers behind our back.
    """
    out = []
    known = {}      # offset -> register that currently holds mem[offset]
    holds = {}      # register -> offset it holds

    def forget_register(reg):
        offset = holds.pop(reg, None)
        if offset is not None and known.get(offset) == reg:
            del known[offset]

    for raw in lines:
        line = raw.strip()
        if not line:
            out.append(raw)
            continue
        if line.endswith(':') and ' ' not in line:
            known.clear()
            holds.clear()
            out.append(raw)
            continue
        if line.startswith('#'):
            out.append(raw)
            continue
        parts = line.split()
        op = parts[0]
        if op == 'ecall' or op == 'call':
            known.clear()
            holds.clear()
            out.append(raw)
            continue
        if op == 'lw' and len(parts) >= 3:
            dest, addr = parts[1].rstrip(','), parts[2]
            if addr.endswith('(sp)'):
                offset = addr[:-4]
                held = known.get(offset)
                if held is not None:
                    if held == dest:
                        continue
                    forget_register(dest)
                    out.append(f'    mv {dest}, {held}')
                    known[offset] = dest
                    holds[dest] = offset
                    continue
                forget_register(dest)
                known[offset] = dest
                holds[dest] = offset
            out.append(raw)
            continue
        if op == 'sw' and len(parts) >= 3:
            src, addr = parts[1].rstrip(','), parts[2]
            if addr.endswith('(sp)'):
                offset = addr[:-4]
                forget_register(src)
                known[offset] = src
                holds[src] = offset
            out.append(raw)
            continue
        if op in WRITES_DEST and len(parts) >= 2:
            forget_register(parts[1].rstrip(','))
        out.append(raw)
    return out


# ---------------------------------------------------------------- builtins

def _pose_word(word):
    def handler(self, args):
        if args:
            raise SyntaxError('pose_x/y/dir take no arguments')
        self.emit('mv a0, sp', 'li a7, 6', 'ecall', f'lw a0, {word * 4}(sp)')
    return handler


def _scan(self, args):
    if len(args) != 3:
        raise SyntaxError('scan(dx, dy, which) needs 3 arguments')
    self.gen_args(args[:2])
    which = self.push_tmp()
    self.gen_expr(args[2])
    self.emit(f'sw a0, {which}(sp)')
    self.pop_tmp()
    self.emit('mv a2, sp', 'li a7, 4', 'ecall',
              f'lw t0, {which}(sp)', 'slli t0, t0, 2', 'add t0, t0, sp', 'lw a0, 0(t0)')


def _scan_word(index):
    def handler(self, args):
        self.gen_args(args)
        self.emit('mv a2, sp', 'li a7, 4', 'ecall', f'lw a0, {index * 4}(sp)')
    return handler


def _syscall(number):
    def handler(self, args=None):
        self.emit(f'li a7, {number}', 'ecall')
    return handler


def _grid_word(word):
    def handler(self, args):
        self.emit('mv a0, sp', 'li a7, 9', 'ecall', f'lw a0, {word * 4}(sp)')
    return handler


def _call(symbol):
    """Plain call: arguments already go in a0..; result comes back in a0."""
    def handler(self, args):
        self.gen_args(args)
        self.emit(f'call {symbol}')
    return handler


def _call_buffer(symbol, word):
    """Call with the out buffer at sp, return one word of it."""
    def handler(self, args):
        self.emit('mv a0, sp', f'call {symbol}', f'lw a0, {word * 4}(sp)')
    return handler


def _call_into(symbol, word):
    """Call with argument id in a0 and the out buffer in a1."""
    def handler(self, args):
        if len(args) != 1:
            raise SyntaxError(f'{symbol} takes one argument')
        self.gen_args(args)
        self.emit('mv a1, sp', f'call {symbol}', f'lw a0, {word * 4}(sp)')
    return handler


def _array_offset(self, node):
    if node[0] != 'id':
        raise SyntaxError('expected an array name')
    return self.array_base(node[1])


def _scan_into(self, args):
    if len(args) != 3:
        raise SyntaxError('scan_into(dx, dy, arr) needs 3 arguments')
    self.gen_args(args[:2])
    offset = _array_offset(self, args[2])
    self.emit(f'addi a2, sp, {offset}', 'li a7, 4', 'ecall')


def _pose_into(self, args):
    offset = _array_offset(self, args[0])
    self.emit(f'addi a0, sp, {offset}', 'li a7, 6', 'ecall')


def _player_into(self, args):
    if len(args) != 2:
        raise SyntaxError('player_into(id, arr) needs 2 arguments')
    offset = _array_offset(self, args[1])
    self.gen_args(args[:1])
    self.emit(f'addi a1, sp, {offset}', 'call k_player_info')


def _buffer_into(symbol):
    def handler(self, args):
        offset = _array_offset(self, args[0])
        self.emit(f'addi a0, sp, {offset}', f'call {symbol}')
    return handler


def _go(self, args):
    self.uses_go = True
    if len(args) != 3:
        raise SyntaxError('go(tx, ty, sid) needs 3 arguments')
    self.gen_args(args)
    self.emit('call __kc_go')


def _navigate(self, args):
    self.uses_nav = True
    if len(args) != 3:
        raise SyntaxError('navigate(tx, ty, sid) needs 3 arguments')
    self.gen_args(args)
    self.emit('call __kc_navigate')


def _player_alive(self, args):
    self.gen_args(args)
    self.emit('mv a1, sp', 'call k_player_info', 'snez a0, a0')


BUILTINS = {
    'pose_x': _pose_word(0),
    'pose_y': _pose_word(1),
    'pose_dir': _pose_word(2),
    'scan': _scan,
    'scan_flags': _scan_word(0),
    'scan_owner': _scan_word(1),
    'scan_tail': _scan_word(2),
    'scan_player': _scan_word(3),
    'move': _syscall(1),
    'turn_left': _syscall(2),
    'turn_right': _syscall(3),
    'self_id': _syscall(5),
    'time_left': _syscall(7),
    'rnd': _syscall(8),
    'grid_w': _grid_word(0),
    'grid_h': _grid_word(1),
    'is_move_safe': _call('k_is_move_safe'),
    'find_home_x': _call_buffer('k_find_home', 0),
    'find_home_y': _call_buffer('k_find_home', 1),
    'find_home': _call_buffer('k_find_home', 0),
    'nearest_tail_x': _call_buffer('k_find_nearest_tail', 0),
    'nearest_tail_y': _call_buffer('k_find_nearest_tail', 1),
    'nearest_tail': _call_buffer('k_find_nearest_tail', 0),
    'player_terr': _call_into('k_player_info', 0),
    'player_infected': _call_into('k_player_info', 1),
    'player_attacker': _call_into('k_player_info', 2),
    'player_alive': _player_alive,
    'heal': _call('k_heal'),
    'score': _call('k_score'),
    'tail_len': _call('k_tail_length'),
    'navigate': _navigate,
    'go': _go,
    'scan_into': _scan_into,
    'pose_into': _pose_into,
    'player_into': _player_into,
    'home_into': _buffer_into('k_find_home'),
    'tail_into': _buffer_into('k_find_nearest_tail'),
}


# ------------------------------------------------------------------ driver

def compile_source(src):
    return Compiler(Parser(lex(src)).parse_unit()).compile()


def build(src_path, stem=None, quiet=False):
    stem = pathlib.Path(stem or src_path).with_suffix('')
    s_path = pathlib.Path(str(stem) + '.s')
    s_path.write_text(compile_source(pathlib.Path(src_path).read_text()))
    subprocess.run(['clang', '--target=riscv32', '-march=rv32im', '-mabi=ilp32',
                    '-c', str(s_path), '-o', str(stem) + '.o'], check=True)
    stubs = ['libfull.o'] if pathlib.Path('libfull.o').exists() else \
            (['libstub.o'] if pathlib.Path('libstub.o').exists() else [])
    subprocess.run(['riscv64-linux-gnu-ld', '-m', 'elf32lriscv', '--no-relax',
                    '-Ttext=0x10000', '-e', '_start', str(stem) + '.o'] + stubs +
                   ['-o', str(stem) + '.elf'], check=True)
    subprocess.run(['riscv64-linux-gnu-objcopy', '-O', 'binary', '--only-section=.text',
                    str(stem) + '.elf', str(stem) + '.bin'], check=True)
    size = pathlib.Path(str(stem) + '.bin').stat().st_size
    if not quiet:
        print(f'{stem}.bin {size} bytes')
    if size > 4096:
        print('WARNING: over the 4 KiB code limit', file=sys.stderr)
    return str(stem) + '.bin'


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('source')
    ap.add_argument('-o', '--output', help='output stem')
    ap.add_argument('--build', action='store_true', help='assemble and link')
    ap.add_argument('--eval', metavar='REPLAY_DIR', help='run the built bot on replays')
    args = ap.parse_args()

    if not args.build and not args.eval:
        out = args.output or pathlib.Path(args.source).with_suffix('.s')
        pathlib.Path(out).write_text(compile_source(pathlib.Path(args.source).read_text()))
        print(f'wrote {out}')
        return

    stem = args.output or pathlib.Path(args.source).with_suffix('')
    binary = build(args.source, stem)
    if not args.eval:
        return
    try:
        harness = importlib.import_module('cand_eval')
    except ImportError:
        print('--eval needs the local harness directory on PYTHONPATH '
              '(the folder holding cand_eval.py)', file=sys.stderr)
        raise SystemExit(1) from None
    replays = sorted(pathlib.Path(args.eval).glob('*.json'))
    result = harness.evaluate(binary, replays, workers=8)
    print(args.eval, harness.summarize(result))


if __name__ == '__main__':
    main()
