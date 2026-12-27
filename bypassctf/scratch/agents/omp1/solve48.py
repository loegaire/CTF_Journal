#!/usr/bin/env python3
"""48 Jackson Gatekeeper: solve per-module opcode permutations from calibration, run programs, hash terminal triples."""
import json, struct, hashlib, itertools, sys

RAW = open("/home/thinh/ctf/bypassctf/artifacts/files/48_Jackson_Gatekeeper.bin", "rb").read()
i = RAW.index(b'{"magic"')
depth = 0; end = None
for p in range(i, len(RAW)):
    c = RAW[p]
    if c == 0x7b: depth += 1
    elif c == 0x7d:
        depth -= 1
        if depth == 0: end = p + 1; break
J = json.loads(RAW[i:end])
PROG_BASE = end  # first program word starts right after JSON close brace

OPS = ["PUSH","LOAD","SAVE","ADD","SUB","XOR","AND","OR","ROT","DUP","SWAP","DROP","MUL","NEG","SELECT","JNZ"]

def step(op_name, arg, stack, regs, pc, prog_words=None, nwords=None):
    """Execute one instruction. stack is a list used bottom->top. Returns new (stack, regs, pc) or None for halt."""
    s = list(stack); r = list(regs)
    if prog_words is None:
        prog_words = []
    if nwords is None:
        nwords = 1 << 30
    def pop():
        return s.pop()
    if op_name == "PUSH":
        s.append(arg & 0xFFFF)
    elif op_name == "LOAD":
        s.append(r[arg % 8] & 0xFFFF)
    elif op_name == "SAVE":
        r[arg % 8] = pop() & 0xFFFF
    elif op_name == "ADD":
        b = pop(); a = pop(); s.append((a + b) & 0xFFFF)
    elif op_name == "SUB":
        b = pop(); a = pop(); s.append((a - b) & 0xFFFF)
    elif op_name == "XOR":
        b = pop(); a = pop(); s.append((a ^ b) & 0xFFFF)
    elif op_name == "AND":
        b = pop(); a = pop(); s.append((a & b) & 0xFFFF)
    elif op_name == "OR":
        b = pop(); a = pop(); s.append((a | b) & 0xFFFF)
    elif op_name == "ROT":
        t = pop(); sh = arg % 16
        # "rotate top left arg%16" - rotate the 16-bit value left by sh
        v = ((t << sh) | (t >> (16 - sh))) & 0xFFFF if sh else t
        s.append(v)
    elif op_name == "DUP":
        s.append(s[-1])
    elif op_name == "SWAP":
        s[-1], s[-2] = s[-2], s[-1]
    elif op_name == "DROP":
        pop()
    elif op_name == "MUL":
        b = pop(); a = pop(); s.append((a * b) & 0xFFFF)
    elif op_name == "NEG":
        t = pop(); s.append((-t) & 0xFFFF)
    elif op_name == "SELECT":
        cond = pop(); b = pop(); a = pop(); s.append(a if cond != 0 else b)
    elif op_name == "JNZ":
        cond = pop()
        if cond != 0:
            return s, r, arg  # next PC = arg
    pc2 = pc + 1
    if pc2 >= nwords:
        return None  # halt
    return s, r, pc2

def run(prog_words, stack, regs, perm, nwords=None):
    if nwords is None: nwords = len(prog_words)
    s = list(stack); r = list(regs); pc = 0
    steps = 0
    while True:
        if pc >= nwords: return s, r, pc
        op_byte, arg = prog_words[pc]
        op_name = OPS[perm[op_byte]]
        res = step(op_name, arg, s, r, pc, prog_words, nwords)
        if res is None:
            return s, r, pc + 1  # halted at program word count
        s, r, pc = res
        steps += 1
        if steps > 200000:
            raise RuntimeError("too many steps")

def solve_perm(calibs):
    """Solve permutation: perm[opcode_byte] = op index."""
    # candidates[b] = set of op indices consistent with all calibrations
    cands = {b: set(range(16)) for b in set(c["word"][0] for c in calibs)}
    for c in calibs:
        b, arg = c["word"]
        sb, rb, pcb = c["before"]
        sa, ra, pca = c["after"]
        for op_idx in list(cands[b]):
            try:
                s2, r2, pc2 = step(OPS[op_idx], arg, sb, rb, pcb, None, None)
            except (IndexError, Exception):
                cands[b].discard(op_idx); continue
            # handle JNZ which returns (s,r,arg) - terminal? in calibration, after pc always = before+1,
            # so JNZ taken would jump. Compare with after; if mismatch, discard.
            if s2 != sa or r2 != ra or pc2 != pca:
                cands[b].discard(op_idx)
    # resolve unique assignments; some opcodes may never appear
    perm = {}
    used = set()
    for b in sorted(cands):
        if len(cands[b]) == 1:
            op = next(iter(cands[b]))
            perm[b] = op
            used.add(op)
    return cands, perm

def main():
    results = []
    for m in J["modules"]:
        cands, partial = solve_perm(m["calibration"])
        # check for ambiguity
        amb = {b: c for b, c in cands.items() if len(c) != 1 and c}
        print(f"module {m['module']}: resolved {len(partial)} opcodes, ambiguous {len(amb)}")
        if amb:
            for b, c in list(amb.items())[:5]:
                print(f"  opcode {b}: candidates {[OPS[x] for x in c]}")
        # full-run terminal triples for each program
        for p in m["programs"]:
            off, n = p["offset"], p["words"]
            words = []
            base = off  # offsets are byte offsets into the program tail
            for k in range(n):
                pos = end + base + k*3
                if pos + 2 >= len(RAW):
                    print(f"  program {off}: out of bounds at word {k} (file end)")
                    break
                op = RAW[pos]
                arg = struct.unpack_from("<H", RAW, pos + 1)[0]
                words.append((op, arg))
            # verify all opcodes in program are resolved
            missing = [w[0] for w in words if w[0] in cands and len(cands[w[0]]) != 1]
            if missing:
                print(f"  program at {off}: UNRESOLVED opcodes present: {set(missing)}")
                continue
            perm_full = {}
            for b, op in partial.items():
                perm_full[b] = op
            prog = [(perm_full.get(b, b if b < 16 else None), a) for b, a in words]
            try:
                s, r, pc = run(words, p["initial_stack"], p["initial_registers"], perm_full, n)
                results.append([s, r, pc])
                print(f"  program {off}: terminal stack {s[-4:] if len(s)>4 else s} pc={pc}")
            except RuntimeError as e:
                # program never halts? record final state anyway if pc ran past; else raise detail
                print(f"  program {off}: run error {e}")
            except Exception as e:
                print(f"  program {off}: run error {e}")
    print("total results:", len(results))
    return results

if __name__ == "__main__":
    main()
