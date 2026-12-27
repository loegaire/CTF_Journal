#!/usr/bin/env python3
"""Solver for note 2 (Mealy machine) of challenge 48's notebook."""
import json, pickle, itertools, hashlib
from collections import defaultdict

note = json.load(open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/note2.json"))
ev = {e["name"]: e.get("json") for e in note["evidence"]}
cal = ev["compound-traces.json"]
rec = ev["recording.json"]
traces = cal["traces"]
S = cal["states"]
C = cal["input_symbols"]

out = {}
for t in traces:
    out[(t["start"], t["inputs"][0])] = t["outputs"][0]
by_out = defaultdict(list)
for (s, c), o in out.items():
    by_out[(c, o)].append(s)

CAND = {}


def check_table(nxt):
    """Check all traces against a complete table (position 1 output unreliable)."""
    for t in traces:
        ins, outs, end = t["inputs"], t["outputs"], t["end"]
        s = t["start"]
        for i, ch in enumerate(ins):
            if i != 1 and out[(s, ch)] != outs[i]:
                return False
            s = nxt[(s, ch)]
        if s != end:
            return False
    return True


def propagate(nxt_known, CAND):
    changed = True
    while changed:
        changed = False
        cand = defaultdict(set)
        for t in traces:
            ins, outs, end = t["inputs"], t["outputs"], t["end"]
            s = t["start"]
            for i, ch in enumerate(ins):
                if (s, ch) in nxt_known:
                    s = nxt_known[(s, ch)]
                    continue
                if i + 1 >= len(ins):
                    cand[(s, ch)] |= {end}
                elif i + 1 == 1:
                    cand[(s, ch)] |= set(S)
                else:
                    c = set(by_out.get((ins[i + 1], outs[i + 1]), []))
                    cand[(s, ch)] |= c if c else set(S)
                break
        for k, v in cand.items():
            old = CAND.get(k)
            if old is None:
                CAND[k] = set(v)
                changed = True
            else:
                new = old & set(v)
                if new != old:
                    CAND[k] = new
                    changed = True
    return CAND


def search(nxt_known, CAND, depth=0):
    CAND = propagate(nxt_known, CAND)
    undetermined = [(s, c) for s in S for c in C if (s, c) not in nxt_known]
    # verify known-prefix consistency on all traces
    for t in traces:
        ins, outs, end = t["inputs"], t["outputs"], t["end"]
        s = t["start"]
        ok = True
        for i, ch in enumerate(ins):
            if i != 1 and out[(s, ch)] != outs[i]:
                ok = False
                break
            if (s, ch) in nxt_known:
                s = nxt_known[(s, ch)]
            else:
                ok = None
                break
        if ok is False:
            return None
        if ok is None:
            continue
        if s != end:
            return None
    # complete?
    und = [(s, c) for s in S for c in C if (s, c) not in nxt_known]
    if not und:
        return dict(nxt_known) if check_table(nxt_known) else None
    # pick the most constrained key
    k = min(und, key=lambda k: len(CAND.get(k, set(S))))
    cands = sorted(CAND.get(k, set(S)))
    for v in cands:
        nn = dict(nxt_known)
        nn[k] = v
        nC = {kk: set(vv) for kk, vv in CAND.items()}
        r = search(nn, nC, depth + 1)
        if r is not None:
            return r
    return None


if __name__ == "__main__":
    sol = search({}, CAND)
    if sol is None:
        print("NO SOLUTION")
    else:
        print("SOLVED. table:")
        for s in S:
            for c in C:
                print(f"  {s} {c} -> out={out[(s,c)]} next={sol[(s,c)]}")
        # reconstruct recording input
        s0 = rec["initial"]
        enc = rec["encoded"]
        s = s0
        inp = []
        for o in enc:
            ch = next(c for c in C if out[(s, c)] == o)
            inp.append(ch)
            s = sol[(s, ch)]
        print("recovered input:", "".join(inp))
        print("terminal:", s, "expected:", rec["terminal"])
        import zlib
        print("crc32 check:", (zlib.crc32("".join(inp).encode()) & 0xFFFFFFFF) == rec["crc32"])
        # serialize table
        lines = []
        for s in sorted(S):
            for c in C:
                lines.append(f"{s},{c},{out[(s,c)]},{sol[(s,c)]}")
        h = hashlib.sha256("\n".join(lines).encode()).hexdigest()
        answer = "".join(inp) + "|" + h
        print("ANSWER:", answer)
        open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/note2_answer.txt", "w").write(answer)
