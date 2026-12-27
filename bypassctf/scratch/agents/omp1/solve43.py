#!/usr/bin/env python3
"""43 Cordyceps Transmission: decode 11 ECC records, derive token, decrypt archive."""
import json, hashlib, hmac, zlib, struct, itertools

J = json.load(open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/43.json"))

def parity(x):
    return bin(x).count("1") & 1

def bits_of(v, n, msb_first=True):
    return [(v >> (n - 1 - i)) & 1 for i in range(n)] if msb_first else [(v >> i) & 1 for i in range(n)]

def int_of(bits, msb_first=True):
    v = 0
    if msb_first:
        for b in bits: v = (v << 1) | b
    else:
        for i, b in enumerate(bits): v |= b << i
    return v

# --- Record 0: Extended Hamming(8,4) ---
def rec0(r):
    out = []
    for w in r["words"]:
        bits = [(w >> i) & 1 for i in range(8)]  # position i+1 = bit i, low-to-high
        b = {i+1: bits[i] for i in range(8)}
        # syndrome from parities: p1 covers 1,3,5,7; p2: 2,3,6,7; p4: 4,5,6,7; p8 total parity (positions 1..8)
        s1 = b[1]^b[3]^b[5]^b[7]
        s2 = b[2]^b[3]^b[6]^b[7]
        s4 = b[4]^b[5]^b[6]^b[7]
        s8 = parity(w)  # total parity even over all 8 positions
        syn = s1 | (s2<<1) | (s4<<2)
        wb = dict(b)
        if syn:
            if s8 == 0:
                # double error uncorrectable; but max_errors=1 => shouldn't happen
                pass
            else:
                wb[syn] ^= 1
        # data bits: positions 3,5,6,7 = d0(low),d1,d2,d3? "data positions 3,5,6,7 low data bit first"
        d = [wb[3], wb[5], wb[6], wb[7]]
        msg = d[0] | (d[1]<<1) | (d[2]<<2) | (d[3]<<3)
        out.append(msg)
    # serialize each message as exactly message_bits bits MSB first
    bits = []
    for m in out:
        bits += [(m >> (r["message_bits"]-1-i)) & 1 for i in range(r["message_bits"])]
    # remove pad from end
    if r.get("pad_bits"):
        bits = bits[:len(bits)-r["pad_bits"]]
    return int_of(bits)

# --- Records 1,2: cyclic multiply-by-generator codes ---
def cyclic_decode(r, word_bits):
    gen = r["generator"]
    k = r["message_bits"]
    n = word_bits
    # code = msg * gen (poly). Codeword space = multiples of gen with deg < n.
    # message ints 0..2^k-1; codeword = m*gen. Find nearest codeword to received.
    msgs = list(range(1 << k))
    cws = [m * gen for m in msgs if (m*gen).bit_length() <= n]
    out = []
    for w in r["words"]:
        best = min(cws, key=lambda c: bin(c ^ w).count("1"))
        # find msg
        m = best // gen
        out.append(m)
    bits = []
    for m in out:
        bits += [(m >> (k-1-i)) & 1 for i in range(k)]
    if r.get("pad_bits"):
        bits = bits[:len(bits)-r["pad_bits"]]
    return int_of(bits)

# --- Record 3: Reed Muller first order (32-bit words, 6-bit messages) ---
def rec3(r):
    out = []
    for w in r["words"]:
        best = None; bestd = 99
        for m in range(64):
            cw = 0
            for x in range(32):
                bit = parity(m & 31 & x) ^ ((m >> 5) & 1)
                cw |= bit << x
            d = bin(cw ^ w).count("1")
            if d < bestd:
                bestd = d; best = m
        out.append(best)
    bits = []
    for m in out:
        bits += [(m >> (r["message_bits"]-1-i)) & 1 for i in range(r["message_bits"])]
    return int_of(bits)

# --- Record 4: unstructured linear code ---
def rec4(r):
    basis = r["basis"]
    k = r["message_bits"]
    out = []
    for w in r["words"]:
        best = None; bestd = 99
        for m in range(1 << k):
            cw = 0
            for i in range(k):
                if (m >> i) & 1: cw ^= basis[i]
            d = bin(cw ^ w).count("1")
            if d < bestd:
                bestd = d; best = m
        out.append(best)
    bits = []
    for m in out:
        bits += [(m >> (k-1-i)) & 1 for i in range(k)]
    return int_of(bits)

# --- Record 5: convolutional ---
def rec5(r):
    bits = r["bits"]
    # Viterbi: states 0..3; output parity(z&7), parity(z&5) where z=((state<<1)|v)&7
    def outs(state, v):
        z = ((state << 1) | v) & 7
        return (parity(z & 7), parity(z & 5))
    INF = 10**9
    # two zero terminal bits at end
    n = len(bits)//2 - 2
    dp = {0: (0, [])}
    for t in range(n + 2):
        ndp = {}
        for st, (cost, path) in dp.items():
            for v in (0, 1):
                o1, o2 = outs(st, v)
                rc = (bits[2*t], bits[2*t+1]) if 2*t+1 < len(bits) else (0,0)
                c = cost + (o1 ^ rc[0]) + (o2 ^ rc[1])
                ns = ((st << 1) | v) & 3
                key = ns
                if key not in ndp or c < ndp[key][0]:
                    ndp[key] = (c, path + [v])
        dp = ndp
    # terminal: last two inputs must be 0
    final = dp.get(0)
    if final is None:
        # find min over states
        final = min(dp.values())
    return int_of(final[1][:n])

# --- Record 6: prime field evaluation code F257 ---
def rec6(r):
    rows = r["rows"]
    # degree <= 13, 14 coefficients (bytes), constant first. 5 observations erroneous;
    # missing abscissae are erasures. Use RS-style decoding: find poly of deg<=13 agreeing
    # with >= len-5 points. Brute force: choose 14 consistent points? n rows ~ 25. Errors 5.
    # Use Berlekamp-Welch over F257 with erasures at missing abscissae? Missing abscissae are
    # simply not observed. So: we have |rows| observations, up to 5 wrong. Find poly deg<=13
    # matching at least len(rows)-5 points.
    P = 257
    pts = [(x, y) for x, y in rows]
    K = 14
    n = len(pts)
    # try: for each subset of size K+... too many. Instead: brute-force error positions is C(25,5) ~ 53k,
    # for each, solve linear system with 14 good points, verify.
    import itertools
    def solve(points):
        A = [[pow(x, i, P) for i in range(K)] + [y] for x, y in points]
        # gaussian elimination mod P
        A = [row[:] for row in A]
        for c in range(K):
            piv = next((r for r in range(c, len(A)) if A[r][c] % P), None)
            if piv is None: return None
            A[c], A[piv] = A[piv], A[c]
            inv = pow(A[c][c], -1, P)
            A[c] = [(v * inv) % P for v in A[c]]
            for r2 in range(len(A)):
                if r2 != c and A[r2][c]:
                    f = A[r2][c]
                    A[r2] = [(A[r2][j] - f * A[c][j]) % P for j in range(K+1)]
        return [A[i][K] for i in range(K)]
    # Pick candidate sets: iterate over combinations of 14 rows out of n (choose consistent).
    # n=25ish, C(25,14)=4.4M too many. Smarter: error-locating via consistency votes on random 14-subsets.
    import random
    random.seed(1)
    coeff = None
    for _ in range(400):
        sub = random.sample(pts, K)
        c = solve(sub)
        if c is None: continue
        # count agreements
        agree = 0
        for x, y in pts:
            v = sum(c[i]*pow(x, i, P) for i in range(K)) % P
            if v == y: agree += 1
        if agree >= n - 5:
            # refine: solve using agreeing points only
            good = [(x, y) for x, y in pts if (sum(c[i]*pow(x, i, P) for i in range(K)) % P) == y]
            c2 = solve(good[:K])
            coeff = c2 if c2 is not None else c
            break
    assert coeff is not None, "no consistent polynomial"
    return coeff  # bytes constant first

# --- Record 7: quaternary majority ---
def rec7(r):
    out = []
    for sym in r["words"]:
        d = max(range(4), key=lambda d: sym.count(d))
        out.append(d)
    by = 0
    for d in out:  # four digits per byte, MSB first
        by = (by << 2) | d
    return [by] if len(out) == 4 else None

def rec7_full(r):
    digits = []
    for sym in r["words"]:
        digits.append(max(range(4), key=lambda d: sym.count(d)))
    out = []
    for i in range(0, len(digits), 4):
        by = 0
        for d in digits[i:i+4]: by = (by << 2) | d
        out.append(by)
    return out

# --- Record 8: product parity tiles ---
def rec8(r):
    out = []
    for tile in r["tiles"]:
        grid = tile
        # find bit error: check row parities and column parities
        rows_bad = [i for i in range(5) if sum(grid[i]) % 2]
        cols_bad = [j for j in range(5) if sum(grid[i][j] for i in range(5)) % 2]
        g = [row[:] for row in grid]
        if rows_bad and cols_bad:
            i, j = rows_bad[0], cols_bad[0]
            g[i][j] ^= 1
        # data = first 4x4 row-major MSB first
        bits = [g[i][j] for i in range(4) for j in range(4)]
        w = int_of(bits)
        out.append(w)
    bs = []
    for w in out:
        bs += [(w >> 8) & 0xFF, w & 0xFF]
    return bs

# --- Record 9: canonical prefix code ---
def rec9(r):
    lengths = r["lengths"]
    order = sorted(range(16), key=lambda s: (lengths[s], s))
    codes = {}
    code = 0
    prev_len = None
    for idx, s in enumerate(order):
        L = lengths[s]
        if prev_len is None:
            code = 0
        else:
            code = (code + 1) << (L - prev_len)
        codes[s] = (code, L)
        prev_len = L
    # decode bits
    bits = [int(c) for c in r["bits"]]
    out = []
    i = 0
    while i < len(bits):
        for s, (cv, cl) in codes.items():
            if i + cl <= len(bits):
                v = int_of(bits[i:i+cl])
                if v == cv:
                    out.append(s)
                    i += cl
                    break
        else:
            raise RuntimeError("decode stuck at " + str(i))
    # nibbles high then low
    bs = []
    for i2 in range(0, len(out), 2):
        bs.append((out[i2] << 4) | out[i2+1])
    return bs

# --- Record 10: punctured parity projection ---
def rec10(r):
    out = []
    for row in r["rows"]:
        masks = row["masks"]
        present = dict(row["present"])
        sols = []
        for byte in range(256):
            ok = True
            for idx, val in present.items():
                if parity(byte & masks[idx]) != val:
                    ok = False; break
            if ok: sols.append(byte)
        assert len(sols) == 1, (sols, row)
        out.append(sols[0])
    return out

def main():
    parts = []
    for i, r in enumerate(J["records"]):
        mode = r["mode"]
        if mode == "Extended Hamming":
            v = rec0(r)
            nb = r["message_bits"] * len(r["words"]) - r.get("pad_bits", 0)
            parts.append(int_of([(v >> (nb-1-i)) & 1 for i in range(nb)]))
        elif mode == "Binary BCH-like cyclic":
            parts.append(cyclic_decode(r, 15))
        elif mode == "Binary Golay":
            parts.append(cyclic_decode(r, 23))
        elif mode == "Reed Muller first order":
            parts.append(rec3(r))
        elif mode == "Unstructured binary linear code":
            parts.append(rec4(r))
        elif mode == "Convolutional transmission":
            parts.append(rec5(r))
        elif mode == "Prime-field evaluation code":
            parts.append(bytes(rec6(r)))
        elif mode == "Quaternary majority":
            parts.append(bytes(rec7_full(r)))
        elif mode == "Product parity tiles":
            parts.append(bytes(rec8(r)))
        elif mode == "Canonical prefix stream":
            parts.append(bytes(rec9(r)))
        elif mode == "Punctured parity projection":
            parts.append(bytes(rec10(r)))
        else:
            raise RuntimeError("unknown " + mode)
        print(f"record {i} ({mode}) -> {parts[-1].hex() if isinstance(parts[-1], bytes) else hex(parts[-1])}")
    # concatenate recovered record bytes; token = hex
    tok = b"".join(p if isinstance(p, bytes) else int_of_bytes(p) for p in parts)

def int_of_bytes(v):
    nb = (v.bit_length() + 7) // 8
    return v.to_bytes(nb, "big")

if __name__ == "__main__":
    main()
