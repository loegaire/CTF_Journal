#!/usr/bin/env python3
"""Challenge 27 — Winter Protocol: reproducible flag retrieval.

Reads the archive /home/thinh/ctf/bypassctf/artifacts/27/Winter_Protocol.txt
(read-only), derives the dispatch string by DP, and replays the 55-record
answer chain using the verified answers in answers.json.  Record 55 is the
terminal UTF-8 flag.

Run:  python3 -I solve.py
"""
import base64
import hashlib
import json
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ART = "/home/thinh/ctf/bypassctf/artifacts/27/Winter_Protocol.txt"
ANSWERS = os.path.join(HERE, "answers.json")
N = 55


def load_archive():
    with open(ART, "r", encoding="utf-8") as f:
        header = json.loads(f.readline())
        lines = [f.readline().rstrip("\n") for _ in range(N)]
    return header, lines


def solve_dispatch(header):
    """Max-reward path, total cost <= budget, tie: lexicographically smallest
    complete node sequence; read destination glyph of each layer."""
    budget = header["budget"]
    layers = header["layers"]
    glyphs = header["glyphs"]
    states = {(0, 0): (0, ())}  # (node, cost) -> (reward, seq)
    for edges in layers:
        nxt = {}
        for prior, dest, cost, reward in edges:
            for (node, used), (rew, seq) in states.items():
                if node != prior:
                    continue
                nc = used + cost
                if nc > budget:
                    continue
                key = (dest, nc)
                cand = (rew + reward, seq + (dest,))
                old = nxt.get(key)
                if old is None or cand[0] > old[0] or (
                    cand[0] == old[0] and cand[1] < old[1]
                ):
                    nxt[key] = cand
        states = nxt
    best = None
    for (node, cost), (rew, seq) in states.items():
        if best is None or rew > best[0] or (rew == best[0] and seq < best[1]):
            best = (rew, seq, cost, node)
    rew, seq, cost, node = best
    return "".join(glyphs[i][d] for i, d in enumerate(seq)), rew, cost


def decode_record(n, prev, lines):
    seq_s, b85 = lines[n - 1].split("|", 1)
    assert int(seq_s) == n
    ct = base64.b85decode(b85)
    key = hashlib.shake_256(
        b"WP" + struct.pack(">I", n) + prev.encode("utf-8")
    ).digest(len(ct))
    return zlib.decompress(bytes(a ^ b for a, b in zip(ct, key)))


def main():
    header, lines = load_archive()
    dispatch, rew, cost = solve_dispatch(header)
    print(f"dispatch: {dispatch}  (reward={rew}, cost={cost})")

    answers = json.load(open(ANSWERS))
    prev = dispatch
    for n in range(1, N):
        raw = decode_record(n, prev, lines)
        rec = json.loads(raw)  # validates the chain edge
        if str(n) not in answers or len(answers[str(n)]) != len(rec["cases"]):
            print(f"answers.json incomplete for record {n}", file=sys.stderr)
            return 1
        n_obs = sum(len(c.get("observations", [])) for c in rec["cases"])
        print(f"record {n:2d}: batch {rec.get('batch')} cases={len(rec['cases'])} obs={n_obs} ok")
        prev = "\n".join(answers[str(n)])

    terminal = decode_record(N, prev, lines)
    flag = terminal.decode("utf-8").strip()
    print(f"\nFLAG: {flag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
