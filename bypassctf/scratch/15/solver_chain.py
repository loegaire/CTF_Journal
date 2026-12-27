import sys, os, struct, hashlib, zlib, json, base64, io, wave, math, random, itertools
from collections import Counter, defaultdict
import numpy as np
from scipy.optimize import linprog, milp, LinearConstraint, Bounds

WAV_PATH = "/home/thinh/ctf/bypassctf/artifacts/15/Nocturne_Relay.wav"
SCRATCH = '/home/thinh/ctf/bypassctf/scratch/15/chain'
CACHE_PATH = os.path.join(SCRATCH, 'nr_cache.json')
DOMAIN = b'NR'
DISPATCH = 'DISPATCH-8BCA4C20891185CEC89E713653528083E810976A49B54148'

def load_entries():
    with open(WAV_PATH, 'rb') as f:
        raw = f.read()
    pos = 12
    chunks = {}
    while pos + 8 <= len(raw):
        cid = raw[pos:pos+4].decode('ascii')
        csz = struct.unpack('<I', raw[pos+4:pos+8])[0]
        chunks[cid] = raw[pos+8:pos+8+csz]
        pos += 8 + csz + (csz % 2)
    u16s = np.frombuffer(chunks['nARC'], dtype='<u2')
    low = u16s & 0xF
    stream = ((low[0::2] << 4) | low[1::2]).astype(np.uint8).tobytes()
    entries = []
    p = 0
    while p + 4 <= len(stream):
        L = struct.unpack('<I', stream[p:p+4])[0]
        entries.append(stream[p+4:p+4+L])
        p += 4 + L
    return entries

def decrypt_raw(entries, seq, prev_str):
    ct = entries[seq - 1]
    seed = DOMAIN + struct.pack('>I', seq) + prev_str.encode('utf-8')
    ks = hashlib.shake_256(seed).digest(len(ct))
    pt_comp = bytes(a ^ b for a, b in zip(ct, ks))
    return zlib.decompress(pt_comp)

def parse_records(pt):
    assert pt[:4] == b'NRC4', f"Bad magic: {pt[:16]}"
    p = 4
    recs = []
    while p + 4 <= len(pt):
        L = struct.unpack('<I', pt[p:p+4])[0]
        recs.append(json.loads(pt[p+4:p+4+L].decode('utf-8')))
        p += 4 + L
    assert p == len(pt)
    return recs

# ==================== Math & DSP Utilities ====================
def obs_by_name(rec):
    return {o['name']: o for o in rec['observations']}

def lagrange_coeffs(xs, ys, mod):
    k = len(xs)
    res = [0] * k
    for i in range(k):
        num = [1]
        den = 1
        xi = xs[i]
        for j in range(k):
            if i == j: continue
            xj = xs[j]
            nnum = [0] * (len(num) + 1)
            for d, c in enumerate(num):
                nnum[d] = (nnum[d] - c * xj) % mod
                nnum[d+1] = (nnum[d+1] + c) % mod
            num = nnum
            den = (den * (xi - xj)) % mod
        scale = (ys[i] * pow(den, -1, mod)) % mod
        for d, c in enumerate(num):
            res[d] = (res[d] + c * scale) % mod
    return res

def eval_poly(coeffs, x, mod):
    v = 0
    for c in reversed(coeffs):
        v = (v * x + c) % mod
    return v

def poly_mul(a, b, mod):
    res = [0] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        for j, cb in enumerate(b):
            res[i + j] = (res[i + j] + ca * cb) % mod
    return res

def tonelli_shanks(n, p):
    n %= p
    if n == 0: return 0
    assert pow(n, (p - 1) // 2, p) == 1
    if p % 4 == 3:
        return pow(n, (p + 1) // 4, p)
    q = p - 1; s = 0
    while q % 2 == 0: q //= 2; s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1: z += 1
    m = s; c = pow(z, q, p); t = pow(n, q, p); r = pow(n, (q + 1) // 2, p)
    while t != 1:
        i = 1; tmp = (t * t) % p
        while tmp != 1: tmp = (tmp * tmp) % p; i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m = i; c = (b * b) % p; t = (t * c) % p; r = (r * b) % p
    return r

def solve_mod(A, b, mod):
    n = len(b)
    M = [list(A[i]) + [b[i] % mod] for i in range(n)]
    for col in range(n):
        piv = next((r for r in range(col, n) if M[r][col] % mod != 0), None)
        if piv is None: return None
        M[col], M[piv] = M[piv], M[col]
        inv = pow(M[col][col], -1, mod)
        M[col] = [(v * inv) % mod for v in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [(M[r][c] - f * M[col][c]) % mod for c in range(n + 1)]
    return [M[i][n] for i in range(n)]

def load_wav_b64(b64):
    raw = base64.b64decode(b64)
    with wave.open(io.BytesIO(raw), 'rb') as w:
        fs = w.getframerate(); nch = w.getnchannels(); frames = w.readframes(w.getnframes())
    return fs, np.frombuffer(frames, dtype='<i2').reshape(-1, nch).astype(np.float64)

def hamming74_encode(nib):
    d1, d2, d3, d4 = (nib >> 3) & 1, (nib >> 2) & 1, (nib >> 1) & 1, nib & 1
    return [d1 ^ d2 ^ d4, d1 ^ d3 ^ d4, d1, d2 ^ d3 ^ d4, d2, d3, d4]

def hamming74_decode(cw):
    b = list(cw)
    syn = (b[0]^b[2]^b[4]^b[6]) + 2*(b[1]^b[2]^b[5]^b[6]) + 4*(b[3]^b[4]^b[5]^b[6])
    if syn != 0: b[syn - 1] ^= 1
    return (b[2] << 3) | (b[4] << 2) | (b[5] << 1) | b[6], syn != 0

def solve_gf2_system(rows, nvars):
    mat = list(rows)
    r = 0; piv_cols = []
    for col in range(nvars):
        piv = next((i for i in range(r, len(mat)) if (mat[i] >> col) & 1), None)
        if piv is None: continue
        mat[r], mat[piv] = mat[piv], mat[r]
        for i in range(len(mat)):
            if i != r and ((mat[i] >> col) & 1): mat[i] ^= mat[r]
        piv_cols.append(col); r += 1
    for i in range(r, len(mat)):
        if (mat[i] >> nvars) & 1: return None
    if len(piv_cols) < nvars: return None
    sol = 0
    for idx, col in enumerate(piv_cols):
        if (mat[idx] >> nvars) & 1: sol |= (1 << col)
    return sol

# ==================== Record Solvers ====================

def solve_unglossed_register(rec):
    obs = obs_by_name(rec)
    lex_obs = obs['compound-lexicon.json']['json']
    long_obs = obs['long-inscription.json']['json']
    symbols = lex_obs['symbols']
    min_l, max_l = lex_obs['minimum_lexeme_length'], lex_obs['maximum_lexeme_length']
    examples = lex_obs['examples']
    cands = {s: None for s in symbols}
    def ic(s, ns): cands[s] = set(ns) if cands[s] is None else (cands[s] & ns)
    for ex in examples:
        g, enc = ex['gloss'], ex['encoded']
        ic(g[0], {enc[:L] for L in range(min_l, max_l+1) if L <= len(enc)})
        ic(g[2], {enc[-L:] for L in range(min_l, max_l+1) if L <= len(enc)})
        mids = {enc[l0:len(enc)-l2] for l0 in range(min_l, max_l+1) for l2 in range(min_l, max_l+1) if min_l <= len(enc)-l0-l2 <= max_l}
        ic(g[1], mids)
    changed = True
    while changed:
        changed = False
        for ex in examples:
            a, b, c = ex['gloss']; enc = ex['encoded']
            va, vb, vc = set(), set(), set()
            for ca in cands[a]:
                if not enc.startswith(ca): continue
                rem = enc[len(ca):]
                for cc in cands[c]:
                    if not rem.endswith(cc): continue
                    mid = rem[:len(rem)-len(cc)]
                    if mid in cands[b]: va.add(ca); vb.add(mid); vc.add(cc)
            for s, v in [(a, va), (b, vb), (c, vc)]:
                if len(v) < len(cands[s]): cands[s] = v; changed = True
        fixed = {next(iter(v)) for v in cands.values() if len(v) == 1}
        for s in symbols:
            if len(cands[s]) > 1:
                nv = {w for w in cands[s] if all(not (w.startswith(fw) or fw.startswith(w)) for fw in fixed)}
                if len(nv) < len(cands[s]): cands[s] = nv; changed = True
    mapping = {s: next(iter(cands[s])) for s in symbols}
    rev = {w: s for s, w in mapping.items()}
    enc_long = long_obs['encoded']; out = []; pos = 0
    while pos < len(enc_long):
        for L in range(min_l, max_l+1):
            sub = enc_long[pos:pos+L]
            if sub in rev: out.append(rev[sub]); pos += L; break
    decoded = ''.join(out)
    assert len(decoded) == long_obs['symbol_count'] and (zlib.crc32(decoded.encode('ascii')) & 0xffffffff) == long_obs['crc32']
    return decoded + "|" + ",".join(mapping[s] for s in symbols)

def solve_serpentine_film(rec):
    j = rec['observations'][0]['json']
    alpha = j['alphabet']; target_sha = j['answer_sha256']; indices = j['indices']
    # Extract XOR constant from spec if different from 17
    import re
    m = re.search(r'XOR\s+(\d+)', rec['specification'])
    xor_k = int(m.group(1)) if m else 17
    grid = [None] * len(j['rows'])
    for y, pixels, mask_x in j['rows']:
        mask = mask_x ^ xor_k
        row = [(p ^ mask) for p in pixels]
        if y % 2 == 1: row = row[::-1]
        grid[y] = row
    flat = [v for row in grid for v in row]
    msg = ''.join(alpha[flat[i]] for i in indices)
    assert hashlib.sha256(msg.encode('ascii')).hexdigest() == target_sha
    return msg

def solve_binary_lattice(rec):
    j = rec['observations'][0]['json']
    W = j['width']; traces = j['traces']; capture = j['capture']; max_f = j['max_faults_per_output_bit']
    aug_xs = [(x | (1 << W)) for x, y in traces]
    rng = random.Random(42)
    A_rows = []; b_vec = 0
    for bit in range(W):
        ys = [(y >> bit) & 1 for x, y in traces]
        found = None
        for _ in range(100000):
            idxs = rng.sample(range(len(traces)), W + 1)
            sol = solve_gf2_system([aug_xs[i] | (ys[i] << (W + 1)) for i in idxs], W + 1)
            if sol is None: continue
            bad = sum(1 for i in range(len(traces)) if (bin(aug_xs[i] & sol).count('1') & 1) != ys[i])
            if bad <= max_f: found = sol; break
        assert found is not None
        A_rows.append(found & ((1 << W) - 1))
        if (found >> W) & 1: b_vec |= (1 << bit)
    aug = [A_rows[i] | (1 << (W + i)) for i in range(W)]
    for col in range(W):
        piv = next(i for i in range(col, W) if (aug[i] >> col) & 1)
        aug[col], aug[piv] = aug[piv], aug[col]
        for i in range(W):
            if i != col and ((aug[i] >> col) & 1): aug[i] ^= aug[col]
    A_inv = [row >> W for row in aug]
    hex_w = (W + 3) // 4
    out = []
    for y in capture:
        yb = y ^ b_vec; x = 0
        for i in range(W):
            if bin(A_inv[i] & yb).count('1') & 1: x |= (1 << i)
        out.append(f"{x:0{hex_w}x}")
    return ",".join(out)

def solve_reordered_alphabet(rec):
    obs = obs_by_name(rec)
    card = obs['card.json']['json']; records = obs['records.json']['json']
    p2c = {}
    for ex in card['examples']:
        std = base64.b32encode(bytes.fromhex(ex['raw'])).decode('ascii').rstrip('=')
        for cs, ce in zip(std, ex['encoded']): p2c[ce] = cs
    valid = {}
    for r in records:
        c = r['content']
        if (zlib.crc32(c.encode('ascii')) & 0xffffffff) == r['crc32']: valid[r['order']] = c
    joined = ''.join(valid[k] for k in sorted(valid))
    trans = ''.join(p2c[ch] for ch in joined)
    trans += '=' * ((-len(trans)) % 8)
    ds = base64.b32decode(trans)
    assert len(ds) == card['size'] and hashlib.sha256(ds).hexdigest() == card['archive_sha256']
    return ds[256:256+48].decode('ascii')

def solve_lane_permutation(rec):
    obs = obs_by_name(rec)
    card = obs['card.json']['json']; W = card['width']
    pairs = [(bytes.fromhex(a), bytes.fromhex(b)) for a, b in card['calibration']]
    lane_map = {}
    for c in range(W):
        best = None
        for p in range(W):
            mask, votes = Counter(em[c] ^ orig[p] for orig, em in pairs).most_common(1)[0]
            if best is None or votes > best[0]: best = (votes, p, mask)
        lane_map[c] = (best[1], best[2])
    lanes = {int(o['name'].split('/')[1].split('.')[0]): base64.b64decode(o['base64']) for o in rec['observations'] if o['name'].startswith('lanes/')}
    nwords = len(lanes[0]); out = bytearray(nwords * W)
    for c in range(W):
        p, mask = lane_map[c]; col = lanes[c]
        for row in range(nwords): out[row * W + p] = col[row] ^ mask
    stream = bytes(out[:card['size']])
    assert hashlib.sha256(stream).hexdigest() == card['archive_sha256']
    return stream[256:256+48].decode('ascii')

def solve_latent_channel(rec):
    aut = rec['observations'][0]['json']
    states = aut['states']; tc = aut['transition_cost']; ec = aut['emission_cost']
    start_i = aut['start'] if isinstance(aut['start'], int) else states.index(aut['start'])
    term_i = aut['terminal'] if isinstance(aut['terminal'], int) else states.index(aut['terminal'])
    obs_seq = aut['observations']; S = len(states); T = len(obs_seq); INF = 10**18
    dp = [(tc[start_i][j] + ec[j][obs_seq[0]], states[j]) for j in range(S)]
    for t in range(1, T):
        ot = obs_seq[t]; ndp = []
        for j in range(S):
            em = ec[j][ot]; best = (INF, None)
            for i in range(S):
                cand = (dp[i][0] + tc[i][j] + em, dp[i][1] + states[j])
                if best[1] is None or cand < best: best = cand
            ndp.append(best)
        dp = ndp
    return f"{dp[term_i][0]}|{dp[term_i][1]}"

def solve_projection_calc(rec):
    p0 = rec['observations'][0]['json']
    W, H, max_c, faults = p0['width'], p0['height'], p0['max_cell'], p0['faults']
    N = W * H; meas = p0['measurements']; M = len(meas)
    A_eq = []; b_eq = []
    for r in range(H):
        v = np.zeros(N); v[r*W:(r+1)*W] = 1; A_eq.append(v); b_eq.append(p0['row_totals'][r])
    for c in range(W):
        v = np.zeros(N); v[c::W] = 1; A_eq.append(v); b_eq.append(p0['column_totals'][c])
    A_eq = np.array(A_eq); b_eq = np.array(b_eq)
    ids = [m['id'] for m in meas]
    Pm = np.array([m['mask'] for m in meas], dtype=float)
    ym = np.array([m['reading'] for m in meas], dtype=float)
    c_obj = np.concatenate([np.zeros(N), np.ones(2*M)])
    A_all = np.vstack([np.hstack([A_eq, np.zeros((len(A_eq), 2*M))]), np.hstack([Pm, -np.eye(M), np.eye(M)])])
    res = linprog(c_obj, A_eq=A_all, b_eq=np.concatenate([b_eq, ym]), bounds=[(0, max_c)]*N + [(0, None)]*(2*M), method='highs')
    x = np.round(res.x[:N]).astype(int)
    bad = np.where(np.abs(Pm @ x - ym) > 1e-6)[0]
    if len(bad) != faults or np.any(A_eq @ x != b_eq) or np.max(np.abs(res.x[:N] - x)) > 1e-5:
        BigM = 500.0
        r_m = milp(c=np.zeros(N+M), integrality=np.ones(N+M),
                   bounds=Bounds(np.zeros(N+M), np.concatenate([np.full(N, max_c), np.ones(M)])),
                   constraints=[
                       LinearConstraint(np.hstack([A_eq, np.zeros((len(A_eq), M))]), b_eq, b_eq),
                       LinearConstraint(np.hstack([Pm, -BigM*np.eye(M)]), -np.inf, ym),
                       LinearConstraint(np.hstack([Pm, BigM*np.eye(M)]), ym, np.inf),
                       LinearConstraint(np.concatenate([np.zeros(N), np.ones(M)]).reshape(1, -1), faults, faults),
                   ])
        assert r_m.success
        x = np.round(r_m.x[:N]).astype(int)
        bad = np.where(np.abs(Pm @ x - ym) > 1e-6)[0]
    assert len(bad) == faults
    return ''.join(str(v) for v in x) + "|" + ",".join(sorted(ids[i] for i in bad))

def solve_broken_directory(rec):
    obs = obs_by_name(rec)
    card = obs['directory-card.json']['json']
    n_blocks = card['blocks']; term_crc = card['terminal_crc32']; target_sha = card['archive_sha256']
    def try_dec(raw):
        res = []
        if len(raw) < 8: return res
        for rev_t, (ptag, ordn, plen, crc) in [('A', struct.unpack('<BBHI', raw[:8])),
                                               ('B', (lambda c, o, p, l: (p, o, l, c))(*struct.unpack('>IBBH', raw[:8])))]:
            if 8 + plen != len(raw) or plen % 2 != 0 or ordn >= 8: continue
            w = (ptag ^ (ordn * 29)) & 0xFF
            unw = bytes(b ^ w for b in raw[8:])
            deltas = bytearray(); ok = True
            for i in range(0, len(unw), 2):
                cnt, val = (unw[i], unw[i+1]) if rev_t == 'A' else (unw[i+1], unw[i])
                if cnt == 0: ok = False; break
                deltas.extend([val] * cnt)
            if not ok: continue
            pt = bytearray(); prev = 0
            for d in deltas: prev ^= d; pt.append(prev)
            if (zlib.crc32(pt) & 0xffffffff) == crc:
                res.append((rev_t, ptag, ordn, crc, bytes(pt)))
        return res
    by_key = defaultdict(list)
    for o in rec['observations']:
        if not o['name'].startswith('fragments/'): continue
        for dec in try_dec(base64.b64decode(o['base64'])):
            by_key[(dec[2], dec[1])].append((o['name'], *dec))
    can_reach = [set() for _ in range(n_blocks + 1)]
    for (o, ptag), nodes in by_key.items():
        if o == (n_blocks - 1) % 8:
            for n in nodes:
                if n[4] == term_crc: can_reach[n_blocks - 1].add(ptag)
    for step in range(n_blocks - 2, -1, -1):
        for (o, ptag), nodes in by_key.items():
            if o == step % 8:
                for n in nodes:
                    if (n[4] & 0xFF) in can_reach[step + 1]: can_reach[step].add(ptag)
    sols = []
    def dfs(step, ptag, used, path):
        if step == n_blocks:
            full = b''.join(n[5] for n in path)
            if hashlib.sha256(full).hexdigest() == target_sha: sols.append(full)
            return
        for n in by_key.get((step % 8, ptag), []):
            if n[0] in used: continue
            if step == n_blocks - 1:
                if n[4] != term_crc: continue
            elif (n[4] & 0xFF) not in can_reach[step + 1]: continue
            used.add(n[0]); path.append(n)
            dfs(step + 1, n[4] & 0xFF, used, path)
            path.pop(); used.remove(n[0])
    dfs(0, 0, set(), [])
    assert len(sols) == 1
    return sols[0].decode('utf-8')

def solve_detuned_pilot(rec):
    obs = obs_by_name(rec)
    card = obs['receiver-card.json']['json']
    fs_p, pcm_p = load_wav_b64(obs['pilot.wav']['base64'])
    fs_r, pcm_r = load_wav_b64(obs['receiver.wav']['base64'])
    p_dif = (pcm_p[:, 0] - pcm_p[:, 1]) / 2.0
    r_dif = (pcm_r[:, 0] - pcm_r[:, 1]) / 2.0
    idx = np.where(np.abs(p_dif) > 50)[0]
    splits = np.where(np.diff(idx) > 20)[0] + 1
    pb = []
    for g in np.split(idx, splits):
        s, e = int(g[0]), int(g[-1]) + 1
        while s > 0 and abs(p_dif[s-1]) > 0: s -= 1
        while e < len(p_dif) and abs(p_dif[e]) > 0: e += 1
        pb.append((s, e))
    durs = [e - s for s, e in pb]
    ratio = durs[0] / card['nominal_pilot_samples'][0]
    lows = [f / ratio for f in card['low_nominal_hz']]
    highs = [f / ratio for f in card['high_nominal_hz']]
    alpha = card['alphabet']; sync = card['sync']; nsym = len(sync) + card['payload_symbols'] + 7
    def dec_sym(seg):
        t = np.arange(len(seg)) / fs_r
        il = int(np.argmax([abs(np.sum(seg * np.exp(-2j*np.pi*f*t))) for f in lows]))
        ih = int(np.argmax([abs(np.sum(seg * np.exp(-2j*np.pi*f*t))) for f in highs]))
        return alpha[il * len(highs) + ih]
    nz = np.where(np.abs(r_dif) > 50)[0]
    sg = int(nz[0])
    while sg > 0 and abs(r_dif[sg-1]) > 0: sg -= 1
    lo_s, hi_s = card['start_interval']
    for fi in (0, 1):
        for s0 in [sg, sg-1, sg+1, sg-2, sg+2]:
            if not (lo_s <= s0 <= hi_s): continue
            pos = s0; syms = []
            for i in range(nsym):
                d = durs[(fi + i) % 2]
                if pos + d > len(r_dif): break
                syms.append(dec_sym(r_dif[pos:pos+d])); pos += d
            s_str = ''.join(syms)
            if len(s_str) == nsym and s_str.startswith(sync):
                msg = s_str[len(sync):len(sync)+card['payload_symbols']]
                crc_v = 0
                for ch in s_str[len(sync)+card['payload_symbols']:]: crc_v = crc_v * 32 + alpha.index(ch)
                if crc_v == (zlib.crc32(msg.encode('ascii')) & 0xffffffff):
                    return msg
    raise RuntimeError("Detuned Pilot failed")

def solve_resonance_kernel(rec):
    obs = obs_by_name(rec)
    cal = obs['impulse-calibration.json']['json']; ring = obs['shuffled-ring.json']['json']
    K = cal['kernel_length']; c_lo, c_hi = cal['coefficient_range']; b_lo, b_hi = cal['bias_range']
    X = np.array([t[0] for t in cal['trials']], dtype=float)
    y = np.array([t[1] for t in cal['trials']], dtype=float); M = len(y)
    res = linprog(np.concatenate([np.zeros(K), np.ones(2*M)]),
                  A_eq=np.hstack([X[:, 1:], np.ones((M, 1)), np.eye(M), -np.eye(M)]),
                  b_eq=y - X[:, 0],
                  bounds=[(c_lo, c_hi)]*(K-1) + [(b_lo, b_hi)] + [(0, None)]*(2*M), method='highs')
    params = np.round(res.x[:K]).astype(int)
    coeffs = [1] + [int(v) for v in params[:K-1]]; bias = int(params[K-1])
    assert int(np.sum(X @ np.array(coeffs) + bias != y)) == cal['faults']
    hist = list(ring['history_oldest_first']); samples = ring['samples']; tcrc = ring['message_crc32']
    for rot in range(len(samples)):
        ys = samples[rot:] + samples[:rot]; xs = list(hist); ok = True
        for yn in ys:
            xn = yn - bias - sum(coeffs[k] * xs[-k] for k in range(1, K))
            if not (0 <= xn <= 127): ok = False; break
            xs.append(xn)
        if ok:
            mb = bytes(xs[len(hist):])
            if (zlib.crc32(mb) & 0xffffffff) == tcrc:
                return mb.decode('ascii') + "|" + ",".join(str(v) for v in coeffs + [bias])
    raise RuntimeError("Resonance Kernel failed")

def solve_feedback_alphabet(rec):
    j = rec['observations'][0]['json']
    probes = j['probes']; target = j['target']; tsha = j['answer_sha256']; MOD = 251
    a_votes = Counter()
    for i in range(1, len(probes[0][0])):
        for p1 in range(len(probes)):
            m1, c1 = probes[p1]
            for p2 in range(p1 + 1, len(probes)):
                m2, c2 = probes[p2]
                dc = (c1[i-1] - c2[i-1]) % MOD
                if dc == 0: continue
                dd = ((c1[i] - m1[i]) - (c2[i] - m2[i])) % MOD
                a_votes[(dd * pow(dc, -1, MOD)) % MOD] += 1
    a = a_votes.most_common(1)[0][0]
    for period in range(5, 11):
        k = [Counter((c[i] - m[i] - a*c[i-1]) % MOD for m, c in probes for i in range(1, len(m)) if i % period == r).most_common(1)[0][0] for r in range(period)]
        iv = Counter(((c[0] - m[0] - k[0]) * pow(a, -1, MOD)) % MOD for m, c in probes).most_common(1)[0][0]
        prev_c = iv; ms = []
        for i, ci in enumerate(target):
            ms.append((ci - k[i % period] - a * prev_c) % MOD); prev_c = ci
        if all(0 <= x < 128 for x in ms):
            msg = bytes(ms).decode('ascii')
            if hashlib.sha256(msg.encode('ascii')).hexdigest() == tsha: return msg
    raise RuntimeError("Feedback Alphabet failed")

def solve_lost_codebook(rec):
    j = rec['observations'][0]['json']
    partial = j['partial_lengths']; erased = j['erased_length_multiset']; nl = j['lanes']
    tx = j['transmitted_bits']; Lb = len(tx); wins = j['burst_windows']; bls = j['burst_lengths']
    pt_len = j['plaintext_length']; tcrc = j['crc32']
    missing = sorted(ch for ch, l in partial.items() if l is None)
    llens = [(Lb - l + nl - 1) // nl for l in range(nl)]
    loffs = [0]
    for ll in llens[:-1]: loffs.append(loffs[-1] + ll)
    tx2de = [0] * Lb
    for l in range(nl):
        for k in range(llens[l]): tx2de[loffs[l] + k] = k * nl + l
    de_base = [0] * Lb
    for t, ch in enumerate(tx): de_base[tx2de[t]] = 1 if ch == '1' else 0
    def gen_b(w): return [(st, bl, [tx2de[t] for t in range(st, st+bl)]) for bl in bls for st in range(w[0], w[1]-bl+1)]
    b1s, b2s = gen_b(wins[0]), gen_b(wins[1])
    def build_trie(lens):
        items = sorted(lens.items(), key=lambda kv: (kv[1], kv[0]))
        code = 0; pl = 0; Lf = [-1]; Rg = [-1]; Sy = [None]
        for ch, ln in items:
            if pl > 0: code = (code + 1) << (ln - pl)
            pl = ln; nd = 0
            for sh in range(ln - 1, -1, -1):
                bit = (code >> sh) & 1; nxt = Rg[nd] if bit else Lf[nd]
                if nxt == -1:
                    nxt = len(Lf); Lf.append(-1); Rg.append(-1); Sy.append(None)
                    if bit: Rg[nd] = nxt
                    else: Lf[nd] = nxt
                nd = nxt
            Sy[nd] = ch
        return Lf, Rg, Sy
    bits = list(de_base)
    for perm in sorted(set(itertools.permutations(erased))):
        lens = dict(partial)
        for ch, ln in zip(missing, perm): lens[ch] = ln
        Lf, Rg, Sy = build_trie(lens)
        for st1, bl1, i1 in b1s:
            for i in i1: bits[i] ^= 1
            for st2, bl2, i2 in b2s:
                for i in i2: bits[i] ^= 1
                out = []; nd = 0; ok = True
                for b in bits:
                    nd = Rg[nd] if b else Lf[nd]
                    if nd == -1: ok = False; break
                    s = Sy[nd]
                    if s is not None:
                        out.append(s)
                        if len(out) > pt_len: ok = False; break
                        nd = 0
                if ok and nd == 0 and len(out) == pt_len:
                    pt = ''.join(out)
                    if (zlib.crc32(pt.encode('ascii')) & 0xffffffff) == tcrc:
                        return f"{pt}|{st1}:{bl1},{st2}:{bl2}|" + ",".join(f"{ch}:{ln}" for ch, ln in zip(missing, perm))
                for i in i2: bits[i] ^= 1
            for i in i1: bits[i] ^= 1
    raise RuntimeError("Lost Codebook failed")

def solve_overlapping_frames(rec):
    obs = obs_by_name(rec)
    rc = obs['receiver.json']['json']
    cap = np.frombuffer(base64.b64decode(obs['capture.i16']['base64']), dtype='<i2').astype(np.float64)
    pil = np.frombuffer(base64.b64decode(obs['pilot.i16']['base64']), dtype='<i2').astype(np.float64)
    best_bp = None
    for base in rc['base_candidates']:
        for p in rc['extra_period_candidates']:
            wv = []; ci = 1; sgn = 1.0
            while len(wv) < len(pil):
                wv.extend([sgn] * (base + (1 if ci % p == 0 else 0))); sgn = -sgn; ci += 1
            w = np.array(wv[:len(pil)])
            corr = abs(np.dot(pil, w)) / (np.linalg.norm(pil) * np.linalg.norm(w))
            if best_bp is None or corr > best_bp[0]: best_bp = (corr, base, p)
    _, base, p = best_bp
    sync_bits = [int(c) for c in rc['sync']]; n_nib = 2 * rc['payload_bytes']
    total_bits = len(sync_bits) + 7 * n_nib; clen = len(rc['chip_candidates'][0])
    cdurs = np.array([base + (1 if i % p == 0 else 0) for i in range(1, total_bits * clen + 1)])
    cstarts = np.concatenate([[0], np.cumsum(cdurs)]); fsamp = int(cstarts[-1])
    sc = len(sync_bits) * clen; ssamp = int(cstarts[sc]); lo_s, hi_s = rc['start_interval']
    for code_raw in rc['chip_candidates']:
        code = np.array(code_raw, dtype=np.float64)
        if set(code_raw) <= {0, 1}: code = 2.0 * code - 1.0
        sw = np.repeat(np.concatenate([(1.0 if b else -1.0) * code for b in sync_bits]), cdurs[:sc])
        corrs = np.correlate(cap[lo_s : hi_s + ssamp], sw, mode='valid')
        for off in np.argsort(np.abs(corrs))[-5:][::-1]:
            st = lo_s + int(off); val = corrs[off]
            if st + fsamp > len(cap): continue
            cs = np.concatenate([[0.0], np.cumsum(cap[st : st + fsamp])])
            bscores = (cs[cstarts[1:]] - cs[cstarts[:-1]]).reshape(total_bits, clen) @ code
            for psgn in [1.0 if val > 0 else -1.0, -1.0 if val > 0 else 1.0]:
                bits = [1 if psgn * s > 0 else 0 for s in bscores]
                if sum(a != b for a, b in zip(bits[:len(sync_bits)], sync_bits)) > 2: continue
                pb = bits[len(sync_bits):]
                cols = [pb[c*n_nib:(c+1)*n_nib] for c in range(7)]
                nibs = [hamming74_decode([cols[c][i] for c in range(7)])[0] for i in range(n_nib)]
                bs = bytes((nibs[i] << 4) | nibs[i+1] for i in range(0, n_nib, 2))
                if (zlib.crc32(bs[:-4]) & 0xffffffff) == struct.unpack('>I', bs[-4:])[0]:
                    return bs[:-4].decode('ascii')
    raise RuntimeError("Overlapping Frames failed")

def solve_sequence_alignment(rec):
    al = rec['observations'][0]['json']
    s1, s2, sub, ins, dele = al['first'], al['second'], al['substitution'], al['insertion'], al['deletion']
    n1, n2 = len(s1), len(s2); INF = 10**18
    dp = [[INF]*(n2+1) for _ in range(n1+1)]; dp[n1][n2] = 0
    for i in range(n1-1, -1, -1): dp[i][n2] = dele[s1[i]] + dp[i+1][n2]
    for j in range(n2-1, -1, -1): dp[n1][j] = ins[s2[j]] + dp[n1][j+1]
    for i in range(n1-1, -1, -1):
        a = s1[i]; da = dele[a]; sa = sub[a]; dpi, dpi1 = dp[i], dp[i+1]
        for j in range(n2-1, -1, -1):
            b = s2[j]
            dpi[j] = min(da + dpi1[j], ins[b] + dpi[j+1], sa[b] + dpi1[j+1])
    ops = []; i = j = 0
    while i < n1 or j < n2:
        cur = dp[i][j]
        if i < n1 and dele[s1[i]] + dp[i+1][j] == cur: ops.append('D'); i += 1
        elif j < n2 and ins[s2[j]] + dp[i][j+1] == cur: ops.append('I'); j += 1
        else: ops.append('M'); i += 1; j += 1
    return f"{dp[0][0]}|{''.join(ops)}"

def solve_unwritten_parities(rec):
    j = rec['observations'][0]['json']
    W = j['width']; N = W * W
    known = {int(k): int(v) for k, v in j['known'].items()}
    unknowns = [i for i in range(N) if i not in known]
    uidx = {c: i for i, c in enumerate(unknowns)}; U = len(unknowns)
    rows = []
    for p in j['parities']:
        mask = 0; rhs = int(p['parity'])
        for c in p['cells']:
            if c in known: rhs ^= known[c]
            else: mask |= (1 << uidx[c])
        rows.append(mask | (rhs << U))
    sol = solve_gf2_system(rows, U)
    assert sol is not None
    grid = [known[i] if i in known else ((sol >> uidx[i]) & 1) for i in range(N)]
    ans = ''.join(str(v) for v in grid)
    assert (zlib.crc32(ans.encode('ascii')) & 0xffffffff) == j['checksum']
    return ans

def solve_fractional_press(rec):
    j = rec['observations'][0]['json']
    alpha = j['alphabet']; weights = j['weights']; L = j['length']
    num = int(j['tag_hex'], 16); den = 1 << j['denominator_power']
    W_sum = sum(weights); cum = [0]
    for w in weights: cum.append(cum[-1] + w)
    out = []
    for step in range(L):
        scaled = num * W_sum
        lo_k, hi_k = 0, len(alpha) - 1
        while lo_k < hi_k:
            mid = (lo_k + hi_k + 1) // 2
            if cum[mid] * den <= scaled: lo_k = mid
            else: hi_k = mid - 1
        out.append(alpha[lo_k])
        num = scaled - cum[lo_k] * den; den *= weights[lo_k]
        if step % 16 == 15:
            g = math.gcd(num, den)
            if g > 1: num //= g; den //= g
    ans = ''.join(out)
    assert (zlib.crc32(ans.encode('ascii')) & 0xffffffff) == j['crc32']
    return ans

def solve_sheared_codebook(rec):
    obs = obs_by_name(rec)
    cap = obs['capture.json']['json']; cal = obs['codebook-calibration.json']['json']
    tr = cal['training']; ct = [hamming74_encode(nib) for nib, _ in tr]
    perm, pol = [], []
    for e in range(7):
        best = max(((sum(1 for k, (_, o) in enumerate(tr) if o[e] == (ct[k][c] ^ p)), c, p) for c in range(7) for p in (0, 1)))
        perm.append(best[1]); pol.append(best[2])
    t2p = {item['tag']: item['actual_plane'] for item in cal['plane_tags']}
    wc = cap['word_count']; bs_str = cap['bits']
    ep = {t2p[tag]: [1 if ch == '1' else 0 for ch in bs_str[i*wc:(i+1)*wc]] for i, tag in enumerate(cap['planes'])}
    nibs = []
    for w in range(wc):
        cw = [0] * 7
        for e in range(7): cw[perm[e]] = ep[e][w] ^ pol[e]
        nibs.append(hamming74_decode(cw)[0])
    bs = bytes((nibs[i] << 4) | nibs[i+1] for i in range(0, len(nibs), 2))
    assert (zlib.crc32(bs[:-4]) & 0xffffffff) == struct.unpack('>I', bs[-4:])[0]
    return bs[:-4].decode('ascii') + "|" + ",".join(map(str, perm)) + "|" + "".join(map(str, pol))

def solve_triangular_function(rec):
    j = rec['observations'][0]['json']
    W = j['width']; probes = j['probes']; target = j['target']; tsha = j['answer_sha256']
    funcs = []
    for i in range(W):
        nl = 1 + i
        brows = [1 | ((x & ((1 << i) - 1)) << 1) for x, y in probes]
        rhss = [((y >> i) ^ (x >> i)) & 1 for x, y in probes]
        if i < 2:
            sol = solve_gf2_system([brows[k] | (rhss[k] << nl) for k in range(len(probes))], nl)
            funcs.append((sol & 1, sol >> 1, None))
        else:
            found = None; qn = min(len(probes), nl + 15)
            for u in range(i):
                for v in range(u + 1, i):
                    sol = solve_gf2_system([brows[k] | ((rhss[k] ^ (((probes[k][0]>>u)&1)&((probes[k][0]>>v)&1))) << nl) for k in range(qn)], nl)
                    if sol is None: continue
                    if all(((bin(brows[k] & sol).count('1') & 1) ^ (((probes[k][0]>>u)&1)&((probes[k][0]>>v)&1))) == rhss[k] for k in range(len(probes))):
                        found = (sol & 1, sol >> 1, (u, v)); break
                if found: break
            assert found is not None
            funcs.append(found)
    bpc = W // 8; out = bytearray()
    for y in target:
        x = 0
        for i in range(W):
            c0, lm, qp = funcs[i]
            val = c0 ^ (bin(x & lm).count('1') & 1)
            if qp is not None: val ^= ((x >> qp[0]) & 1) & ((x >> qp[1]) & 1)
            x |= ((((y >> i) & 1) ^ val) << i)
        out.extend(x.to_bytes(bpc, 'little'))
    mb = bytes(out).rstrip(b'\x00')
    assert hashlib.sha256(mb).hexdigest() == tsha
    return mb.decode('ascii')

def solve_erased_stripes(rec):
    obs = obs_by_name(rec); card = obs['card.json']['json']
    dl, bsz, ns = card['data_lanes'], card['block_bytes'], card['stripes']
    stripes = defaultdict(dict)
    for o in rec['observations']:
        if not o['name'].startswith('shards/'): continue
        b = base64.b64decode(o['base64'])
        sn, lane = struct.unpack('>HB', b[:3]); blk = b[3:3+bsz]
        assert (zlib.crc32(b[:3+bsz]) & 0xffffffff) == struct.unpack('>I', b[3+bsz:7+bsz])[0]
        stripes[sn][lane] = blk
    out = bytearray()
    for s in range(ns):
        d = stripes[s]; m = [l for l in range(dl + 1) if l not in d][0]
        if m < dl:
            rb = bytearray(bsz)
            for blk in d.values():
                for i in range(bsz): rb[i] ^= blk[i]
            d[m] = bytes(rb)
        for l in range(dl): out.extend(d[l])
    st = bytes(out[:card['size']])
    assert hashlib.sha256(st).hexdigest() == card['archive_sha256']
    return st[256:256+48].decode('ascii')

def solve_stripe_morgue(rec):
    obs = obs_by_name(rec); card = obs['rack-card.json']['json']
    P, deg, tlen, ncols, cpg = card['field'], card['degree'], card['classification_tag_bytes'], card['value_columns'], card['corrupt_per_group']
    K = deg + 1; groups = defaultdict(list)
    for o in rec['observations']:
        if not o['name'].startswith('shards/'): continue
        sid = o['name'].split('/')[-1].split('.')[0]; raw = base64.b64decode(o['base64'])
        groups[raw[:tlen].decode('ascii')].append((sid, raw[tlen], struct.unpack(f'>{ncols}H', raw[tlen+1:tlen+1+2*ncols])))
    chunks_d = {}; bad_ids = []
    for tag, items in sorted(groups.items()):
        for bp in itertools.combinations(range(len(items)), cpg):
            good = [items[i] for i in range(len(items)) if i not in bp]
            xsk = [g[1] for g in good[:K]]
            c0 = lagrange_coeffs(xsk, [g[2][0] for g in good[:K]], P)
            if not all(eval_poly(c0, g[1], P) == g[2][0] for g in good[K:]) or not all(0 <= c < 256 for c in c0): continue
            ac = [c0]; ok = True
            for col in range(1, ncols):
                cc = lagrange_coeffs(xsk, [g[2][col] for g in good[:K]], P)
                if not all(eval_poly(cc, g[1], P) == g[2][col] for g in good[K:]) or not all(0 <= c < 256 for c in cc): ok = False; break
                ac.append(cc)
            if ok:
                frame = bytes(ac[col][row] for row in range(K) for col in range(ncols))
                idx, l8 = frame[0], frame[1]; mb = frame[2:2+l8]
                if (zlib.crc32(frame[:2+l8]) & 0xffffffff) == struct.unpack('>I', frame[2+l8:6+l8])[0]:
                    chunks_d[idx] = mb.decode('ascii')
                    bad_ids.extend(items[i][0] for i in bp)
                    break
    return ''.join(chunks_d[i] for i in sorted(chunks_d)) + "|" + ",".join(sorted(bad_ids))

def solve_circular_multiplication(rec):
    j = rec['observations'][0]['json']
    P, probes, target, tsha = j['p'], j['probes'], j['target'], j['answer_sha256']; N = len(probes[0][0])
    k = None
    for x, y in probes:
        sol = solve_mod([[x[(i-j)%N] for j in range(N)] for i in range(N)], y, P)
        if sol is not None and all([sum(sol[j]*px[(i-j)%N] for j in range(N))%P for i in range(N)] == py for px, py in probes):
            k = sol; break
    Ck = [[k[(i-j)%N] for j in range(N)] for i in range(N)]
    out = bytearray()
    for y in target: out.extend(solve_mod(Ck, y, P))
    mb = bytes(out).rstrip(b'\x00')
    assert hashlib.sha256(mb).hexdigest() == tsha
    return mb.decode('ascii')

def solve_spectrum_card(rec):
    obs = obs_by_name(rec); card = obs['terminal-card.json']['json']
    fs_r, pcm_r = load_wav_b64(obs['recording.wav']['base64']); sig_r = pcm_r[:, 0]
    fs_t, pcm_t = load_wav_b64(obs['training.wav']['base64']); sig_t = pcm_t[:, 0]
    ts = card['training_symbols']; at = len(sig_t) // len(ts); cf = at / card['nominal_training_samples']
    nc = card['nominal_frequency_candidates']; ac = [f / cf for f in nc]
    def top2(seg, fs):
        t = np.arange(len(seg)) / fs
        mags = [abs(np.sum(seg * np.exp(-2j*np.pi*f*t))) for f in ac]
        o = np.argsort(mags)[::-1]; i1, i2 = sorted([int(o[0]), int(o[1])])
        return (nc[i1], nc[i2])
    s2p, p2s = {}, {}
    for idx, ch in enumerate(ts):
        pr = top2(sig_t[idx*at:(idx+1)*at], fs_t); s2p[ch] = pr; p2s[pr] = ch
    alpha = card['alphabet']; sync = card['sync']; nsym = len(sync) + card['payload_symbols'] + 7
    lo_s, hi_s = card['start_interval']
    dpairs = [(at, at+d) for d in card['actual_duration_delta_candidates']] + [(at+d, at) for d in card['actual_duration_delta_candidates']] + \
             [(at-d, at) for d in card['actual_duration_delta_candidates']] + [(at, at-d) for d in card['actual_duration_delta_candidates']]
    # Find onset
    nz = np.where(np.abs(sig_r) > 100)[0]; est = int(nz[0]) if len(nz) else lo_s
    for step_s in (8, 16, 4):
        for d0, d1 in dpairs:
            tot = sum(d0 if i % 2 == 0 else d1 for i in range(nsym))
            if est + tot > len(sig_r) + 500: continue
            for s0 in range(lo_s, hi_s + 1, step_s):
                pos = s0; ok = True
                for i in range(len(sync)):
                    d = d0 if i % 2 == 0 else d1
                    if pos + d > len(sig_r) or p2s.get(top2(sig_r[pos:pos+d], fs_r)) != sync[i]: ok = False; break
                    pos += d
                if not ok: continue
                syms = list(sync)
                for i in range(len(sync), nsym):
                    d = d0 if i % 2 == 0 else d1
                    if pos + d > len(sig_r): ok = False; break
                    ch = p2s.get(top2(sig_r[pos:pos+d], fs_r))
                    if ch is None: ok = False; break
                    syms.append(ch); pos += d
                if not ok: continue
                s_str = ''.join(syms); msg = s_str[len(sync):len(sync)+card['payload_symbols']]
                cv = 0
                for ch in s_str[len(sync)+card['payload_symbols']:]: cv = cv * 32 + alpha.index(ch)
                if cv == (zlib.crc32(msg.encode('ascii')) & 0xffffffff):
                    return msg + "|" + ",".join(f"{s2p[ch][0]}/{s2p[ch][1]}" for ch in alpha)
    raise RuntimeError("Spectrum Card failed")

def solve_calibration_film(rec):
    obs = obs_by_name(rec); card = obs['card.json']['json']; raw = base64.b64decode(obs['film.ppm']['base64'])
    i = 0; toks = []
    while len(toks) < 4:
        while raw[i:i+1] in b' \t\r\n': i += 1
        j = i
        while raw[j:j+1] not in b' \t\r\n': j += 1
        toks.append(raw[i:j].decode('ascii')); i = j
    i += 1; W, H = int(toks[1]), int(toks[2]); rgb = raw[i:]
    reds = [[rgb[(y*W+x)*3] for x in range(W)] for y in range(H)]
    protos = {it['nibble']: sum(it['samples'])/len(it['samples']) for it in card['calibration']}
    for mode in (0, 1):
        nibs = []
        for y in range(H):
            row = reds[y]; sh = card['row_left_shifts'][y] % W
            un = (row[-sh:] + row[:-sh] if sh else row) if mode == 0 else (row[sh:] + row[:sh])
            for r in un: nibs.append(min(protos, key=lambda n: abs(protos[n] - r)))
        st = bytes((nibs[k]<<4)|nibs[k+1] for k in range(0, len(nibs), 2))[:card['size']]
        if hashlib.sha256(st).hexdigest() == card['archive_sha256']:
            return st[256:256+48].decode('ascii')
    raise RuntimeError("Calibration Film failed")

def solve_numbered_shares(rec):
    import re
    j = rec['observations'][0]['json']; P = j['p']; shares = j['shares']; tsha = j['answer_sha256']
    # Check degree and altered count from spec
    m_deg = re.search(r'degree-(\d+)', rec['specification'])
    deg = int(m_deg.group(1)) if m_deg else 11
    K = deg + 1
    pos_map = {((x*x + 17*x + 9) % P, (x*x*x + 3*x) % P): x for x in range(1, 201)}
    pts = [(pos_map[(f1, f2)], y) for f1, f2, y in shares]
    rng = random.Random(123)
    for _ in range(100000):
        samp = rng.sample(pts, K)
        coeffs = lagrange_coeffs([p[0] for p in samp], [p[1] for p in samp], P)
        bad = sum(1 for x, y in pts if eval_poly(coeffs, x, P) != y)
        if bad <= 12:
            cand = ",".join(str(c) for c in coeffs)
            if hashlib.sha256(cand.encode('ascii')).hexdigest() == tsha: return cand
    raise RuntimeError("Numbered Shares failed")

def solve_column_cipher(rec):
    j = rec['observations'][0]['json']; B = 7
    p_blocks = [(inp[k:k+B], outp[k:k+B]) for inp, outp in j['probes'] for k in range(0, len(inp), B)]
    adj = []
    for i in range(B):
        cands = []
        for jj in range(B):
            mp, rv, ok = {}, {}, True
            for inp, outp in p_blocks:
                ci, cj = inp[i], outp[jj]
                if (ci in mp and mp[ci] != cj) or (cj in rv and rv[cj] != ci): ok = False; break
                mp[ci] = cj; rv[cj] = ci
            if ok: cands.append(jj)
        adj.append(cands)
    for perm in itertools.product(*adj):
        if len(set(perm)) != B: continue
        mp, rv, ok = {}, {}, True
        for inp, outp in p_blocks:
            for i in range(B):
                ci, cj = inp[i], outp[perm[i]]
                if (ci in mp and mp[ci] != cj) or (cj in rv and rv[cj] != ci): ok = False; break
                mp[ci] = cj; rv[cj] = ci
            if not ok: break
        if ok:
            tgt = j['target']
            ans = ''.join(rv[tgt[k:k+B][perm[i]]] for k in range(0, len(tgt), B) for i in range(B))[:j['length']]
            if hashlib.sha256(ans.encode('ascii')).hexdigest() == j['answer_sha256']: return ans
    raise RuntimeError("Column Cipher failed")

def solve_scarred_inscription(rec):
    j = rec['observations'][0]['json']; alpha = j['alphabet']; L = j['original_length']
    def ed(a, b):
        prev = list(range(len(b)+1))
        for i, ai in enumerate(a, 1):
            cur = [i] + [0]*len(b)
            for k, bk in enumerate(b, 1): cur[k] = min(prev[k]+1, cur[k-1]+1, prev[k-1]+(0 if ai==bk else 1))
            prev = cur
        return prev[-1]
    out = []
    for r in sorted(j['records'], key=lambda x: x['index']):
        copies, tcrc = r['copies'], r['crc32']
        cp = [c for c in copies if len(c) == L + 1]; found = None
        if cp:
            c0 = cp[0]; seen = set()
            for p in range(L + 1):
                base = c0[:p] + c0[p+1:]
                if base in seen: continue
                seen.add(base)
                if (zlib.crc32(base.encode('ascii')) & 0xffffffff) == tcrc and all(ed(base, c) <= 2 for c in copies):
                    found = base; break
                for i in range(L):
                    pre, suf, oc = base[:i], base[i+1:], base[i]
                    for ch in alpha:
                        if ch == oc: continue
                        cand = pre + ch + suf
                        if (zlib.crc32(cand.encode('ascii')) & 0xffffffff) == tcrc and all(ed(cand, c) <= 2 for c in copies):
                            found = cand; break
                    if found: break
                if found: break
        if found is None:
            c0 = copies[0]
            for p in range(L):
                for ic in alpha:
                    base = c0[:p] + ic + c0[p:]
                    if (zlib.crc32(base.encode('ascii')) & 0xffffffff) == tcrc and all(ed(base, c) <= 2 for c in copies):
                        found = base; break
                    if ed(base, copies[1]) > 3: continue
                    for i in range(L):
                        pre, suf = base[:i], base[i+1:]
                        for ch in alpha:
                            if ch == base[i]: continue
                            cand = pre + ch + suf
                            if (zlib.crc32(cand.encode('ascii')) & 0xffffffff) == tcrc and all(ed(cand, c) <= 2 for c in copies):
                                found = cand; break
                        if found: break
                    if found: break
                if found: break
        assert found is not None
        out.append(found)
    return ''.join(out)

def solve_transposed_bitplanes(rec):
    obs = obs_by_name(rec); card = obs['card.json']['json']; samples = card['samples']
    perm, pol = [], []
    for e in range(8):
        best = max(((sum(1 for sb, eb in samples if ((eb>>e)&1) == (((sb>>c)&1)^p)), c, p) for c in range(8) for p in (0, 1)))
        perm.append(best[1]); pol.append(best[2])
    planes = {}
    for o in rec['observations']:
        if not o['name'].startswith('planes/'): continue
        idx = int(o['name'].split('/')[1].split('.')[0]); raw = base64.b64decode(o['base64']); bits = bytearray()
        for p in range(0, len(raw), 5):
            bv, cnt = struct.unpack('<BI', raw[p:p+5]); bits.extend([bv]*cnt)
        planes[idx] = bits
    sz = card['size']; out = bytearray(sz)
    for e in range(8):
        pl, c, p = planes[e], perm[e], pol[e]
        for i in range(sz):
            if pl[i] ^ p: out[i] |= (1 << c)
    assert hashlib.sha256(out).hexdigest() == card['archive_sha256']
    return out[256:256+48].decode('ascii')

def solve_false_plates(rec):
    obs = obs_by_name(rec); card = obs['plate-card.json']['json']
    def parse_bmp(b64):
        raw = base64.b64decode(b64); off = struct.unpack('<I', raw[10:14])[0]; w, h = struct.unpack('<ii', raw[18:26])
        td = h < 0; h = abs(h); st = (w*3 + 3) & ~3; img = np.zeros((h, w, 3), dtype=np.uint8)
        for row in range(h):
            y = row if td else (h - 1 - row)
            img[y] = np.frombuffer(raw[off+row*st : off+row*st+w*3], dtype=np.uint8).reshape(w, 3)
        return img
    def find_c(img, col):
        ys, xs = np.where(np.all(img == col, axis=2)); pts = list(zip(xs.tolist(), ys.tolist())); used = [False]*len(pts); cs = []
        for i in range(len(pts)):
            if used[i]: continue
            comp = [pts[i]]; used[i] = True; q = [pts[i]]
            while q:
                cx, cy = q.pop()
                for j in range(len(pts)):
                    if not used[j] and abs(pts[j][0]-cx)<=2 and abs(pts[j][1]-cy)<=2: used[j]=True; comp.append(pts[j]); q.append(pts[j])
            cs.append((int(round(sum(p[0] for p in comp)/len(comp))), int(round(sum(p[1] for p in comp)/len(comp)))))
        return cs
    c00, c10, c01 = [np.array(c, dtype=np.uint8) for c in card['fiducial_bgr']]
    fb = card['frame_bytes']; parts = {0: [], 1: [], 2: []}
    for pi in range(4):
        ref = parse_bmp(obs[f'plate-{pi}-reference.bmp']['base64']); exp = parse_bmp(obs[f'plate-{pi}-exposed.bmp']['base64'])
        H, W, _ = ref.shape; xim = ref ^ exp
        p00s, p10s, p01s = find_c(ref, c00), find_c(ref, c10), find_c(ref, c01)
        fp = set()
        for x0, y0 in p00s:
            for x1, y1 in p10s:
                ux, uy = x1-x0, y1-y0
                if not ((ux==0)^(uy==0)): continue
                L2 = ux*ux+uy*uy
                for x2, y2 in p01s:
                    vx, vy = x2-x0, y2-y0
                    if not ((vx==0)^(vy==0)) or ux*vx+uy*vy!=0 or vx*vx+vy*vy!=L2: continue
                    if not all(0 <= x0+cx*ux+cy*vx < W and 0 <= y0+cx*uy+cy*vy < H for cx, cy in [(1,1),(15,1),(1,15),(15,15)]): continue
                    for co in (0, 1, 2):
                        bits = [int(xim[y0+x*uy+y*vy, x0+x*ux+y*vx, (x+2*y+co)%3]) & 1 for y in range(1,16) for x in range(1,16)][:fb*8]
                        bs = bytes(sum(bits[bi*8+k]<<(7-k) for k in range(8)) for bi in range(fb))
                        if bs[0] in (0,1,2) and bs[1]==20 and (zlib.crc32(bs[:22])&0xffffffff)==struct.unpack('>I', bs[22:26])[0]:
                            fp.add((bs[0], bs[2:22].decode('ascii')))
        for pidx, m in fp: parts[pidx].append(m)
    for m0 in parts[0]:
        for m1 in parts[1]:
            for m2 in parts[2]:
                full = m0 + m1 + m2
                if (zlib.crc32(full.encode('ascii')) & 0xffffffff) == card['combined_crc32']: return full
    raise RuntimeError("False Plates failed")

def solve_rotated_bit_bus(rec):
    j = rec['observations'][0]['json']; probes, target, tsha = j['probes'], j['target'], j['answer_sha256']
    perm, pol = [], []
    for e in range(32):
        best = max(((sum(1 for x, y in probes if ((y>>e)&1) == (((x>>c)&1)^p)), c, p) for c in range(32) for p in (0, 1)))
        perm.append(best[1]); pol.append(best[2])
    out = bytearray()
    for y in target:
        x = 0
        for e in range(32):
            if ((y>>e)&1) ^ pol[e]: x |= (1 << perm[e])
        out.extend(x.to_bytes(4, 'little'))
    ans = bytes(out).rstrip(b'\x00').decode('ascii')
    assert hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha
    return ans

def solve_chirp_alphabet(rec):
    j = rec['observations'][0]['json']; alpha = j['alphabet']; tsha = j['answer_sha256']
    pilot = np.array(j['pilot'], dtype=np.float64); rec_s = np.array(j['recording'], dtype=np.float64)
    N = len(pilot) // len(alpha); slopes = list(range(-16, 17)); n = np.arange(N, dtype=np.float64)
    # Extract starting bin from spec if different from 14
    import re
    mb = re.search(r'bin\s+(\d+)', rec['specification'])
    f0 = float(mb.group(1)) if mb else 14.0
    Bs = [np.vstack([np.cos(2*np.pi*(f0*(n/N) + 0.5*s*(n/N)**2)), np.sin(2*np.pi*(f0*(n/N) + 0.5*s*(n/N)**2))]).T for s in slopes]
    # Precompute orthonormal projections (Q matrices) for fast residual!
    Qs = [np.linalg.qr(B)[0] for B in Bs]
    s2c = {}
    for i, ch in enumerate(alpha):
        seg = pilot[i*N:(i+1)*N]
        bi = int(np.argmax([np.sum((Q.T @ seg)**2) for Q in Qs]))
        s2c[slopes[bi]] = ch
    valid_sis = [si for si, s in enumerate(slopes) if s in s2c]
    out = []
    for i in range(len(rec_s) // N):
        seg = rec_s[i*N:(i+1)*N]
        bi = max(valid_sis, key=lambda si: np.sum((Qs[si].T @ seg)**2))
        out.append(s2c[slopes[bi]])
    ans = ''.join(out)
    assert hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha
    return ans

def solve_twin_choirs(rec):
    j = rec['observations'][0]['json']; P, deg, bad_n = j['modulus'], j['degree_each'], j['bad_pairs']; K = deg + 1
    surv = [(r['x'], r['unordered_pair'][0], r['unordered_pair'][1]) for r in j['rows'] if r.get('unordered_pair') is not None]
    sum_pts = [(x, (y1 + y2) % P) for x, y1, y2 in surv]
    rng = random.Random(7); S_poly = None
    for _ in range(100000):
        samp = rng.sample(sum_pts, K)
        c = lagrange_coeffs([p[0] for p in samp], [p[1] for p in samp], P)
        bad = [i for i, (x, s) in enumerate(sum_pts) if eval_poly(c, x, P) != s]
        if len(bad) == bad_n: S_poly = c; bad_idx = set(bad); break
    good = [surv[i] for i in range(len(surv)) if i not in bad_idx]
    bads = [surv[i] for i in range(len(surv)) if i in bad_idx]
    ppts = [(x, (y1 * y2) % P) for x, y1, y2 in good]
    M_poly = lagrange_coeffs([p[0] for p in ppts[:2*deg+1]], [p[1] for p in ppts[:2*deg+1]], P)
    S2 = poly_mul(S_poly, S_poly, P)
    H = [(S2[i] - 4 * M_poly[i]) % P for i in range(2*deg + 1)]
    D = [0] * K; D[deg] = tonelli_shanks(H[2*deg], P); inv2d = pow((2*D[deg]) % P, -1, P)
    for k in range(1, K):
        s = sum(D[deg-jj]*D[deg-k+jj] for jj in range(1, k)) % P
        D[deg-k] = ((H[2*deg-k] - s) * inv2d) % P
    inv2 = pow(2, -1, P)
    Pp = [((S_poly[i] + D[i]) * inv2) % P for i in range(K)]
    Qp = [((S_poly[i] - D[i]) * inv2) % P for i in range(K)]
    vs, vl = sorted([Pp, Qp])
    return ",".join(map(str, vs)) + "|" + ",".join(map(str, vl)) + "|" + ",".join(map(str, sorted(x for x, _, _ in bads)))

def solve_textile_codec(rec):
    obs = obs_by_name(rec); card = obs['archive-card.json']['json']; cal = obs['codec-calibration.json']['json']
    mtf_init = [None] * len(cal['possible_characters'])
    for w in cal['witnesses']: mtf_init[w['index']] = Counter(w['observations']).most_common(1)[0][0]
    def inv_mtf(idxs):
        tbl = list(mtf_init); out = bytearray()
        for idx in idxs:
            if idx >= len(tbl): return None
            ch = tbl.pop(idx); out.append(ch); tbl.insert(0, ch)
        return bytes(out)
    def inv_bwt(Lb, tcrc):
        n = len(Lb); cnts = [0]*256
        for b in Lb: cnts[b] += 1
        sts = [0]*256; tot = 0
        for c in range(256): sts[c] = tot; tot += cnts[c]
        seen = [0]*256; LF = [0]*n
        for i, b in enumerate(Lb): LF[i] = sts[b] + seen[b]; seen[b] += 1
        ms = []
        for p in range(n):
            out = bytearray(n); idx = p
            for k in range(n-1, -1, -1): out[k] = Lb[idx]; idx = LF[idx]
            if idx == p and (zlib.crc32(out)&0xffffffff)==tcrc and out[2]==ord('|') and 48<=out[0]<=57 and 48<=out[1]<=57:
                ms.append(bytes(out))
        return ms
    by_idx = defaultdict(list)
    for o in rec['observations']:
        if not o['name'].startswith('weaves/'): continue
        raw = base64.b64decode(o['base64'])
        if len(raw) < 7: continue
        crc, sz, ptag = struct.unpack('>IHB', raw[:7]); rle = raw[7:]
        if len(rle) % 2 != 0: continue
        idxs = []; ok = True
        for i in range(0, len(rle), 2):
            if rle[i] == 0: ok = False; break
            idxs.extend([rle[i+1]] * rle[i])
        if not ok or len(idxs) != sz: continue
        Lb = inv_mtf(idxs)
        if Lb is None: continue
        for pt in inv_bwt(Lb, crc):
            by_idx[int(pt[:2].decode('ascii'))].append((ptag, crc, pt[3:].decode('ascii')))
    sols = []; np_c = card['parts']; tc = card['terminal_crc32']; ts = card['archive_sha256']
    def dfs(step, pl, path):
        if step == np_c:
            if path[-1][1] != tc: return
            cb = ''.join(b[2] for b in path)
            if hashlib.sha256(cb.encode('ascii')).hexdigest() == ts: sols.append(cb)
            return
        for blk in by_idx[step]:
            if pl is not None and blk[0] != pl: continue
            if step == np_c - 1 and blk[1] != tc: continue
            path.append(blk); dfs(step + 1, blk[1] & 0xFF, path); path.pop()
    dfs(0, 0, [])
    if not sols: dfs(0, None, [])
    assert len(sols) == 1
    return sols[0]

def solve_polyform_foundry(rec):
    j = rec['observations'][0]['json']
    W, H = j['width'], j['height']
    holes = {tuple(h) for h in j['holes']}
    pieces = j['pieces']
    anchors = {k: tuple(v) for k, v in j.get('anchors', {}).items()}
    valid_cells = [(x, y) for y in range(H) for x in range(W) if (x, y) not in holes]
    cell_idx = {c: i for i, c in enumerate(valid_cells)}
    full_mask = (1 << len(valid_cells)) - 1

    def transforms(pts):
        res = set()
        for sx in (1, -1):
            for sy in (1, -1):
                for sw in (False, True):
                    tp = [((y*sy, x*sx) if sw else (x*sx, y*sy)) for x, y in pts]
                    mx = min(p[0] for p in tp); my = min(p[1] for p in tp)
                    res.add(tuple(sorted((p[0]-mx, p[1]-my) for p in tp)))
        return list(res)

    pids = sorted(pieces.keys())
    placements = {}  # pid -> list of (mask, cells_sorted_yx)
    for pid in pids:
        anc = anchors.get(pid)
        pl = []
        seen_masks = set()
        for shape in transforms(pieces[pid]):
            if anc is not None:
                ax, ay = anc
                for sx, sy in shape:
                    dx, dy = ax - sx, ay - sy
                    gpts = [(x + dx, y + dy) for x, y in shape]
                    if all(p in cell_idx for p in gpts):
                        m = 0
                        for p in gpts: m |= (1 << cell_idx[p])
                        if m not in seen_masks:
                            seen_masks.add(m)
                            pl.append((m, sorted(gpts, key=lambda p: (p[1], p[0]))))
            else:
                for dx in range(W):
                    for dy in range(H):
                        gpts = [(x + dx, y + dy) for x, y in shape]
                        if all(p in cell_idx for p in gpts):
                            m = 0
                            for p in gpts: m |= (1 << cell_idx[p])
                            if m not in seen_masks:
                                seen_masks.add(m)
                                pl.append((m, sorted(gpts, key=lambda p: (p[1], p[0]))))
        placements[pid] = pl

    # Exact cover with MRV on pieces + cell coverability pruning
    # Precompute for each cell which (pid_idx, placement_idx) cover it
    n_p = len(pids)
    sol_map = {}

    def backtrack(used_mask, rem_pids):
        if not rem_pids:
            return used_mask == full_mask
        # Pick remaining piece with fewest valid placements
        best_pid = None
        best_opts = None
        for pid in rem_pids:
            opts = [pl for pl in placements[pid] if (pl[0] & used_mask) == 0]
            if not opts:
                return False
            if best_opts is None or len(opts) < len(best_opts):
                best_pid = pid; best_opts = opts
                if len(opts) == 1: break
        # Also check if any uncovered cell has 0 possible coverers (fast union check)
        union_m = used_mask
        for pid in rem_pids:
            for m, _ in placements[pid]:
                if (m & used_mask) == 0: union_m |= m
        if union_m != full_mask:
            return False
        next_rem = [p for p in rem_pids if p != best_pid]
        for m, gpts in best_opts:
            sol_map[best_pid] = gpts
            if backtrack(used_mask | m, next_rem):
                return True
        return False

    assert backtrack(0, pids), "Polyform Foundry failed"
    parts = [f"{pid}:" + ",".join(f"{x}.{y}" for x, y in sol_map[pid]) for pid in pids]
    return "|".join(parts)

def solve_interaction_ghost(rec):
    j = rec['observations'][0]['json']
    F = j['features']; B = j['bound']; corrupt = j['corrupt_rows']; rows = j['rows']
    X = np.array([r['features'] for r in rows], dtype=float)
    y = np.array([r['output'] for r in rows], dtype=float)
    ids = [r['id'] for r in rows]
    M = len(rows)
    n_p = 1 + F + 1  # intercept + F linear + 1 interaction

    # Try all pairs (a, b) with L1 LP first, then RANSAC fallback
    rng = random.Random(99)
    for a in range(F):
        for b in range(a + 1, F):
            A = np.column_stack([np.ones(M), X, X[:, a] * X[:, b]])
            res = linprog(np.concatenate([np.zeros(n_p), np.ones(2*M)]),
                          A_eq=np.hstack([A, np.eye(M), -np.eye(M)]),
                          b_eq=y,
                          bounds=[(-B, B)]*n_p + [(0, None)]*(2*M), method='highs')
            if res.success:
                w = np.round(res.x[:n_p]).astype(int)
                if w[-1] != 0 and np.all(np.abs(w) <= B):
                    bad = [i for i in range(M) if int(round(A[i] @ w)) != int(y[i])]
                    if len(bad) == corrupt:
                        return f"{a},{b}|" + ",".join(map(str, w)) + "|" + ",".join(sorted(ids[i] for i in bad))
    # RANSAC fallback if L1 didn't hit exact sparse support
    for a in range(F):
        for b in range(a + 1, F):
            A = np.column_stack([np.ones(M), X, X[:, a] * X[:, b]])
            for _ in range(2000):
                idxs = rng.sample(range(M), n_p)
                subA = A[idxs]
                if abs(np.linalg.det(subA)) < 0.5: continue
                wf = np.linalg.solve(subA, y[idxs])
                w = np.round(wf).astype(int)
                if np.max(np.abs(wf - w)) > 1e-4 or w[-1] == 0 or np.any(np.abs(w) > B): continue
                bad = [i for i in range(M) if int(round(A[i] @ w)) != int(y[i])]
                if len(bad) == corrupt:
                    return f"{a},{b}|" + ",".join(map(str, w)) + "|" + ",".join(sorted(ids[i] for i in bad))
    raise RuntimeError("Interaction Ghost failed")

def solve_rational_refraction(rec):
    j = rec['observations'][0]['json']
    P = j['prime']; dn = j['numerator_degree']; dd = j['denominator_degree']
    faults = j['faults']; rows = j['rows']
    nvars = (dn + 1) + dd  # p_0..p_dn, q_0..q_{dd-1}
    # Precompute powers of x for every row
    A_all = []
    b_all = []
    for x, y in rows:
        px = [1]
        for _ in range(max(dn, dd)): px.append((px[-1] * x) % P)
        # sum_{k=0..dn} p_k x^k - y * sum_{k=0..dd-1} q_k x^k = y * x^dd (mod P)
        row_vec = [px[k] for k in range(dn + 1)] + [(-y * px[k]) % P for k in range(dd)]
        rhs = (y * px[dd]) % P
        A_all.append(row_vec)
        b_all.append(rhs)
    M = len(rows)
    rng = random.Random(77)
    for _ in range(100000):
        idxs = rng.sample(range(M), nvars)
        sol = solve_mod([A_all[i] for i in idxs], [b_all[i] for i in idxs], P)
        if sol is None: continue
        num_c = sol[:dn+1]
        den_c = sol[dn+1:] + [1]
        if num_c[dn] == 0: continue
        bad = []
        ok = True
        for i, (x, y) in enumerate(rows):
            qv = eval_poly(den_c, x, P)
            if qv == 0: ok = False; break
            pv = eval_poly(num_c, x, P)
            if (pv - y * qv) % P != 0:
                bad.append(x)
                if len(bad) > faults: break
        if ok and len(bad) == faults:
            return ",".join(map(str, num_c)) + "|" + ",".join(map(str, den_c)) + "|" + ",".join(map(str, sorted(bad)))
    raise RuntimeError("Rational Refraction failed")

def solve_serial_operators(rec):
    j = rec['observations'][0]['json']
    P = j['p']; probes = j['probes']; prog = j['program']; val = j['terminal']; tsha = j['answer_sha256']
    by_op = defaultdict(list)
    for op, x, y in probes: by_op[op].append((x, y))
    ops = {}
    for op, pts in by_op.items():
        votes = Counter()
        for i in range(len(pts)):
            x1, y1 = pts[i]
            for jj in range(i + 1, len(pts)):
                x2, y2 = pts[jj]
                dx = (x1 - x2) % P
                if dx == 0: continue
                a = ((y1 - y2) * pow(dx, -1, P)) % P
                b = (y1 - a * x1) % P
                votes[(a, b)] += 1
        ops[op] = votes.most_common(1)[0][0]
    for op in reversed(prog):
        a, b = ops[op]
        val = ((val - b) * pow(a, -1, P)) % P
    ans = str(val)
    assert hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha
    return ans

def solve_damaged_tesserae(rec):
    obs = obs_by_name(rec)
    card = obs['mural-card.json']['json']
    S = card['size']; anchor_id = card['anchor']; thresh = card['threshold']

    def parse_ppm(b64):
        raw = base64.b64decode(b64)
        i = 0; toks = []
        while len(toks) < 4:
            while raw[i:i+1] in b' \t\r\n': i += 1
            j = i
            while raw[j:j+1] not in b' \t\r\n': j += 1
            toks.append(raw[i:j].decode('ascii')); i = j
        i += 1
        W, H = int(toks[1]), int(toks[2])
        return np.frombuffer(raw[i:], dtype=np.uint8).reshape(H, W, 3).astype(np.int32)

    # Extract 4 clockwise non-corner edges for each tile: [T, R, B, L]
    # Note: rotating tile clockwise by k turns shifts edges:
    # new Top = old Left (if k=1), so edge_new[d] = edge_old[(d - k) % 4]
    tids = []
    edges = []  # edges[ti][d] = shape (N-2, 3)
    dark = []   # dark[ti][d] = bool
    for o in rec['observations']:
        if not o['name'].startswith('tiles/'): continue
        tid = o['name'].split('/')[-1].split('.')[0]
        img = parse_ppm(o['base64'])
        H, W, _ = img.shape
        eT = img[0, 1:W-1]
        eR = img[1:H-1, W-1]
        eB = img[H-1, W-2:0:-1]
        eL = img[H-2:0:-1, 0]
        es = [eT, eR, eB, eL]
        tids.append(tid)
        edges.append(es)
        dark.append([bool(np.all(e <= 6)) for e in es])

    N = len(tids)
    # Build oriented states (ti, k) -> edges after k clockwise turns: d -> (d - k) % 4
    # Precompute pair compatibility between all (ti1, d1) and (ti2, d2) where neither is dark
    # Wait: edges are directed clockwise, so when tile1's edge e1 adjoins tile2's edge e2,
    # distance = sum |e1 - e2[::-1]| <= thresh!
    # Build flat array of all 4*N non-dark edges for vectorized distance computation!
    all_e = np.array([edges[ti][d] for ti in range(N) for d in range(4)])  # (4N, 22, 3)
    all_rev = all_e[:, ::-1, :]
    all_dark = np.array([dark[ti][d] for ti in range(N) for d in range(4)])
    # Pairwise L1 distance matrix (4N x 4N)
    # Compute in chunks to keep memory tiny
    M = 4 * N
    compat = np.zeros((M, M), dtype=bool)
    for i in range(M):
        if all_dark[i]: continue
        dists = np.sum(np.abs(all_e[i][None, :, :] - all_rev), axis=(1, 2))
        compat[i] = (dists <= thresh) & (~all_dark)
    # Prevent self-tile match
    for ti in range(N):
        compat[4*ti:4*ti+4, 4*ti:4*ti+4] = False

    # State s = 4*ti + k represents tile ti rotated clockwise by k (0..3).
    # In state s:
    #   Top edge index    = 4*ti + (0 - k) % 4
    #   Right edge index  = 4*ti + (1 - k) % 4
    #   Bottom edge index = 4*ti + (2 - k) % 4
    #   Left edge index   = 4*ti + (3 - k) % 4
    def state_edge(s, d):
        ti, k = s >> 2, s & 3
        return 4*ti + ((d - k) & 3)

    # Filter valid states per cell type (need_T, need_R, need_B, need_L dark booleans)
    cell_cands = [[[] for _ in range(S)] for _ in range(S)]
    anchor_ti = tids.index(anchor_id)
    for r in range(S):
        for c in range(S):
            req = (r == 0, c == S - 1, r == S - 1, c == 0)
            for ti in range(N):
                if r == 0 and c == 0 and ti != anchor_ti: continue
                if (r != 0 or c != 0) and ti == anchor_ti: continue
                for k in range(4):
                    s = 4*ti + k
                    if all(all_dark[state_edge(s, d)] == req[d] for d in range(4)):
                        cell_cands[r][c].append(s)

    # Precompute right_ok[s1] = set of s2 compatible to right of s1 (s1.R matches s2.L)
    # and down_ok[s1] = set of s2 compatible below s1 (s1.B matches s2.T)
    right_ok = [set() for _ in range(M)]
    down_ok = [set() for _ in range(M)]
    for s1 in range(M):
        eR1 = state_edge(s1, 1)
        eB1 = state_edge(s1, 2)
        for s2 in range(M):
            if (s1 >> 2) == (s2 >> 2): continue
            if compat[eR1, state_edge(s2, 3)]: right_ok[s1].add(s2)
            if compat[eB1, state_edge(s2, 0)]: down_ok[s1].add(s2)

    # Precompute for each cell (r, c) set of allowed states
    cell_sets = [[set(cell_cands[r][c]) for c in range(S)] for r in range(S)]
    # Backtrack in row-major order!
    grid = [[-1]*S for _ in range(S)]
    used = [False] * N

    def bt(pos):
        if pos == S * S:
            return True
        r, c = divmod(pos, S)
        opts = cell_sets[r][c]
        if c > 0: opts = opts & right_ok[grid[r][c-1]]
        if r > 0: opts = opts & down_ok[grid[r-1][c]]
        for s in opts:
            ti = s >> 2
            if used[ti]: continue
            used[ti] = True
            grid[r][c] = s
            if bt(pos + 1): return True
            used[ti] = False
        return False

    assert bt(0), "Damaged Tesserae failed"
    return ",".join(f"{tids[grid[r][c]>>2]}:{grid[r][c]&3}" for r in range(S) for c in range(S))

def solve_cipher_cages(rec):
    j = rec['observations'][0]['json']
    N = j['size']; cages = j['cages']; givens = j['givens']
    # Binary variables x[cell * N + (d - 1)] for cell in 0..N*N-1, d in 1..N
    nv = N * N * N
    rows_A = []
    rhs = []
    # Each cell has exactly 1 digit
    for c in range(N * N):
        v = np.zeros(nv); v[c*N:(c+1)*N] = 1
        rows_A.append(v); rhs.append(1)
    # Each row has each digit once
    for r in range(N):
        for d in range(N):
            v = np.zeros(nv)
            for col in range(N): v[(r*N + col)*N + d] = 1
            rows_A.append(v); rhs.append(1)
    # Each col has each digit once
    for col in range(N):
        for d in range(N):
            v = np.zeros(nv)
            for r in range(N): v[(r*N + col)*N + d] = 1
            rows_A.append(v); rhs.append(1)
    # Cage sums
    for cg in cages:
        v = np.zeros(nv)
        for c in cg['cells']:
            for d in range(N): v[c*N + d] = d + 1
        rows_A.append(v); rhs.append(cg['sum'])
    # Givens
    for c, val in givens:
        v = np.zeros(nv); v[c*N + (val - 1)] = 1
        rows_A.append(v); rhs.append(1)
    A = np.array(rows_A); b = np.array(rhs, dtype=float)
    res = milp(c=np.zeros(nv), integrality=np.ones(nv), bounds=Bounds(0, 1),
               constraints=LinearConstraint(A, b, b))
    assert res.success, res.message
    sol = np.round(res.x).astype(int).reshape(N * N, N)
    return ''.join(str(int(np.argmax(sol[c])) + 1) for c in range(N * N))

def solve_field_of_mirrors(rec):
    obs = obs_by_name(rec)
    bench = obs['bench.json']['json']; mirrors = obs['mirrors.json']['json']
    rtests = bench['register_tests']; rfaults = bench['register_faults']
    lo_p, hi_p = bench['prime_interval']
    def is_prime(n):
        if n < 2: return False
        if n % 2 == 0: return n == 2
        d = 3
        while d * d <= n:
            if n % d == 0: return False
            d += 2
        return True
    P = None
    for cand in range(lo_p, hi_p + 1):
        if not is_prime(cand): continue
        bad = sum(1 for a, b, c, r in rtests if (a * b + c) % cand != r)
        if bad == rfaults:
            P = cand; break
    assert P is not None
    # Tag calibration: tag = (gain * x + bias) % P
    tc = bench['tag_calibration']; tf = bench['tag_faults']
    votes = Counter()
    for i in range(len(tc)):
        x1, t1 = tc[i]
        for jj in range(i + 1, len(tc)):
            x2, t2 = tc[jj]
            dx = (x1 - x2) % P
            if dx == 0: continue
            g = ((t1 - t2) * pow(dx, -1, P)) % P
            b = (t1 - g * x1) % P
            votes[(g, b)] += 1
    gain, bias = votes.most_common(1)[0][0]
    assert sum(1 for x, t in tc if (gain * x + bias) % P != t) == tf
    inv_g = pow(gain, -1, P)

    deg = mirrors['degree']; K = deg + 1; bad_n = mirrors['corrupted_pairs']
    surv = [(((r['tag'] - bias) * inv_g) % P, r['pair'][0], r['pair'][1]) for r in mirrors['rows']]
    sum_pts = [(x, (y1 + y2) % P) for x, y1, y2 in surv]
    rng = random.Random(17); S_poly = None
    for _ in range(100000):
        samp = rng.sample(sum_pts, K)
        c = lagrange_coeffs([p[0] for p in samp], [p[1] for p in samp], P)
        bad = [i for i, (x, s) in enumerate(sum_pts) if eval_poly(c, x, P) != s]
        if len(bad) == bad_n: S_poly = c; bad_idx = set(bad); break
    assert S_poly is not None
    good = [surv[i] for i in range(len(surv)) if i not in bad_idx]
    bads = [surv[i] for i in range(len(surv)) if i in bad_idx]
    ppts = [(x, (y1 * y2) % P) for x, y1, y2 in good]
    M_poly = lagrange_coeffs([p[0] for p in ppts[:2*deg+1]], [p[1] for p in ppts[:2*deg+1]], P)
    S2 = poly_mul(S_poly, S_poly, P)
    H = [(S2[i] - 4 * M_poly[i]) % P for i in range(2*deg + 1)]
    D = [0] * K; D[deg] = tonelli_shanks(H[2*deg], P); inv2d = pow((2*D[deg]) % P, -1, P)
    for k in range(1, K):
        s = sum(D[deg-jj]*D[deg-k+jj] for jj in range(1, k)) % P
        D[deg-k] = ((H[2*deg-k] - s) * inv2d) % P
    inv2 = pow(2, -1, P)
    Pp = [((S_poly[i] + D[i]) * inv2) % P for i in range(K)]
    Qp = [((S_poly[i] - D[i]) * inv2) % P for i in range(K)]
    vs, vl = sorted([Pp, Qp])
    return f"{P},{gain},{bias}|" + ",".join(map(str, vs)) + "|" + ",".join(map(str, vl)) + "|" + ",".join(map(str, sorted(x for x, _, _ in bads)))

def solve_coupled_placement(rec):
    j = rec['observations'][0]['json']
    dist = j['distance']; place = j['placement']; inter = j['interaction']
    N = len(place)
    # Order instruments by fewest allowed sites, then highest total interaction
    allowed = [[s for s in range(N) if place[i][s] is not None] for i in range(N)]
    inter_deg = [sum(inter[i]) for i in range(N)]
    order = sorted(range(N), key=lambda i: (len(allowed[i]), -inter_deg[i]))

    # Reindex into `order` for fast tight loops
    P = [[place[order[i]][s] if place[order[i]][s] is not None else -1 for s in range(N)] for i in range(N)]
    W = [[inter[order[i]][order[k]] for k in range(N)] for i in range(N)]
    A = [[s for s in range(N) if P[i][s] >= 0] for i in range(N)]

    # Precompute for each pair (i < k) where W[i][k] > 0, and each site s, minimum possible
    # future interaction cost contributed by (i, k) when i is at s, or even simpler:
    # For each unplaced instrument i and free site s, precompute static lower bound:
    # static_lb[i][s] = P[i][s] + 0.5 * sum_{k != i, k > i?} ...
    # Actually: split each pair (i, k) with i < k wholly onto the LATER-placed instrument k? No, for bound we want earlier!
    # Even tighter: for any unplaced pair (i < k), min possible dist between ANY two distinct allowed sites:
    # Better yet: at depth d, every remaining instrument i >= d must choose some free site s in A[i]
    # and pay P[i][s] + sum_{p < d} W[i][p] * dist[s][assign[p]] + future_lb[d][i][s]!
    # Where future_lb[d][i][s] = 0.5 * sum_{k >= d, k != i} W[i][k] * min_{t in A[k], t != s} dist[s][t] (integer floor!).
    # Wait: since dist[s][t] for k in remaining can be sorted, even tighter: for each i >= d and s in A[i],
    # sum_{k >= d, k != i} W[i][k] * dist[s][t_k] >= dot(sorted desc W[i][k], sorted asc dist[s][t])!
    # Precompute future_pair_lb[d][i][s]: lower bound on 0.5 * sum_{k >= d, k != i} W[i][k] * dist[s][t_k]!
    future_lb = [[[0]*N for _ in range(N)] for _ in range(N + 1)]
    for d in range(N):
        rem = list(range(d, N))
        for i in rem:
            ws = sorted([W[i][k] for k in rem if k != i], reverse=True)
            for s in A[i]:
                ds = sorted([dist[s][t] for t in range(N) if t != s])[:len(ws)]
                future_lb[d][i][s] = sum(w * dd for w, dd in zip(ws, ds))

    # Warm-start upper bound via random greedy + 2-opt!
    rng = random.Random(42)
    best_cost = 10**18
    best_assign = None
    def eval_full(asgn):
        c = sum(P[i][asgn[i]] for i in range(N))
        for i in range(N):
            si = asgn[i]; Wi = W[i]; di = dist[si]
            for k in range(i + 1, N):
                c += Wi[k] * di[asgn[k]]
        return c

    # Find initial feasible assignments quickly via randomized greedy
    for _ in range(200):
        asgn = [-1] * N; used = set(); ok = True
        for i in range(N):
            opts = [s for s in A[i] if s not in used]
            if not opts: ok = False; break
            # greedy with slight noise
            s = min(opts, key=lambda s: P[i][s] + sum(W[i][p]*dist[s][asgn[p]] for p in range(i)) + rng.randint(0, 200))
            asgn[i] = s; used.add(s)
        if not ok: continue
        # 2-opt local search
        improved = True
        while improved:
            improved = False
            cur = eval_full(asgn)
            for i in range(N):
                for k in range(i + 1, N):
                    si, sk = asgn[i], asgn[k]
                    if P[i][sk] >= 0 and P[k][si] >= 0:
                        asgn[i], asgn[k] = sk, si
                        nc = eval_full(asgn)
                        if nc < cur:
                            cur = nc; improved = True
                        else:
                            asgn[i], asgn[k] = si, sk
        c = eval_full(asgn)
        if c < best_cost:
            best_cost = c; best_assign = list(asgn)

    # Exact branch-and-bound with incremental cost matrix inc[i][s] = P[i][s] + sum_{p < d} W[i][p]*dist[s][asgn[p]]
    # Lower bound at depth d: cur_cost + sum_{i >= d} min_{s free in A[i]} (inc[i][s] + future_lb[d][i][s] // 2)
    # Wait: to be 100% rigorous with integer division, sum of (2*inc[i][s] + future_lb[d][i][s]) // 2!
    asgn = [-1] * N
    inc = [[P[i][s] for s in range(N)] for i in range(N)]
    used = [False] * N

    def bnb(d, cur_cost):
        nonlocal best_cost, best_assign
        if d == N:
            if cur_cost < best_cost:
                best_cost = cur_cost
                best_assign = list(asgn)
            return
        # Compute lower bound for remaining instruments d..N-1
        lb2 = 0
        flb_d = future_lb[d]
        for i in range(d, N):
            inci = inc[i]; flbi = flb_d[i]
            m = 10**18
            for s in A[i]:
                if not used[s]:
                    v = 2 * inci[s] + flbi[s]
                    if v < m: m = v
            if m == 10**18: return
            lb2 += m
        if cur_cost + (lb2 // 2) >= best_cost:
            return
        # Order candidate sites for instrument d by immediate + future estimate
        incd = inc[d]; flbd = flb_d[d]
        cands = [(2 * incd[s] + flbd[s], s) for s in A[d] if not used[s]]
        cands.sort()
        for _, s in cands:
            nc = cur_cost + incd[s]
            if nc >= best_cost: continue
            used[s] = True
            asgn[d] = s
            ds = dist[s]
            # Update inc for i > d
            for i in range(d + 1, N):
                w = W[i][d]
                if w:
                    inci = inc[i]
                    for t in A[i]:
                        inci[t] += w * ds[t]
            bnb(d + 1, nc)
            for i in range(d + 1, N):
                w = W[i][d]
                if w:
                    inci = inc[i]
                    for t in A[i]:
                        inci[t] -= w * ds[t]
            used[s] = False

    bnb(0, 0)
    assert best_assign is not None
    # Map back to original instrument order
    orig_assign = [0] * N
    for idx, orig_i in enumerate(order):
        orig_assign[orig_i] = best_assign[idx]
    # Double check exact cost
    chk = sum(place[i][orig_assign[i]] for i in range(N)) + sum(inter[i][k] * dist[orig_assign[i]][orig_assign[k]] for i in range(N) for k in range(i + 1, N))
    assert chk == best_cost
    return ",".join(map(str, orig_assign)) + f"|{best_cost}"

def solve_state_echo(rec):
    obs = obs_by_name(rec)
    ct = obs['compound-traces.json']['json']; rj = obs['recording.json']['json']
    states = sorted(ct['states']); syms = ct['input_symbols']; traces = ct['traces']
    # Step 1: First emissions are 100% trusted -> get exact output(s, a) for all (s, a)
    out_tbl = {}
    for tr in traces:
        s, a, y0 = tr['start'], tr['inputs'][0], tr['outputs'][0]
        if (s, a) in out_tbl: assert out_tbl[(s, a)] == y0
        out_tbl[(s, a)] = y0
    assert len(out_tbl) == len(states) * len(syms)
    # Build signature map: state -> tuple(out_tbl[(s, a)] for a in syms)
    sig_to_state = {tuple(out_tbl[(s, a)] for a in syms): s for s in states}
    assert len(sig_to_state) == len(states)
    # Step 2: For each (s, a), infer next_state(s, a) via majority vote on second emission y1 for each second input b
    # (and check agreement with state's output signature!)
    nxt_tbl = {}
    by_sa = defaultdict(list)
    for tr in traces:
        by_sa[(tr['start'], tr['inputs'][0])].append(tr)
    for (s, a), trs in by_sa.items():
        # Score each candidate next state s1 by number of traces where out_tbl[(s1, tr.inputs[1])] == tr.outputs[1]
        best_s1 = max(states, key=lambda s1: sum(1 for tr in trs if out_tbl[(s1, tr['inputs'][1])] == tr['outputs'][1]))
        nxt_tbl[(s, a)] = best_s1
    # Verify ALL traces' end states and third emissions match nxt_tbl!
    for tr in traces:
        s = tr['start']
        for step, (ch, y) in enumerate(zip(tr['inputs'], tr['outputs'])):
            if step != 1:
                assert out_tbl[(s, ch)] == y
            s = nxt_tbl[(s, ch)]
        assert s == tr['end']
    # Decode recording
    rev_out = {(s, out_tbl[(s, a)]): a for s in states for a in syms}
    cur = rj['initial']; decoded = []
    for y in rj['encoded']:
        a = rev_out[(cur, y)]
        decoded.append(a)
        cur = nxt_tbl[(cur, a)]
    assert cur == rj['terminal']
    inp_str = ''.join(decoded)
    assert (zlib.crc32(inp_str.encode('ascii')) & 0xffffffff) == rj['crc32']
    lines = [f"{s},{a},{out_tbl[(s, a)]},{nxt_tbl[(s, a)]}" for s in states for a in syms]
    tbl_sha = hashlib.sha256("\n".join(lines).encode('ascii')).hexdigest()
    return f"{inp_str}|{tbl_sha}"

def solve_exponent_ledger(rec):
    j = rec['observations'][0]['json']
    P = j['p']; cal = j['calibration']; target = j['target']; tsha = j['answer_sha256']
    phi = P - 1
    # Discrete log table for each base in cal
    exps = []
    dlog_cache = {}
    for g, val in cal:
        if g not in dlog_cache:
            tbl = {}
            cur = 1
            for e in range(phi):
                tbl[cur] = e
                cur = (cur * g) % P
            dlog_cache[g] = tbl
        exps.append(dlog_cache[g][val])
    invs = [pow(e, -1, phi) for e in exps]
    C = len(exps)
    ms = [pow(y, invs[i % C], P) for i, y in enumerate(target)]
    ans = bytes(ms).decode('ascii')
    assert hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha
    return ans

def solve_interference_spectrum(rec):
    j = rec['observations'][0]['json']
    edges = j['edges']; costs = j['costs']
    N = len(costs); K = len(costs[0])
    # Stage 1: MILP to get exact minimum cost
    nv = N * K
    c_obj = np.array([costs[v][c] for v in range(N) for c in range(K)], dtype=float)
    A_eq = []; b_eq = []
    for v in range(N):
        row = np.zeros(nv); row[v*K:(v+1)*K] = 1
        A_eq.append(row); b_eq.append(1)
    A_ub = []; b_ub = []
    for u, v in edges:
        for c in range(K):
            row = np.zeros(nv); row[u*K + c] = 1; row[v*K + c] = 1
            A_ub.append(row); b_ub.append(1)
    cons = [LinearConstraint(np.array(A_eq), b_eq, b_eq)]
    if A_ub:
        cons.append(LinearConstraint(np.array(A_ub), -np.inf, b_ub))
    res = milp(c=c_obj, integrality=np.ones(nv), bounds=Bounds(0, 1), constraints=cons)
    assert res.success
    opt_cost = int(round(res.fun))
    # Stage 2: Exact branch-and-bound in vertex order 0..N-1 with cost <= opt_cost to get lexicographically smallest!
    # Wait: even simpler, fix vertices v=0..N-1 trying c=0..K-1 using MILP? Only 21 vertices, or fast B&B!
    # B&B in vertex order 0..N-1 trying c=0..K-1 FIRST stops at the VERY FIRST valid solution of cost == opt_cost!!
    adj_prev = [[] for _ in range(N)]
    adj_all = [[] for _ in range(N)]
    for u, v in edges:
        adj_all[u].append(v); adj_all[v].append(u)
        if u < v: adj_prev[v].append(u)
        else: adj_prev[u].append(v)
    # Suffix minimum cost lower bound
    min_c = [min(costs[v]) for v in range(N)]
    suf_lb = [0] * (N + 1)
    for v in range(N - 1, -1, -1): suf_lb[v] = suf_lb[v + 1] + min_c[v]
    assign = [-1] * N
    # Better lower bound: track forbidden channel count per vertex!
    forb = [[0]*K for _ in range(N)]
    found = None

    def dfs(v, cur):
        nonlocal found
        if found is not None: return
        if v == N:
            if cur == opt_cost:
                found = list(assign)
            return
        # Tight lower bound over remaining vertices
        lb = cur
        for u in range(v, N):
            fu = forb[u]; cu = costs[u]
            m = 10**18
            for c in range(K):
                if fu[c] == 0 and cu[c] < m: m = cu[c]
            if m == 10**18: return
            lb += m
            if lb > opt_cost: return
        fv = forb[v]; cv = costs[v]
        for c in range(K):
            if fv[c] == 0 and cur + cv[c] + suf_lb[v + 1] <= opt_cost:
                assign[v] = c
                for nb in adj_all[v]:
                    if nb > v: forb[nb][c] += 1
                dfs(v + 1, cur + cv[c])
                for nb in adj_all[v]:
                    if nb > v: forb[nb][c] -= 1
                if found is not None: return

    dfs(0, 0)
    assert found is not None
    return f"{opt_cost}|" + "".join(map(str, found))

def solve_matching_vault(rec):
    obs = obs_by_name(rec)
    left_recs = obs['left-register.json']['json']['records']
    rr = obs['right-register.json']['json']
    right_recs = rr['records']; cal = rr['calibration']; rfaults = rr['record_faults_per_signature']
    D = len(left_recs[0]['signature'])
    xform = []
    for j in range(D):
        best = None
        for i in range(D):
            for sgn in (1, -1):
                off, votes = Counter(rv[j] - sgn * lv[i] for lv, rv in cal).most_common(1)[0]
                if best is None or votes > best[0]:
                    best = (votes, i, sgn, off)
        xform.append(best[1:])  # (i, sgn, off)
    assert len({t[0] for t in xform}) == D
    matches = []
    for lr in left_recs:
        lv = lr['signature']
        exp_r = [sgn * lv[i] + off for i, sgn, off in xform]
        cands = [rr_it['id'] for rr_it in right_recs if sum(a != b for a, b in zip(exp_r, rr_it['signature'])) <= rfaults]
        assert len(cands) == 1
        matches.append((lr['id'], cands[0]))
    matches.sort()
    return ",".join(f"{l}:{r}" for l, r in matches)

def solve_ivory_mosaic(rec):
    j = rec['observations'][0]['json']
    N = j['size']
    row_clues = j['rows']; col_clues = j['columns']
    quads = j['quadrants']  # TL, TR, BL, BR
    diags = j['diagonals']  # main, anti

    def expand_clue(cl):
        runs = cl['runs']; tot = cl['total']
        nulls = [i for i, r in enumerate(runs) if r is None]
        known_sum = sum(r for r in runs if r is not None)
        rem = tot - known_sum
        if len(nulls) == 0:
            return [tuple(runs)]
        elif len(nulls) == 1:
            t = list(runs); t[nulls[0]] = rem
            return [tuple(t)] if rem >= 1 else []
        elif len(nulls) == 2:
            out = []
            for a in range(1, rem):
                b = rem - a
                t = list(runs); t[nulls[0]] = a; t[nulls[1]] = b
                out.append(tuple(t))
            return out
        else:
            # general compositions of rem into len(nulls) positive parts
            def comps(k, s):
                if k == 1:
                    if s >= 1: yield (s,)
                    return
                for a in range(1, s - k + 2):
                    for rest in comps(k - 1, s - a):
                        yield (a,) + rest
            out = []
            for c in comps(len(nulls), rem):
                t = list(runs)
                for idx, v in zip(nulls, c): t[idx] = v
                out.append(tuple(t))
            return out

    row_tuples = [expand_clue(c) for c in row_clues]
    col_tuples = [expand_clue(c) for c in col_clues]

    # Given concrete runs tuple and line constraints (must0, must1 bitmasks of length N),
    # compute (feasible, can0_mask, can1_mask) via O(K * N) forward/backward DP!
    ALL = (1 << N) - 1
    def line_dp_tuple(runs, m0, m1):
        R = len(runs)
        if R == 0:
            return (m1 == 0), ALL, 0
        # Precompute prefix sums of m0 and m1 for O(1) range checks
        # Actually with bitmasks of length 24, (m0 & seg_mask) == 0 is O(1)!!
        # fwd[k][p]: can runs 0..k-1 fit in [0..p-1], with cell p-1 being 0 if k>0 and p<N (actually gap included after run)
        # Let's index pos in 0..N+1 where position p means next run can start at >= p.
        # Run k placed at [s .. s+L-1] consumes [s .. s+L] (with s+L forced to 0 if s+L < N, or s+L == N).
        # Gap [prev_end .. s-1] must have no m1 bits!
        fwd = [[False] * (N + 2) for _ in range(R + 1)]
        fwd[0][0] = True
        for p in range(N):
            if fwd[0][p] and not ((m1 >> p) & 1):
                fwd[0][p + 1] = True
        for k in range(R):
            L = runs[k]
            seg_base = (1 << L) - 1
            fk = fwd[k]; fk1 = fwd[k + 1]
            # Place run k at s -> ends at s+L, next available pos is min(N+1, s+L+1)
            for s in range(N - L + 1):
                if not fk[s]: continue
                if m0 & (seg_base << s): continue
                end = s + L
                if end < N:
                    if (m1 >> end) & 1: continue
                    fk1[end + 1] = True
                else:
                    fk1[N + 1] = True
            # Propagate trailing zeros after run k
            if k < R - 1:
                for p in range(1, N):
                    if fk1[p] and not ((m1 >> p) & 1):
                        fk1[p + 1] = True
            else:
                for p in range(1, N + 1):
                    if fk1[p]:
                        if p < N and not ((m1 >> p) & 1):
                            fk1[p + 1] = True
                        elif p == N:
                            fk1[N + 1] = True
        if not fwd[R][N + 1]:
            return False, 0, 0
        # Backward DP: bwd[k][p] = can runs k..R-1 fit in [p..N-1] (starting at >= p)
        bwd = [[False] * (N + 2) for _ in range(R + 1)]
        bwd[R][N + 1] = True
        bwd[R][N] = True
        for p in range(N - 1, -1, -1):
            if bwd[R][p + 1] and not ((m1 >> p) & 1):
                bwd[R][p] = True
        for k in range(R - 1, -1, -1):
            L = runs[k]
            seg_base = (1 << L) - 1
            bk = bwd[k]; bk1 = bwd[k + 1]
            for s in range(N - L, -1, -1):
                if m0 & (seg_base << s): continue
                end = s + L
                if end < N:
                    if (m1 >> end) & 1: continue
                    if bk1[end + 1]: bk[s] = True
                else:
                    if bk1[N + 1]: bk[s] = True
            # Propagate leading zeros before run k
            for p in range(N - 1, -1, -1):
                if bk[p + 1] and not ((m1 >> p) & 1):
                    bk[p] = True
        # Now compute can1 and can0!
        can1 = 0
        can0 = 0
        # 1-bits come from any valid placement of any run k at s
        for k in range(R):
            L = runs[k]; seg_base = (1 << L) - 1
            fk = fwd[k]; bk1 = bwd[k + 1]
            for s in range(N - L + 1):
                if not fk[s]: continue
                if m0 & (seg_base << s): continue
                end = s + L
                if end < N:
                    if not ((m1 >> end) & 1) and bk1[end + 1]:
                        can1 |= (seg_base << s)
                        can0 |= (1 << end)
                else:
                    if bk1[N + 1]:
                        can1 |= (seg_base << s)
        # 0-bits can also occur at position p whenever fwd[k][p] and bwd[k][p+1] (if not m1[p])!
        for k in range(R + 1):
            fk = fwd[k]; bk = bwd[k]
            for p in range(N):
                if not ((m1 >> p) & 1) and fk[p] and bk[p + 1]:
                    can0 |= (1 << p)
        return True, can0, can1

    def line_propagate(tuples_list, m0, m1):
        tot_c0 = 0; tot_c1 = 0; any_ok = False
        valid_t = []
        for tup in tuples_list:
            ok, c0, c1 = line_dp_tuple(tup, m0, m1)
            if ok:
                any_ok = True
                tot_c0 |= c0; tot_c1 |= c1
                valid_t.append(tup)
        if not any_ok:
            return False, 0, 0, []
        # New forced 1s: cells that cannot be 0 (ALL ^ tot_c0)
        # New forced 0s: cells that cannot be 1 (ALL ^ tot_c1)
        new_m1 = m1 | (ALL ^ tot_c0)
        new_m0 = m0 | (ALL ^ tot_c1)
        if new_m0 & new_m1:
            return False, 0, 0, []
        return True, new_m0, new_m1, valid_t

    # Region constraints: 4 quadrants + 2 diagonals
    H = N // 2
    regions = [
        ([(r, c) for r in range(H) for c in range(H)], quads[0]),
        ([(r, c) for r in range(H) for c in range(H, N)], quads[1]),
        ([(r, c) for r in range(H, N) for c in range(H)], quads[2]),
        ([(r, c) for r in range(H, N) for c in range(H, N)], quads[3]),
        ([(i, i) for i in range(N)], diags[0]),
        ([(i, N - 1 - i) for i in range(N)], diags[1]),
    ]

    def solve_state(r0, r1, c0, c1, rtups, ctups):
        # Propagate rows, cols, regions to fixpoint
        r_dirty = set(range(N)); c_dirty = set(range(N))
        while True:
            changed = False
            while r_dirty:
                r = r_dirty.pop()
                ok, nm0, nm1, vt = line_propagate(rtups[r], r0[r], r1[r])
                if not ok: return None
                rtups[r] = vt
                d0 = nm0 ^ r0[r]; d1 = nm1 ^ r1[r]
                if d0 or d1:
                    r0[r] = nm0; r1[r] = nm1; changed = True
                    diff = d0 | d1
                    while diff:
                        lsb = diff & -diff
                        c = lsb.bit_length() - 1
                        diff ^= lsb
                        if (d0 >> c) & 1: c0[c] |= (1 << r)
                        if (d1 >> c) & 1: c1[c] |= (1 << r)
                        if c0[c] & c1[c]: return None
                        c_dirty.add(c)
            while c_dirty:
                c = c_dirty.pop()
                ok, nm0, nm1, vt = line_propagate(ctups[c], c0[c], c1[c])
                if not ok: return None
                ctups[c] = vt
                d0 = nm0 ^ c0[c]; d1 = nm1 ^ c1[c]
                if d0 or d1:
                    c0[c] = nm0; c1[c] = nm1; changed = True
                    diff = d0 | d1
                    while diff:
                        lsb = diff & -diff
                        r = lsb.bit_length() - 1
                        diff ^= lsb
                        if (d0 >> r) & 1: r0[r] |= (1 << c)
                        if (d1 >> r) & 1: r1[r] |= (1 << c)
                        if r0[r] & r1[r]: return None
                        r_dirty.add(r)
            # Check regions
            for cells, target in regions:
                ones = 0; unks = []
                for r, c in cells:
                    if (r1[r] >> c) & 1: ones += 1
                    elif not ((r0[r] >> c) & 1): unks.append((r, c))
                if ones > target or ones + len(unks) < target:
                    return None
                if unks and (ones == target or ones + len(unks) == target):
                    fill1 = (ones + len(unks) == target)
                    for r, c in unks:
                        if fill1: r1[r] |= (1 << c); c1[c] |= (1 << r)
                        else: r0[r] |= (1 << c); c0[c] |= (1 << r)
                        r_dirty.add(r); c_dirty.add(c)
                    changed = True
            if not changed:
                break
        # Check if solved
        unk_cells = []
        for r in range(N):
            u = ALL ^ (r0[r] | r1[r])
            if u:
                rc = bin(u).count('1')
                while u:
                    lsb = u & -u
                    c = lsb.bit_length() - 1
                    u ^= lsb
                    cc = bin(ALL ^ (c0[c] | c1[c])).count('1')
                    unk_cells.append((min(rc, cc), rc + cc, r, c))
        if not unk_cells:
            return r1
        unk_cells.sort()
        _, _, br, bc = unk_cells[0]
        for val in (1, 0):
            nr0, nr1, nc0, nc1 = list(r0), list(r1), list(c0), list(c1)
            nrt, nct = list(rtups), list(ctups)
            if val: nr1[br] |= (1 << bc); nc1[bc] |= (1 << br)
            else: nr0[br] |= (1 << bc); nc0[bc] |= (1 << br)
            res = solve_state(nr0, nr1, nc0, nc1, nrt, nct)
            if res is not None:
                return res
        return None

    sol = solve_state([0]*N, [0]*N, [0]*N, [0]*N, list(row_tuples), list(col_tuples))
    assert sol is not None, "Ivory Mosaic failed"
    return "".join(str((sol[r] >> c) & 1) for r in range(N) for c in range(N))

def solve_mixed_radix(rec):
    j = rec['observations'][0]['json']
    bases = j['bases']; probes = j['probes']; target = j['target']; tsha = j['answer_sha256']
    K = len(bases)
    def to_digits(x):
        ds = []
        for b in bases:
            ds.append(x % b); x //= b
        return ds
    p_digs = [(to_digits(x), vec) for x, vec in probes]
    # exported[e] == orig[perm[e]] for all probes
    perm = []
    for e in range(K):
        cands = [i for i in range(K) if all(vec[e] == ds[i] for ds, vec in p_digs)]
        assert len(cands) == 1
        perm.append(cands[0])
    orig = [0] * K
    for e in range(K): orig[perm[e]] = target[e]
    val = 0; mult = 1
    for d, b in zip(orig, bases):
        val += d * mult; mult *= b
    ans = str(val)
    assert hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha
    return ans

def solve_integer_lifts(rec):
    j = rec['observations'][0]['json']
    ops = j['operations']; cells = [int(v) for v in j['terminal']]; tsha = j['answer_sha256']
    for i, jj, c in reversed(ops):
        cells[i] -= c * cells[jj] * cells[jj]
    ans = ",".join(str(v) for v in cells)
    assert hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha
    return ans

def solve_root_register(rec):
    j = rec['observations'][0]['json']
    P = j['p']; coeffs = list(j['coefficients']); tsha = j['answer_sha256']
    # Polynomial arithmetic mod P (constant-first, trimmed)
    def trim(a):
        a = list(a)
        while len(a) > 1 and a[-1] % P == 0: a.pop()
        return [c % P for c in a]
    def pmod(a, b):
        a = trim(a); b = trim(b)
        inv_lb = pow(b[-1], -1, P); db = len(b) - 1
        while len(a) - 1 >= db and not (len(a) == 1 and a[0] == 0):
            f = (a[-1] * inv_lb) % P
            sh = len(a) - 1 - db
            for i in range(db + 1): a[sh + i] = (a[sh + i] - f * b[i]) % P
            a = trim(a)
        return a
    def pdiv(a, b):
        a = trim(a); b = trim(b)
        inv_lb = pow(b[-1], -1, P); db = len(b) - 1
        q = [0] * max(1, len(a) - db)
        while len(a) - 1 >= db and not (len(a) == 1 and a[0] == 0):
            f = (a[-1] * inv_lb) % P
            sh = len(a) - 1 - db
            q[sh] = f
            for i in range(db + 1): a[sh + i] = (a[sh + i] - f * b[i]) % P
            a = trim(a)
        return trim(q)
    def pmul_mod(a, b, modp):
        r = [0] * (len(a) + len(b) - 1)
        for i, ca in enumerate(a):
            if ca:
                for jj, cb in enumerate(b): r[i + jj] = (r[i + jj] + ca * cb) % P
        return pmod(r, modp)
    def ppow_mod(base, exp, modp):
        res = [1]; b = pmod(base, modp)
        while exp > 0:
            if exp & 1: res = pmul_mod(res, b, modp)
            b = pmul_mod(b, b, modp); exp >>= 1
        return res
    def pgcd(a, b):
        a, b = trim(a), trim(b)
        while not (len(b) == 1 and b[0] == 0):
            a, b = b, pmod(a, b)
        inv = pow(a[-1], -1, P)
        return [(c * inv) % P for c in a]
    def find_roots(poly):
        poly = trim(poly)
        roots = []
        rng = random.Random(19)
        stack = [poly]
        while stack:
            f = stack.pop()
            d = len(f) - 1
            if d == 0: continue
            if d == 1:
                roots.append((-f[0] * pow(f[1], -1, P)) % P)
                continue
            # Check if 0 is a root
            if f[0] == 0:
                roots.append(0)
                stack.append(f[1:])
                continue
            while True:
                a = rng.randrange(P)
                g = ppow_mod([a, 1], (P - 1) // 2, f)
                g[0] = (g[0] - 1) % P
                h = pgcd(f, g)
                if 1 <= len(h) - 1 < d:
                    stack.append(h)
                    stack.append(pdiv(f, h))
                    break
        return sorted(roots)

    # Try both constant-first (if coeffs[-1] == 1) and highest-first (if coeffs[0] == 1)
    cands = []
    if coeffs[-1] == 1: cands.append(coeffs)
    if coeffs[0] == 1: cands.append(coeffs[::-1])
    if not cands: cands = [coeffs + [1], [1] + coeffs]
    for poly in cands:
        rs = find_roots(poly)
        ans = ",".join(map(str, rs))
        if hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha:
            return ans
    raise RuntimeError("Root Register failed")

def solve_masked_parity_volume(rec):
    j = rec['observations'][0]['json']
    probes = j['probes']; target = j['target']; tsha = j['answer_sha256']
    W = len(probes[0][0])  # 7
    lmap = {}
    for c in range(W):
        best = None
        for p in range(W):
            mask, votes = Counter(em[c] ^ orig[p] for orig, em in probes).most_common(1)[0]
            if best is None or votes > best[0]: best = (votes, p, mask)
        lmap[c] = (best[1], best[2])
    out = bytearray()
    for row in target:
        orig = [None] * W
        for c in range(W):
            if row[c] is not None:
                p, m = lmap[c]
                orig[p] = row[c] ^ m
        miss = [i for i in range(W) if orig[i] is None]
        if len(miss) == 1:
            mi = miss[0]
            x = 0
            for i in range(W):
                if i != mi: x ^= orig[i]
            orig[mi] = x
        out.extend(orig[:W - 1])
    mb = bytes(out).rstrip(b'\x00')
    ans = mb.decode('ascii')
    if hashlib.sha256(ans.encode('ascii')).hexdigest() != tsha:
        ans = bytes(out).decode('ascii')
    assert hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha
    return ans

def solve_split_codeword(rec):
    import re
    j = rec['observations'][0]['json']
    P = j['p']; obs = j['observations']; tsha = j['answer_sha256']
    deg = 9
    # Adjust y -> y - x^deg mod P, leaving degree <= deg-1 (9 coefficients)
    adj = [(x, (y - pow(x, deg, P)) % P) for x, y in obs]
    rng = random.Random(31)
    for _ in range(100000):
        samp = rng.sample(adj, deg)
        c = lagrange_coeffs([p[0] for p in samp], [p[1] for p in samp], P)
        full = c + [1]
        bad = sum(1 for x, y in obs if eval_poly(full, x, P) != y)
        if bad <= 6:
            roots = [x for x in range(P) if eval_poly(full, x, P) == 0]
            if len(roots) == deg:
                ans = ",".join(map(str, roots))
                if hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha:
                    return ans
    raise RuntimeError("Split Codeword failed")

def solve_shifted_scanlines(rec):
    j = rec['observations'][0]['json']
    alpha = j['alphabet']; W = j['width']; scans = j['scans']; tsha = j['answer_sha256']
    for direction in (1, -1):
        out = []
        for trip in scans:
            ref = trip[0]
            best = (10**9, None)
            for sc in trip[1:]:
                for idx in range(len(alpha)):
                    sh = (idx + 1) * direction
                    d = sum(1 for i in range(W) if sc[i] != ref[(i + sh) % W])
                    if d < best[0]:
                        best = (d, alpha[idx])
            out.append(best[1])
        ans = "".join(out)
        if hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha:
            return ans
    raise RuntimeError("Shifted Scanlines failed")

def solve_perspective_survey(rec):
    from fractions import Fraction
    j = rec['observations'][0]['json']
    ctrl = [(int(r[0]), int(r[1]), Fraction(r[2]), Fraction(r[3])) for r in j['control']]
    pu, pv = Fraction(j['photograph'][0]), Fraction(j['photograph'][1])
    tsha = j['answer_sha256']
    import re
    mc = re.search(r'constant\s+(\d+)', rec['specification'])
    C0 = Fraction(int(mc.group(1))) if mc else Fraction(101)
    # Build float matrix for ultra-fast RANSAC, then verify with exact Fraction!
    M = len(ctrl)
    eqs_f = []
    for x, y, u, v in ctrl:
        uf, vf = float(u), float(v)
        eqs_f.append(([x, y, 1, 0, 0, 0, -uf*x, -uf*y], float(C0)*uf,
                      [0, 0, 0, x, y, 1, -vf*x, -vf*y], float(C0)*vf))
    rng = random.Random(23)
    def solve_exact_8(idxs):
        # Exact Fraction Gaussian elimination on 8x8
        mat = []
        for idx in idxs:
            x, y, u, v = ctrl[idx]
            mat.append([Fraction(x), Fraction(y), Fraction(1), Fraction(0), Fraction(0), Fraction(0), -u*x, -u*y, C0*u])
            mat.append([Fraction(0), Fraction(0), Fraction(0), Fraction(x), Fraction(y), Fraction(1), -v*x, -v*y, C0*v])
        for col in range(8):
            piv = next((r for r in range(col, 8) if mat[r][col] != 0), None)
            if piv is None: return None
            mat[col], mat[piv] = mat[piv], mat[col]
            pv_v = mat[col][col]
            mat[col] = [val / pv_v for val in mat[col]]
            for r in range(8):
                if r != col and mat[r][col] != 0:
                    f = mat[r][col]
                    mat[r] = [mat[r][c] - f * mat[col][c] for c in range(9)]
        return [mat[r][8] for r in range(8)]

    params = None
    for _ in range(20000):
        idxs = rng.sample(range(M), 4)
        A = []; b = []
        for idx in idxs:
            r1, b1, r2, b2 = eqs_f[idx]
            A.append(r1); b.append(b1); A.append(r2); b.append(b2)
        A = np.array(A, dtype=float); b = np.array(b, dtype=float)
        if abs(np.linalg.det(A)) < 1e-6: continue
        sol = np.linalg.solve(A, b)
        a, bb, c, d, e, f, g, h = sol
        bad = 0
        for x, y, u, v in ctrl:
            den = g*x + h*y + float(C0)
            if abs(den) < 1e-9 or abs((a*x+bb*y+c)/den - float(u)) > 1e-4 or abs((d*x+e*y+f)/den - float(v)) > 1e-4:
                bad += 1
                if bad > 5: break
        if bad <= 5:
            ex = solve_exact_8(idxs)
            if ex is not None:
                ea, eb, ec, ed, ee, ef, eg, eh = ex
                ebad = 0
                for x, y, u, v in ctrl:
                    den = eg*x + eh*y + C0
                    if den == 0 or (ea*x+eb*y+ec)/den != u or (ed*x+ee*y+ef)/den != v:
                        ebad += 1
                if ebad <= 5:
                    params = ex; break
    assert params is not None
    ea, eb, ec, ed, ee, ef, eg, eh = params
    for x in range(1, 25):
        for y in range(1, 25):
            den = eg*x + eh*y + C0
            if den != 0 and (ea*x+eb*y+ec)/den == pu and (ed*x+ee*y+ef)/den == pv:
                ans = f"{x},{y}"
                if hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha:
                    return ans
    raise RuntimeError("Perspective Survey failed")

def solve_weighted_syntax(rec):
    j = rec['observations'][0]['json']
    syms = j['symbols']; terms = j['terminals']; lcosts = j['leaf_costs']; rules = j['rules']; root = j['root']
    N = len(terms)
    # dp[i][j] = dict mapping nonterminal -> (cost, tree_str)
    dp = [[{} for _ in range(N)] for _ in range(N)]
    for i, t in enumerate(terms):
        for A in syms:
            if A in lcosts:
                dp[i][i][A] = (lcosts[A][t], f"{A}({t})")
    # Group rules by (L, R) for faster inner loop
    rules_by_lr = defaultdict(list)
    for P, L, R, cost in rules:
        rules_by_lr[(L, R)].append((P, cost))
    for length in range(2, N + 1):
        for i in range(N - length + 1):
            j_end = i + length - 1
            cell = dp[i][j_end]
            for k in range(i, j_end):
                left_d = dp[i][k]; right_d = dp[k + 1][j_end]
                if not left_d or not right_d: continue
                for L, (cL, sL) in left_d.items():
                    for R, (cR, sR) in right_d.items():
                        rlist = rules_by_lr.get((L, R))
                        if not rlist: continue
                        for P, rc in rlist:
                            nc = cL + cR + rc
                            cur = cell.get(P)
                            if cur is None or nc < cur[0]:
                                cell[P] = (nc, f"{P}({sL},{sR})")
                            elif nc == cur[0]:
                                ns = f"{P}({sL},{sR})"
                                if ns < cur[1]:
                                    cell[P] = (nc, ns)
    opt_c, opt_s = dp[0][N - 1][root]
    return f"{opt_c}|{opt_s}"

def solve_carry_cipher(rec):
    j = rec['observations'][0]['json']
    P = j['p']; probes = j['probes']; target = j['target']; tsha = j['answer_sha256']
    # Find (a, c0 = b + S0) from i=0 across probes
    votes = Counter()
    for i in range(len(probes)):
        x1, y1 = probes[i][0][0], probes[i][1][0]
        for k in range(i + 1, len(probes)):
            x2, y2 = probes[k][0][0], probes[k][1][0]
            dx = (x1 - x2) % P
            if dx == 0: continue
            a = ((y1 - y2) * pow(dx, -1, P)) % P
            c0 = (y1 - a * x1) % P
            votes[(a, c0)] += 1
    a, c0 = votes.most_common(1)[0][0]
    # From i=1: y1 = a*x1 + b + 3*S0 + 5*x0 + y0 => c1 = b + 3*S0 = y1 - a*x1 - 5*x0 - y0
    c1 = Counter((py[1] - a * px[1] - 5 * px[0] - py[0]) % P for px, py in probes).most_common(1)[0][0]
    S0 = ((c1 - c0) * pow(2, -1, P)) % P
    b = (c0 - S0) % P
    # Verify on probes
    inv_a = pow(a, -1, P)
    S = S0; ms = []
    for y in target:
        x = ((y - b - S) * inv_a) % P
        ms.append(x)
        S = (3 * S + 5 * x + y) % P
    ans = bytes(ms).decode('ascii')
    assert hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha
    return ans

def solve_threefold_budget(rec):
    j = rec['observations'][0]['json']
    items = sorted(j['items'], key=lambda it: it['id'])
    budgets = j['budgets']
    N = len(items); D = len(budgets)
    vals = np.array([it['value'] for it in items], dtype=float)
    C = np.array([[it['costs'][d] for it in items] for d in range(D)], dtype=float)
    b = np.array(budgets, dtype=float)
    res = milp(c=-vals, integrality=np.ones(N), bounds=Bounds(0, 1),
               constraints=LinearConstraint(C, -np.inf, b))
    assert res.success
    opt_val = int(round(-res.fun))
    # Exact lexicographic minimization: for i=0..N-1 in ascending ID order, prefer x[i]=1 if feasible at opt_val
    lb = np.zeros(N); ub = np.ones(N)
    cons_opt = [
        LinearConstraint(C, -np.inf, b),
        LinearConstraint(vals.reshape(1, -1), opt_val, opt_val),
    ]
    # First check if current solution already uniquely optimal or test greedily
    cur_x = np.round(res.x).astype(int)
    for i in range(N):
        if cur_x[i] == 1:
            lb[i] = 1.0
        else:
            # Test if x[i] = 1 is feasible given fixed prefix
            tlb = lb.copy(); tlb[i] = 1.0
            r2 = milp(c=np.zeros(N), integrality=np.ones(N), bounds=Bounds(tlb, ub), constraints=cons_opt)
            if r2.success:
                lb[i] = 1.0
                cur_x = np.round(r2.x).astype(int)
            else:
                ub[i] = 0.0
    chosen = [items[i]['id'] for i in range(N) if cur_x[i] == 1]
    assert sum(items[i]['value'] for i in range(N) if cur_x[i] == 1) == opt_val
    return f"{opt_val}|" + ",".join(chosen)

def solve_relative_datum(rec):
    from fractions import Fraction
    obs = obs_by_name(rec)
    rc = obs['relative-control.json']['json']; br = obs['beacon-ranges.json']['json']
    scales = rc['scales']
    ratios = sorted({Fraction(a, b) for a in scales for b in scales})
    perms48 = []
    for p in itertools.permutations(range(3)):
        for sgns in itertools.product((1, -1), repeat=3):
            M = [[0]*3 for _ in range(3)]
            for i in range(3): M[i][p[i]] = sgns[i]
            perms48.append(M)
    def apply_aff(M, ratio, t, v):
        return [ratio * sum(M[i][j] * v[j] for j in range(3)) + t[i] for i in range(3)]
    by_pair = defaultdict(list)
    for tie in rc['ties']: by_pair[(tie['a'], tie['b'])].append(tie)
    adj = defaultdict(list); bad_ties = []
    for (a, b), ties in by_pair.items():
        found = None
        for M in perms48:
            for ratio in ratios:
                ts = Counter(tuple(Fraction(tie['b_local'][i]) - ratio * sum(M[i][j]*tie['a_local'][j] for j in range(3)) for i in range(3)) for tie in ties)
                t_best, cnt = ts.most_common(1)[0]
                if cnt == rc['genuine_per_pair']:
                    found = (M, ratio, t_best); break
            if found: break
        assert found is not None
        M, ratio, t = found
        adj[a].append((b, M, ratio, t))
        Mt = [[M[j][i] for j in range(3)] for i in range(3)]
        inv_r = Fraction(1) / ratio
        inv_t = tuple(-inv_r * sum(Mt[i][j] * t[j] for j in range(3)) for i in range(3))
        adj[b].append((a, Mt, inv_r, inv_t))
        for tie in ties:
            if apply_aff(M, ratio, t, tie['a_local']) != [Fraction(v) for v in tie['b_local']]:
                bad_ties.append(tie['id'])
    gf = rc['global_frame']
    to_global = {gf: ([[1,0,0],[0,1,0],[0,0,1]], Fraction(1), (Fraction(0), Fraction(0), Fraction(0)))}
    q = [gf]
    while q:
        u = q.pop(0); Mu, ru, tu = to_global[u]
        for v, M_uv, r_uv, t_uv in adj[u]:
            if v in to_global: continue
            Mt = [[M_uv[j][i] for j in range(3)] for i in range(3)]
            r_vu = Fraction(1) / r_uv
            t_vu = tuple(-r_vu * sum(Mt[i][j] * t_uv[j] for j in range(3)) for i in range(3))
            Mv = [[sum(Mu[i][k] * Mt[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
            rv = ru * r_vu
            tv = tuple(ru * sum(Mu[i][k] * t_vu[k] for k in range(3)) + tu[i] for i in range(3))
            to_global[v] = (Mv, rv, tv); q.append(v)
    g_stations = []
    for st in br['stations']:
        M, r, t = to_global[st['frame']]
        gp = apply_aff(M, r, t, st['local'])
        g_stations.append((st['id'], [int(v) for v in gp], st['squared_range']))
    lo_b, hi_b = br['bounds']; rng = random.Random(11)
    true_pt = None; true_set = None
    for _ in range(20000):
        samp = rng.sample(g_stations, 4)
        _, p0, r0 = samp[0]; p0_sq = sum(c*c for c in p0)
        A = [[2*(pi[k]-p0[k]) for k in range(3)] for _, pi, _ in samp[1:]]
        b = [(r0 - p0_sq) - (ri - sum(c*c for c in pi)) for _, pi, ri in samp[1:]]
        A = np.array(A, dtype=float); b = np.array(b, dtype=float)
        if abs(np.linalg.det(A)) < 1e-6: continue
        pt = tuple(int(round(v)) for v in np.linalg.solve(A, b))
        if not all(lo_b <= c <= hi_b for c in pt): continue
        matches = {sid for sid, gp, sr in g_stations if sum((pt[k]-gp[k])**2 for k in range(3)) == sr}
        if len(matches) == br['genuine_ranges']:
            true_pt = pt; true_set = matches; break
    assert true_pt is not None
    bad_ranges = sorted(sid for sid, _, _ in g_stations if sid not in true_set)
    return f"{true_pt[0]},{true_pt[1]},{true_pt[2]}|" + ",".join(sorted(bad_ties)) + "|" + ",".join(bad_ranges)

def solve_eight_lane_stegogram(rec):
    j = rec['observations'][0]['json']
    probes = j['probes']; channel = j['channel']; tsha = j['answer_sha256']
    perm, pol = [], []
    for e in range(8):
        best = max(((sum(1 for lb, pb in probes if ((pb>>e)&1) == (((lb>>c)&1)^p)), c, p) for c in range(8) for p in (0, 1)))
        perm.append(best[1]); pol.append(best[2])
    assert len(set(perm)) == 8
    nibs = []
    for pb in channel:
        lb = 0
        for e in range(8):
            if ((pb >> e) & 1) ^ pol[e]:
                lb |= (1 << perm[e])
        cw = [(lb >> i) & 1 for i in range(7)]
        nibs.append(hamming74_decode(cw)[0])
    for hi_first in (True, False):
        bs = bytes(((nibs[i]<<4)|nibs[i+1]) if hi_first else ((nibs[i+1]<<4)|nibs[i]) for i in range(0, len(nibs), 2))
        if all(32 <= b < 127 for b in bs):
            ans = bs.decode('ascii')
            if hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha:
                return ans
    raise RuntimeError("Eight-Lane Stegogram failed")

def solve_signed_road_register(rec):
    j = rec['observations'][0]['json']
    cons = j['constraints']; tsha = j['answer_sha256']
    nodes = sorted({u for u, v, _ in cons} | {v for u, v, _ in cons})
    nidx = {u: i for i, u in enumerate(nodes)}
    N = len(nodes); M = len(cons)
    # L1 LP: pos[0] = 0, pos[v] - pos[u] - err_p + err_m = d, min sum(err_p + err_m)
    A = np.zeros((M + 1, N + 2*M))
    b = np.zeros(M + 1)
    for k, (u, v, d) in enumerate(cons):
        A[k, nidx[v]] = 1.0; A[k, nidx[u]] = -1.0
        A[k, N + k] = -1.0; A[k, N + M + k] = 1.0
        b[k] = float(d)
    A[M, 0] = 1.0; b[M] = 0.0
    c_obj = np.concatenate([np.zeros(N), np.ones(2*M)])
    bounds = [(None, None)] * N + [(0, None)] * (2*M)
    res = linprog(c_obj, A_eq=A, b_eq=b, bounds=bounds, method='highs')
    assert res.success
    pos = np.round(res.x[:N]).astype(int)
    for rev in (False, True):
        order = sorted(range(N), key=lambda i: pos[i], reverse=rev)
        ans = ",".join(nodes[i] for i in order)
        if hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha:
            return ans
    raise RuntimeError("Signed Road Register failed")

def solve_adjacent_powers(rec):
    j = rec['observations'][0]['json']
    probes = j['probes']; target = j['target']; tsha = j['answer_sha256']
    inv_p = {y2: y1 for x, y1, y2 in probes}
    ans = ",".join(str(inv_p[t]) for t in target)
    assert hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha
    return ans

def solve_two_half_rounds(rec):
    j = rec['observations'][0]['json']
    probes = j['probes']; target = j['target']; tsha = j['answer_sha256']
    for hi_L in (True, False):
        def split(v): return (v >> 4, v & 15) if hi_L else (v & 15, v >> 4)
        def join(L, R): return ((L << 4) | R) if hi_L else ((R << 4) | L)
        F_v = defaultdict(Counter); G_v = defaultdict(Counter)
        for x, y in probes:
            L, R = split(x); Lp, Rp = split(y)
            F_v[R][L ^ Lp] += 1
            G_v[Lp][R ^ Rp] += 1
        if len(F_v) < 16 or len(G_v) < 16: continue
        F = {k: v.most_common(1)[0][0] for k, v in F_v.items()}
        G = {k: v.most_common(1)[0][0] for k, v in G_v.items()}
        out = bytearray()
        for y in target:
            Lp, Rp = split(y)
            R = Rp ^ G[Lp]
            L = Lp ^ F[R]
            out.append(join(L, R))
        if all(32 <= b < 127 for b in out):
            ans = out.decode('ascii')
            if hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha:
                return ans
    raise RuntimeError("Two Half-Rounds failed")

def solve_projective_alphabet(rec):
    j = rec['observations'][0]['json']
    P = j['p']; probes = j['probes']; target = j['target']; tsha = j['answer_sha256']
    # Möbius map y = (a*x + b) / (c*x + d) mod P, inf represented by P
    def eval_mob(a, b, c, d, x):
        if x == P:
            return P if c % P == 0 else (a * pow(c, -1, P)) % P
        den = (c * x + d) % P
        return P if den == 0 else ((a * x + b) * pow(den, -1, P)) % P
    def inv_mob(a, b, c, d, y):
        # x = (d*y - b) / (-c*y + a)
        return eval_mob(d % P, (-b) % P, (-c) % P, a % P, y)
    # Solve 3 finite probes (x, y) by fixing c=1 or d=1
    fin = [(x, y) for x, y in probes if x != P and y != P]
    rng = random.Random(37)
    for _ in range(50000):
        samp = rng.sample(fin, 3)
        # Try normalizing d = 1 first: a*x + b - c*(x*y) = y
        A = [[x, 1, (-x * y) % P] for x, y in samp]
        bv = [y for _, y in samp]
        sol = solve_mod(A, bv, P)
        if sol is None:
            # Try normalizing c = 1, d = 0: a*x + b = x*y
            continue
        a, b, c = sol; d = 1
        if (a * d - b * c) % P == 0: continue
        bad = sum(1 for x, y in probes if eval_mob(a, b, c, d, x) != y)
        if bad <= 10:
            xs = [inv_mob(a, b, c, d, y) for y in target]
            if all(0 <= x < 128 for x in xs):
                ans = bytes(xs).decode('ascii')
                if hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha:
                    return ans
    raise RuntimeError("Projective Alphabet failed")

def solve_phase_mesh(rec):
    j = rec['observations'][0]['json']
    P = j['modulus']; anc_node, anc_val = j['anchor']; nodes = j['nodes']
    readings = j['readings']; faults = j['faults']
    nidx = {n: i for i, n in enumerate(nodes)}; N = len(nodes)
    # Build directed delta lookup d[u][v] = phase[v] - phase[u] mod P
    adj = [{} for _ in range(N)]
    for r in readings:
        u, v, d = nidx[r['a']], nidx[r['b']], r['delta'] % P
        adj[u][v] = d
        adj[v][u] = (-d) % P
    ai = nidx[anc_node]
    phases = [None] * N
    phases[ai] = anc_val % P
    # Use 2-step triangle voting from anchor!
    for v in range(N):
        if v == ai: continue
        votes = Counter()
        if v in adj[ai]: votes[(anc_val + adj[ai][v]) % P] += 1
        for w, daw in adj[ai].items():
            if v in adj[w]:
                votes[(anc_val + daw + adj[w][v]) % P] += 1
        phases[v] = votes.most_common(1)[0][0]
    # 1 round of global consensus refinement across all neighbors
    for _ in range(2):
        for v in range(N):
            if v == ai: continue
            votes = Counter((phases[u] + d) % P for u, d in adj[v].items() if False)
            # Note: adj[u][v] = phase[v] - phase[u], so phase[v] = phase[u] + adj[u][v] = phase[u] - adj[v][u]
            votes = Counter((phases[u] - d) % P for u, d in adj[v].items())
            phases[v] = votes.most_common(1)[0][0]
    bad = sorted(r['id'] for r in readings if (phases[nidx[r['b']]] - phases[nidx[r['a']]]) % P != r['delta'] % P)
    assert len(bad) == faults, f"Phase Mesh bad={len(bad)} expected {faults}"
    return ",".join(map(str, phases)) + "|" + ",".join(bad)

def solve_nonlinear_parity(rec):
    j = rec['observations'][0]['json']
    W = j['width']; deg = j['algebraic_degree_bound']
    examples = j['examples']; ct = j['ciphertext']; tcrc = j['crc32']
    # Build monomials of degree <= deg in W bits
    mons = [0]  # constant 1
    for d in range(1, deg + 1):
        for comb in itertools.combinations(range(W), d):
            m = 0
            for b in comb: m |= (1 << b)
            mons.append(m)
    NM = len(mons)
    def feat(x):
        f = 0
        for idx, m in enumerate(mons):
            if (x & m) == m: f |= (1 << idx)
        return f
    feats_ex = [feat(x) for x, _ in examples]
    rng = random.Random(53)
    anfs = []
    # Find best (min disagreements) ANF for each output bit
    for bit in range(W):
        ys = [(y >> bit) & 1 for _, y in examples]
        best = (len(examples) + 1, None)
        for att in range(5000):
            idxs = rng.sample(range(len(examples)), NM)
            sol = solve_gf2_system([feats_ex[i] | (ys[i] << NM) for i in idxs], NM)
            if sol is None: continue
            bad = sum(1 for i in range(len(examples)) if (bin(feats_ex[i] & sol).count('1') & 1) != ys[i])
            if bad < best[0]:
                best = (bad, sol)
                if bad <= max(2, len(examples) // 12):
                    # Check if we're clearly at the global minimum (noise floor << 50%)
                    if att > 50 or bad <= 8:
                        break
        anfs.append(best[1])
    # Evaluate full permutation on 0..255
    sbox = []
    for x in range(1 << W):
        fx = feat(x); y = 0
        for bit in range(W):
            if bin(fx & anfs[bit]).count('1') & 1: y |= (1 << bit)
        sbox.append(y)
    assert len(set(sbox)) == (1 << W), "Nonlinear Parity not a bijection!"
    inv = [0] * (1 << W)
    for x, y in enumerate(sbox): inv[y] = x
    pt = bytes(inv[c] for c in ct)
    assert (zlib.crc32(pt) & 0xffffffff) == tcrc
    return pt.decode('ascii') + "|" + bytes(sbox).hex()

def solve_three_plane_watermark(rec):
    j = rec['observations'][0]['json']
    W, H = j['width'], j['height']; rgb = base64.b64decode(j['rgb'])
    fids = j['fiducials']; tsha = j['answer_sha256']
    for xy_order in (True, False):
        bits = []
        for a, b in fids:
            x, y = (a, b) if xy_order else (b, a)
            off = (y * W + x) * 3
            bits.append((rgb[off] ^ rgb[off+1] ^ rgb[off+2]) & 1)
        bs = bytes(sum(bits[i*8 + k] << (7 - k) for k in range(8)) for i in range(len(bits) // 8))
        if all(32 <= c < 127 for c in bs):
            ans = bs.decode('ascii')
            if hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha:
                return ans
    raise RuntimeError("Three-Plane Watermark failed")

def solve_drifted_public_clocks(rec):
    from fractions import Fraction
    j = rec['observations'][0]['json']
    ties = j['tie_points']; targets = j['targets']; tsha = j['answer_sha256']
    by_ch = defaultdict(list)
    for ch, t, loc in ties: by_ch[ch].append((int(t), int(loc)))
    quads = {}
    for ch, pts in by_ch.items():
        votes = Counter()
        for (t1, y1), (t2, y2), (t3, y3) in itertools.combinations(pts, 3):
            if t1 == t2 or t2 == t3 or t1 == t3: continue
            # Lagrange quadratic coeff exact
            d1 = (t1 - t2) * (t1 - t3)
            d2 = (t2 - t1) * (t2 - t3)
            d3 = (t3 - t1) * (t3 - t2)
            a = Fraction(y1, d1) + Fraction(y2, d2) + Fraction(y3, d3)
            b = -Fraction(y1*(t2+t3), d1) - Fraction(y2*(t1+t3), d2) - Fraction(y3*(t1+t2), d3)
            c = Fraction(y1*t2*t3, d1) + Fraction(y2*t1*t3, d2) + Fraction(y3*t1*t2, d3)
            if a.denominator == 1 and b.denominator == 1 and c.denominator == 1 and a > 0:
                votes[(int(a), int(b), int(c))] += 1
        quads[ch] = votes.most_common(1)[0][0]
    out = []
    for ch, loc in targets:
        a, b, c = quads[ch]
        disc = b*b - 4*a*(c - int(loc))
        s = math.isqrt(disc)
        assert s * s == disc
        roots = [(-b + s) // (2*a), (-b - s) // (2*a)]
        valid = [t for t in roots if 0 <= t < 100000 and a*t*t + b*t + c == int(loc)]
        assert len(valid) == 1
        out.append(str(valid[0]))
    ans = ",".join(out)
    assert hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha
    return ans

def solve_causal_order(rec):
    j = rec['observations'][0]['json']
    events = j['events']; prec = j['precedence']; groups = j['groups']; tcrc = j['order_crc32']
    N = len(events); eidx = {e: i for i, e in enumerate(events)}
    nv = N * N  # x[e * N + p] = 1 iff event e at slot p
    A_eq, b_eq = [], []
    for e in range(N):
        v = np.zeros(nv); v[e*N:(e+1)*N] = 1
        A_eq.append(v); b_eq.append(1)
    for p in range(N):
        v = np.zeros(nv)
        for e in range(N): v[e*N + p] = 1
        A_eq.append(v); b_eq.append(1)
    for g in groups:
        ms = sorted(g['members'])
        v_sum = np.zeros(nv); v_wt = np.zeros(nv)
        for rank, m in enumerate(ms, 1):
            ei = eidx[m]
            for p in range(N):
                v_sum[ei*N + p] = p
                v_wt[ei*N + p] = rank * p
        A_eq.append(v_sum); b_eq.append(g['slot_sum'])
        A_eq.append(v_wt); b_eq.append(g['weighted'])
    A_ub, b_ub = [], []
    for u, v_e in prec:
        eu, ev = eidx[u], eidx[v_e]
        row = np.zeros(nv)
        for p in range(N):
            row[eu*N + p] = p
            row[ev*N + p] = -p
        A_ub.append(row); b_ub.append(-1)
    cons = [LinearConstraint(np.array(A_eq), b_eq, b_eq)]
    if A_ub: cons.append(LinearConstraint(np.array(A_ub), -np.inf, b_ub))
    while True:
        res = milp(c=np.zeros(nv), integrality=np.ones(nv), bounds=Bounds(0, 1), constraints=cons)
        assert res.success, res.message
        sol = np.round(res.x).astype(int).reshape(N, N)
        order = [None] * N
        for e in range(N):
            p = int(np.argmax(sol[e]))
            order[p] = events[e]
        ans = ",".join(order)
        if (zlib.crc32(ans.encode('ascii')) & 0xffffffff) == tcrc:
            return ans
        # Add no-good cut and continue
        cut = np.zeros(nv)
        for e in range(N): cut[e*N + int(np.argmax(sol[e]))] = 1
        cons.append(LinearConstraint(cut.reshape(1, -1), -np.inf, N - 1))

def solve_fragmented_seating(rec):
    j = rec['observations'][0]['json']
    names = j['names']; cons = j['constraints']
    N = len(names); nidx = {n: i for i, n in enumerate(names)}
    # Group constraints by pair (a, b)
    c_by_node = [[] for _ in range(N)]
    for c in cons:
        a, b, kind, val = nidx[c['a']], nidx[c['b']], c['kind'], c.get('value')
        c_by_node[a].append((b, kind, val, True))
        c_by_node[b].append((a, kind, val, False))
    # Order nodes by highest constraint degree
    order = sorted(range(N), key=lambda i: -len(c_by_node[i]))
    pos = [-1] * N; used = [False] * N

    def ok_pair(pa, pb, kind, val, forward):
        if not forward:
            pa, pb = pb, pa
        if kind == 'distance': return abs(pa - pb) == val
        if kind == 'before': return pa < pb
        if kind == 'after': return pa > pb
        if kind == 'parity': return (abs(pa - pb) % 2) == val
        if kind == 'gap': return abs(pa - pb) >= val
        if kind == 'adjacent': return abs(pa - pb) == 1
        raise ValueError(f"Unknown seating constraint kind: {kind}")

    def bt(d):
        if d == N: return True
        u = order[d]
        for s in range(N):
            if used[s]: continue
            good = True
            for v, kind, val, fwd in c_by_node[u]:
                if pos[v] != -1:
                    if not ok_pair(s, pos[v], kind, val, fwd):
                        good = False; break
            if good:
                pos[u] = s; used[s] = True
                if bt(d + 1): return True
                pos[u] = -1; used[s] = False
        return False

    assert bt(0), "Fragmented Seating failed"
    slots = [None] * N
    for i, s in enumerate(pos): slots[s] = names[i]
    return ",".join(slots)

def solve_black_pendulum(rec):
    j = rec['observations'][0]['json']
    imps = j['impulses']; T = len(imps)
    fx = j['final_position']
    fv_lo, fv_hi = j['final_velocity_bounds']
    ix_lo, ix_hi = j['initial_x_bounds']
    iv_lo, iv_hi = j['initial_v_bounds']
    d_lo, d_hi = j['divisors'][0], j['divisors'][-1]
    k_lo, k_hi = j['clock_shifts'][0], j['clock_shifts'][-1]
    gains = j['gain_options']
    b_lo, b_hi = j['bias_bounds']
    corrupt = j['corrupt_count']
    readings = [(r['tick'], r['sensor']) for r in j['readings']]

    fvs = np.arange(fv_lo, fv_hi + 1, dtype=np.int64)
    matches = []
    for d in range(d_lo, d_hi + 1):
        # Vectorized backward simulation from tick T-1 down to 0!
        # After tick t: (x_{t+1}, v_{t+1}). Before tick t: x_t = x_{t+1} - v_{t+1}, v_t = v_{t+1} - imp[t] + floor(x_t / d)
        x = np.full(len(fvs), fx, dtype=np.int64)
        v = fvs.copy()
        for t in range(T - 1, -1, -1):
            x = x - v
            v = v - imps[t] + np.floor_divide(x, d)
        ok_idx = np.where((x >= ix_lo) & (x <= ix_hi) & (v >= iv_lo) & (v <= iv_hi))[0]
        for idx in ok_idx:
            ix0, iv0, fv0 = int(x[idx]), int(v[idx]), int(fvs[idx])
            # Forward simulate once to get exact x_after[0..T-1]
            cx, cv = ix0, iv0
            xa = []
            for t in range(T):
                cv = cv + imps[t] - (cx // d)
                cx = cx + cv
                xa.append(cx)
            assert cx == fx and cv == fv0
            # Test (k, gain)
            for k in range(k_lo, k_hi + 1):
                if not all(0 <= tk + k < T for tk, _ in readings):
                    continue
                for g in gains:
                    b_votes = Counter(sens - g * xa[tk + k] for tk, sens in readings)
                    bias, cnt = b_votes.most_common(1)[0]
                    if b_lo <= bias <= b_hi and len(readings) - cnt == corrupt:
                        bad_ticks = sorted(tk for tk, sens in readings if g * xa[tk + k] + bias != sens)
                        matches.append(f"{ix0},{iv0},{d},{fv0},{k},{g},{bias}|" + ",".join(map(str, bad_ticks)))
    assert len(matches) == 1, f"Black Pendulum matches={len(matches)}: {matches}"
    return matches[0]

def solve_sealed_cargo(rec):
    j = rec['observations'][0]['json']
    weights = j['weights']; cap = j['capacity']; incomp = j['incompatibilities']
    N = len(weights)
    bad_adj = [0] * N
    for u, v in incomp:
        bad_adj[u] |= (1 << v); bad_adj[v] |= (1 << u)
    # Enumerate all valid non-empty single-container masks grouped by lowest item index!
    bins_by_min = [[] for _ in range(N)]
    for m in range(1, 1 << N):
        # Quick weight & incompatibility check
        lsb = m & -m
        first = lsb.bit_length() - 1
        # Check weight and pairwise incompatibility
        w = 0; bad = 0; tmp = m; ok = True
        while tmp:
            b = tmp & -tmp
            i = b.bit_length() - 1
            tmp ^= b
            w += weights[i]
            if w > cap or (bad & b):
                ok = False; break
            bad |= bad_adj[i]
        if ok:
            tup = tuple(i for i in range(N) if (m >> i) & 1)
            bins_by_min[first].append((tup, m))
    for i in range(N):
        bins_by_min[i].sort()  # lexicographical order of item tuples!
    # Subset DP: dp[mask] = min containers to pack items in `mask`
    INF = N + 1
    dp = [INF] * (1 << N)
    dp[0] = 0
    for mask in range(1, 1 << N):
        first = (mask & -mask).bit_length() - 1
        best = INF
        for _, bm in bins_by_min[first]:
            if (bm & mask) == bm:
                cand = 1 + dp[mask ^ bm]
                if cand < best:
                    best = cand
        dp[mask] = best
    # Reconstruct lexicographically smallest container vector
    full = (1 << N) - 1
    opt_k = dp[full]
    containers = []
    rem = full
    while rem:
        first = (rem & -rem).bit_length() - 1
        for tup, bm in bins_by_min[first]:
            if (bm & rem) == bm and 1 + dp[rem ^ bm] == dp[rem]:
                containers.append(tup)
                rem ^= bm
                break
    assert len(containers) == opt_k
    return f"{opt_k}|" + ";".join(",".join(map(str, c)) for c in containers)

def solve_packed_oracle(rec):
    obs = obs_by_name(rec)
    fix = obs['assembler-fixtures.json']['json']
    ct = obs['compound-traces.json']['json']
    prog_raw = base64.b64decode(obs['program.bin']['base64'])
    term_hex = obs['terminal.json']['json']['exported']
    # Step 1: Infer field_order (source field index for each serialized byte 0..2) and byte masks
    pairs = [(f['logical'], bytes.fromhex(f['packed'])) for f in fix['fixtures']]
    field_order = []; masks = []
    for pos in range(3):
        best = None
        for src_i in range(3):
            m, votes = Counter(pk[pos] ^ lg[src_i] for lg, pk in pairs).most_common(1)[0]
            if best is None or votes > best[0]: best = (votes, src_i, m)
        field_order.append(best[1]); masks.append(best[2])
    assert len(set(field_order)) == 3

    def unpack_stream(raw_b):
        insns = []
        for i in range(0, len(raw_b), 3):
            vals = [0, 0, 0]
            for pos in range(3):
                vals[field_order[pos]] = raw_b[i + pos] ^ masks[pos]
            insns.append(tuple(vals))
        return insns

    R = ct['registers']
    parsed_traces = []
    for tr in ct['traces']:
        bef = list(bytes.fromhex(tr['before']))
        aft = list(bytes.fromhex(tr['exported_after']))
        insns = unpack_stream(bytes.fromhex(tr['packed_stream']))
        parsed_traces.append((bef, insns, aft))

    # Step 2: Infer export permutation: export_order[e] = canonical register index r
    # Majority vote over untouched registers in traces!
    export_order = []
    for e in range(R):
        best = max(((sum(1 for bef, _, aft in parsed_traces if aft[e] == bef[r]), r) for r in range(R)))
        export_order.append(best[1])
    assert len(set(export_order)) == R

    # Unpermute exported_after to canonical after
    canon_traces = []
    all_ops = set()
    for bef, insns, exp_aft in parsed_traces:
        aft = [0] * R
        for e in range(R): aft[export_order[e]] = exp_aft[e]
        canon_traces.append((bef, insns, aft))
        for op, a, b in insns: all_ops.add(op)
    op_list = sorted(all_ops)
    assert len(op_list) == 7

    # Step 3: Infer bijection op_list -> ['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX']
    OPNAMES = ['XOR', 'ADD', 'ROL', 'SWAP', 'MIX', 'MUL', 'XORMIX']
    def exec_one(regs, opname, a, b):
        if opname == 'XOR': regs[a] ^= b
        elif opname == 'ADD': regs[a] = (regs[a] + b) & 0xFF
        elif opname == 'ROL':
            s = b & 7
            v = regs[a]
            regs[a] = ((v << s) | (v >> (8 - s))) & 0xFF
        elif opname == 'SWAP':
            bb = b % R
            regs[a], regs[bb] = regs[bb], regs[a]
        elif opname == 'MIX':
            regs[a] = (regs[a] + regs[b % R]) & 0xFF
        elif opname == 'MUL':
            regs[a] = (regs[a] * (b | 1)) & 0xFF
        elif opname == 'XORMIX':
            regs[a] ^= regs[b % R]

    def inv_one(regs, opname, a, b):
        if opname == 'XOR': regs[a] ^= b
        elif opname == 'ADD': regs[a] = (regs[a] - b) & 0xFF
        elif opname == 'ROL':
            s = b & 7
            v = regs[a]
            regs[a] = ((v >> s) | (v << (8 - s))) & 0xFF
        elif opname == 'SWAP':
            bb = b % R
            regs[a], regs[bb] = regs[bb], regs[a]
        elif opname == 'MIX':
            regs[a] = (regs[a] - regs[b % R]) & 0xFF
        elif opname == 'MUL':
            regs[a] = (regs[a] * pow(b | 1, -1, 256)) & 0xFF
        elif opname == 'XORMIX':
            regs[a] ^= regs[b % R]

    # Pre-filter: reg-reg ops (SWAP, MIX, XORMIX) only ever have b < R (or check!)
    # Even simpler: sort canon_traces shortest first and check all 5040 permutations!
    short_tr = sorted(canon_traces, key=lambda t: len(t[1]))[:12]
    op_map = None
    for perm_names in itertools.permutations(OPNAMES):
        mp = dict(zip(op_list, perm_names))
        ok = True
        for bef, insns, aft in short_tr:
            regs = list(bef)
            for op, a, b in insns:
                exec_one(regs, mp[op], a, b)
            if regs != aft:
                ok = False; break
        if ok:
            # Verify on ALL traces
            if all((lambda regs: [exec_one(regs, mp[op], a, b) for op, a, b in insns] and regs == aft)(list(bef)) for bef, insns, aft in canon_traces):
                op_map = mp; break
    assert op_map is not None

    # Step 4: Reverse program.bin from terminal state
    term_exp = list(bytes.fromhex(term_hex))
    regs = [0] * R
    for e in range(R): regs[export_order[e]] = term_exp[e]
    prog_insns = unpack_stream(prog_raw)
    for op, a, b in reversed(prog_insns):
        inv_one(regs, op_map[op], a, b)
    init_hex = bytes(regs).hex()
    op_str = ",".join(f"{op}:{op_map[op]}" for op in op_list)
    return f"{init_hex}|{','.join(map(str, field_order))}|{','.join(map(str, masks))}|{','.join(map(str, export_order))}|{op_str}"

def solve_twofold_inventory(rec):
    j = rec['observations'][0]['json']
    items = j['items']; tm = j['total_mass']; tf = j['total_flux']; ccs = j['class_counts']
    n_cls = len(ccs)
    by_cls = [[] for _ in range(n_cls)]
    for it in items:
        by_cls[it['class']].append((it['id'], it['mass'], it['flux']))
    # Generate per-class combinations (sum_m, sum_f, tuple_of_ids)
    cls_combs = []
    for c in range(n_cls):
        cl = []
        for comb in itertools.combinations(by_cls[c], ccs[c]):
            cl.append((sum(x[1] for x in comb), sum(x[2] for x in comb), tuple(x[0] for x in comb)))
        cls_combs.append(cl)
    # Split classes into balanced left/right halves for meet-in-the-middle
    # Sort classes or find best split index
    best_split = min(range(1, n_cls), key=lambda k: max(math.prod(len(cls_combs[i]) for i in range(k)),
                                                        math.prod(len(cls_combs[i]) for i in range(k, n_cls))))
    left_map = {}
    def gen_half(c_range):
        cur = [(0, 0, ())]
        for c in c_range:
            nxt = []
            for sm, sf, ids in cur:
                for cm, cf, cids in cls_combs[c]:
                    nxt.append((sm + cm, sf + cf, ids + cids))
            cur = nxt
        return cur
    for sm, sf, ids in gen_half(range(0, best_split)):
        left_map[(sm, sf)] = ids
    for sm, sf, ids in gen_half(range(best_split, n_cls)):
        need = (tm - sm, tf - sf)
        if need in left_map:
            all_ids = sorted(left_map[need] + ids)
            return ",".join(all_ids)
    raise RuntimeError("Twofold Inventory failed")

def solve_quadrature_watermark(rec):
    j = rec['observations'][0]['json']
    bins = j['bins']; B = j['block_samples']; alpha = j['alphabet']
    pilot = np.array(j['pilot'], dtype=np.float64); tgt = np.array(j['target'], dtype=np.float64)
    tsha = j['answer_sha256']
    def spec_vec(seg):
        v = np.abs(np.fft.rfft(seg))[bins]
        return v / (np.linalg.norm(v) + 1e-12)
    p_vecs = np.array([spec_vec(pilot[i*B:(i+1)*B]) for i in range(len(alpha))])
    # Also extract active bin tuple (> 0.45 * max)
    def bin_key(seg):
        v = np.abs(np.fft.rfft(seg))[bins]
        mx = np.max(v)
        return tuple(bins[i] for i in range(len(bins)) if v[i] > 0.45 * mx)
    k2c = {bin_key(pilot[i*B:(i+1)*B]): ch for i, ch in enumerate(alpha)}
    n_sym = len(tgt) // B
    # Try exact bin_key first, then cosine similarity against pilot spectra
    out_k = [k2c.get(bin_key(tgt[i*B:(i+1)*B]), '') for i in range(n_sym)]
    if all(out_k):
        ans = ''.join(out_k)
        if hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha:
            return ans
    out_c = [alpha[int(np.argmax(p_vecs @ spec_vec(tgt[i*B:(i+1)*B])))] for i in range(n_sym)]
    ans = ''.join(out_c)
    assert hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha
    return ans

def solve_frozen_recurrence(rec):
    j = rec['observations'][0]['json']
    P = j['modulus']; order = j['order']; traces = j['traces']
    seed = list(j['terminal_seed']); fc = j['forecast_count']
    rng = random.Random(61)
    coeffs = None
    for _ in range(50000):
        samp = rng.sample(traces, order)
        # s[order] = sum_{k=0..order-1} c[k] * s[order - 1 - k] mod P
        A = [[tr[order - 1 - k] for k in range(order)] for tr in samp]
        b = [tr[order] for tr in samp]
        sol = solve_mod(A, b, P)
        if sol is None: continue
        # Verify EVERY trace has exactly 1 corrupted post-seed value!
        ok = True
        for tr in traces:
            seq = list(tr[:order])
            bad = 0
            for t in range(order, len(tr)):
                nxt = sum(sol[k] * seq[-1 - k] for k in range(order)) % P
                if nxt != tr[t]:
                    bad += 1
                    if bad > 1: ok = False; break
                seq.append(nxt)
            if not ok or bad != 1:
                ok = False; break
        if ok:
            coeffs = sol; break
    assert coeffs is not None, "Frozen Recurrence failed"
    seq = list(seed)
    fcast = []
    for _ in range(fc):
        nxt = sum(coeffs[k] * seq[-1 - k] for k in range(order)) % P
        seq.append(nxt); fcast.append(nxt)
    return ",".join(map(str, coeffs)) + "|" + ",".join(map(str, fcast))

def solve_cold_constellation(rec):
    obs = obs_by_name(rec)
    cat_list = obs['catalog.json']['json']['stars']
    pl = obs['plate.json']['json']
    cat_map = {sid: (float(x), float(y)) for sid, x, y in cat_list}
    cat_ids = [sid for sid, _, _ in cat_list]
    cat_xy = np.array([[x, y] for _, x, y in cat_list], dtype=np.float64)
    det_xy = np.array(pl['detected_stars'], dtype=np.float64)
    fids = np.array(pl['fiducials'], dtype=np.float64)
    poss_ids = pl['possible_fiducial_ids']
    poss_xy = np.array([cat_map[sid] for sid in poss_ids], dtype=np.float64)
    s_lo, s_hi = pl['scale_bounds']
    tol = pl['matching_tolerance']
    n_gen = pl['genuine_stars']

    # Fit 2D similarity transform (optionally reflecting catalog y -> -y):
    # [u, v] = [[a, -b], [b, a]] @ [x, sgn*y] + [tx, ty]
    # Linear in (a, b, tx, ty)!
    def fit_sim(src_xy, dst_xy, refl):
        x = src_xy[:, 0]
        y = -src_xy[:, 1] if refl else src_xy[:, 1]
        n = len(x)
        A = np.zeros((2*n, 4))
        b_vec = np.zeros(2*n)
        A[0::2, 0] = x; A[0::2, 1] = -y; A[0::2, 2] = 1.0; b_vec[0::2] = dst_xy[:, 0]
        A[1::2, 0] = y; A[1::2, 1] =  x; A[1::2, 3] = 1.0; b_vec[1::2] = dst_xy[:, 1]
        p, _, _, _ = np.linalg.lstsq(A, b_vec, rcond=None)
        return p  # (a, b, tx, ty)

    def apply_sim(xy, p, refl):
        a, b, tx, ty = p
        x = xy[:, 0]
        y = -xy[:, 1] if refl else xy[:, 1]
        return np.column_stack([a*x - b*y + tx, b*x + a*y + ty])

    # Precompute distances between fid[0] and fid[1]
    d_f01 = float(np.linalg.norm(fids[1] - fids[0]))
    NP = len(poss_ids)
    # Pairwise distances among poss_xy
    diff_p = poss_xy[:, None, :] - poss_xy[None, :, :]
    dist_p = np.linalg.norm(diff_p, axis=2)

    # Also pick fiducial pair with largest separation for maximum numerical accuracy!
    f_pairs = [(np.linalg.norm(fids[i] - fids[j]), i, j) for i in range(len(fids)) for j in range(i+1, len(fids))]
    _, fi0, fi1 = max(f_pairs)
    d_f = float(np.linalg.norm(fids[fi1] - fids[fi0]))
    other_fis = [k for k in range(len(fids)) if k not in (fi0, fi1)]

    seen_fid_sets = set()
    for i in range(NP):
        for j in range(NP):
            if i == j: continue
            dp = dist_p[i, j]
            if dp < 1e-6: continue
            sc_est = d_f / dp
            if not (s_lo * 0.95 <= sc_est <= s_hi * 1.05): continue
            src2 = poss_xy[[i, j]]
            dst2 = fids[[fi0, fi1]]
            for refl in (False, True):
                p = fit_sim(src2, dst2, refl)
                # Transform all poss_xy and check if other_fis match!
                mapped = apply_sim(poss_xy, p, refl)
                matched_fids = {fi0: i, fi1: j}
                ok = True
                for fk in other_fis:
                    dists = np.linalg.norm(mapped - fids[fk], axis=1)
                    bi = int(np.argmin(dists))
                    if dists[bi] > 15.0 or bi in matched_fids.values():
                        ok = False; break
                    matched_fids[fk] = bi
                if not ok: continue
                key = (refl, tuple(matched_fids[k] for k in range(len(fids))))
                if key in seen_fid_sets: continue
                seen_fid_sets.add(key)
                # Refine transform on all 5 fiducials!
                src5 = poss_xy[[matched_fids[k] for k in range(len(fids))]]
                p5 = fit_sim(src5, fids, refl)
                sc5 = math.hypot(p5[0], p5[1])
                if not (s_lo <= sc5 <= s_hi): continue
                err5 = np.linalg.norm(apply_sim(src5, p5, refl) - fids, axis=1)
                if np.max(err5) > tol: continue
                # Match full catalog against detected_stars!
                fid_id_set = {poss_ids[matched_fids[k]] for k in range(len(fids))}
                cat_mapped = apply_sim(cat_xy, p5, refl)
                # Compute nearest catalog star for each detected star (vectorized)
                # det_xy: (98, 2), cat_mapped: (1100, 2)
                dmat = np.linalg.norm(det_xy[:, None, :] - cat_mapped[None, :, :], axis=2)
                min_c = np.argmin(dmat, axis=1)
                min_d = dmat[np.arange(len(det_xy)), min_c]
                pairs_m = [(int(min_c[di]), di, float(min_d[di])) for di in range(len(det_xy)) if min_d[di] <= tol * 1.5 and cat_ids[int(min_c[di])] not in fid_id_set]
                if len(pairs_m) >= n_gen - 2:
                    # Refine transform on 5 fiducials + matched stars!
                    src_all = np.vstack([src5, cat_xy[[c for c, _, _ in pairs_m]]])
                    dst_all = np.vstack([fids, det_xy[[d for _, d, _ in pairs_m]]])
                    pf = fit_sim(src_all, dst_all, refl)
                    scf = math.hypot(pf[0], pf[1])
                    if not (s_lo <= scf <= s_hi): continue
                    if np.max(np.linalg.norm(apply_sim(src5, pf, refl) - fids, axis=1)) > tol: continue
                    cm2 = apply_sim(cat_xy, pf, refl)
                    dmat2 = np.linalg.norm(det_xy[:, None, :] - cm2[None, :, :], axis=2)
                    mc2 = np.argmin(dmat2, axis=1)
                    md2 = dmat2[np.arange(len(det_xy)), mc2]
                    gen_ids = sorted({cat_ids[int(mc2[di])] for di in range(len(det_xy)) if md2[di] <= tol and cat_ids[int(mc2[di])] not in fid_id_set})
                    if len(gen_ids) == n_gen:
                        return ",".join(gen_ids) + "|" + ",".join(sorted(fid_id_set))
    raise RuntimeError("Cold Constellation failed")

def solve_reversible_loom(rec):
    j = rec['observations'][0]['json']
    W = j['width']; mask = (1 << W) - 1; cals = j['calibration']
    def rot_l(x, r):
        r %= W
        return (((x << r) & mask) | (x >> (W - r))) & mask
    def apply_rule(row, rule):
        left = ((row << 1) & mask) | (row >> (W - 1))
        right = (row >> 1) | ((row & 1) << (W - 1))
        center = row
        out = 0
        for idx in range(8):
            if (rule >> idx) & 1:
                l = left if (idx & 4) else (~left & mask)
                c = center if (idx & 2) else (~center & mask)
                r = right if (idx & 1) else (~right & mask)
                out |= (l & c & r)
        return out
    found = None
    cal0 = cals[0]
    for rule in range(256):
        A, B = cal0['initial']
        for _ in range(cal0['steps']): A, B = B, A ^ apply_rule(B, rule)
        for rot in range(W):
            if [rot_l(A, rot), rot_l(B, rot)] == cal0['exported']:
                ok = True
                for cal in cals[1:]:
                    ca, cb = cal['initial']
                    for _ in range(cal['steps']): ca, cb = cb, ca ^ apply_rule(cb, rule)
                    if [rot_l(ca, rot), rot_l(cb, rot)] != cal['exported']:
                        ok = False; break
                if ok:
                    found = (rule, rot); break
        if found: break
    assert found is not None
    rule, rot = found
    A = rot_l(j['exported_terminal'][0], W - rot)
    B = rot_l(j['exported_terminal'][1], W - rot)
    for _ in range(j['main_steps']):
        A, B = B ^ apply_rule(A, rule), A
    return f"{rule},{rot},{A},{B}"

def solve_residue_chronicle(rec):
    obs = obs_by_name(rec)
    caps = obs['captures.json']['json']; cal = obs['channel-calibration.json']['json']
    bit_lim = caps['bit_limit']; faults = caps['faults']; tsha = caps['sha256']
    bound = 1 << bit_lim
    nbytes = (bit_lim + 7) // 8
    cal_map = {c['channel']: c for c in cal['channels']}
    # Recover exact residue r_i mod p_i for each channel
    ch_res = []
    for r in caps['records']:
        cid = r['channel']; cap_v = r['captured']
        cinfo = cal_map[cid]; p = cinfo['modulus']; tvs = cinfo['test_vectors']
        votes = Counter()
        for i in range(len(tvs)):
            x1, y1 = tvs[i]
            for k in range(i + 1, len(tvs)):
                x2, y2 = tvs[k]
                dx = (x1 - x2) % p
                if dx == 0: continue
                g = ((y1 - y2) * pow(dx, -1, p)) % p
                b = (y1 - g * x1) % p
                votes[(g, b)] += 1
        g, b = votes.most_common(1)[0][0]
        assert sum(1 for x, y in tvs if (g * x + b) % p != y) == cal['faults_per_channel']
        rv = ((cap_v - b) * pow(g, -1, p)) % p
        ch_res.append((cid, p, rv))
    # Sort descending by modulus so fewest channels exceed `bound`
    ch_res.sort(key=lambda t: -t[1])
    # Determine minimum k such that product of smallest k primes > bound
    prod = 1; k_min = 0
    for _, p, _ in reversed(ch_res):
        prod *= p; k_min += 1
        if prod > bound: break
    M = len(ch_res)
    def crt(subset):
        x = 0; mod = 1
        for _, p, r in subset:
            t = ((r - x) * pow(mod, -1, p)) % p
            x += mod * t
            mod *= p
        return x, mod
    rng = random.Random(101)
    for _ in range(100000):
        samp = rng.sample(ch_res, k_min)
        x, mod = crt(samp)
        if x >= bound: continue
        bad = [cid for cid, p, r in ch_res if x % p != r]
        if len(bad) == faults:
            if hashlib.sha256(x.to_bytes(nbytes, 'big')).hexdigest() == tsha:
                return f"{x}|" + ",".join(sorted(bad))
    raise RuntimeError("Residue Chronicle failed")

def solve_balanced_severance(rec):
    j = rec['observations'][0]['json']
    V = j['vertices']; Lsz = j['left_size']; edges = j['edges']; quotas = j['quotas']
    E = len(edges)
    # Variables: x_0..x_{V-1} (binary), z_0..z_{E-1} (continuous >= 0)
    nv = V + E
    c_obj = np.zeros(nv)
    for ei, (u, v, w) in enumerate(edges): c_obj[V + ei] = float(w)
    integrality = np.concatenate([np.ones(V), np.zeros(E)])
    lb = np.zeros(nv); ub = np.concatenate([np.ones(V), np.ones(E)])
    lb[0] = 1.0  # vertex 0 on left
    A_eq = []; b_eq = []
    # sum x_v == Lsz
    row = np.zeros(nv); row[:V] = 1.0
    A_eq.append(row); b_eq.append(float(Lsz))
    for q in quotas:
        row = np.zeros(nv)
        for v in q['vertices']: row[v] = 1.0
        A_eq.append(row); b_eq.append(float(q['left_count']))
    A_ub = []; b_ub = []
    for ei, (u, v, w) in enumerate(edges):
        # x_u - x_v - z_e <= 0  and  x_v - x_u - z_e <= 0
        r1 = np.zeros(nv); r1[u] = 1.0; r1[v] = -1.0; r1[V + ei] = -1.0
        r2 = np.zeros(nv); r2[v] = 1.0; r2[u] = -1.0; r2[V + ei] = -1.0
        A_ub.append(r1); b_ub.append(0.0)
        A_ub.append(r2); b_ub.append(0.0)
    cons = [
        LinearConstraint(np.array(A_eq), b_eq, b_eq),
        LinearConstraint(np.array(A_ub), -np.inf, b_ub),
    ]
    res = milp(c=c_obj, integrality=integrality, bounds=Bounds(lb, ub), constraints=cons)
    assert res.success, res.message
    opt_cut = int(round(res.fun))
    # Exact lexicographic tie-breaking on left vertices (ascending): prefer x_v = 1 for v = 1..V-1
    cur_x = np.round(res.x[:V]).astype(int)
    cons_opt = cons + [LinearConstraint(c_obj.reshape(1, -1), -np.inf, float(opt_cut) + 1e-4)]
    for v in range(1, V):
        if cur_x[v] == 1:
            lb[v] = 1.0
        else:
            tlb = lb.copy(); tlb[v] = 1.0
            r2 = milp(c=np.zeros(nv), integrality=integrality, bounds=Bounds(tlb, ub), constraints=cons_opt)
            if r2.success:
                lb[v] = 1.0
                cur_x = np.round(r2.x[:V]).astype(int)
            else:
                ub[v] = 0.0
    left = [v for v in range(V) if cur_x[v] == 1]
    chk = sum(w for u, v, w in edges if cur_x[u] != cur_x[v])
    assert chk == opt_cut and len(left) == Lsz
    return f"{opt_cut}|" + ",".join(map(str, left))

def solve_clockwork_oracle(rec):
    obs = obs_by_name(rec)
    cal = obs['calibration.json']['json']; prog = obs['program.json']['json']
    R = cal['registers']
    parsed = [(list(bytes.fromhex(t['before'])), [tuple(x) for x in t['instructions']], list(bytes.fromhex(t['exported_after']))) for t in cal['compound_traces']]
    export_order = [max(((sum(1 for bef, _, aft in parsed if aft[e] == bef[r]), r) for r in range(R)))[1] for e in range(R)]
    assert len(set(export_order)) == R
    canon = []; all_ops = set()
    for bef, insns, exp_aft in parsed:
        aft = [0] * R
        for e in range(R): aft[export_order[e]] = exp_aft[e]
        canon.append((bef, insns, aft))
        for op, a, b in insns: all_ops.add(op)
    op_list = sorted(all_ops)
    OPNAMES = ['XOR', 'ADD', 'ROL', 'SWAP', 'MIX', 'MUL', 'XORMIX']
    def exec_one(regs, opname, a, b):
        if opname == 'XOR': regs[a] ^= b
        elif opname == 'ADD': regs[a] = (regs[a] + b) & 0xFF
        elif opname == 'ROL': s = b & 7; v = regs[a]; regs[a] = ((v << s) | (v >> (8 - s))) & 0xFF
        elif opname == 'SWAP': bb = b % R; regs[a], regs[bb] = regs[bb], regs[a]
        elif opname == 'MIX': regs[a] = (regs[a] + regs[b % R]) & 0xFF
        elif opname == 'MUL': regs[a] = (regs[a] * (b | 1)) & 0xFF
        elif opname == 'XORMIX': regs[a] ^= regs[b % R]
    def inv_one(regs, opname, a, b):
        if opname == 'XOR': regs[a] ^= b
        elif opname == 'ADD': regs[a] = (regs[a] - b) & 0xFF
        elif opname == 'ROL': s = b & 7; v = regs[a]; regs[a] = ((v >> s) | (v << (8 - s))) & 0xFF
        elif opname == 'SWAP': bb = b % R; regs[a], regs[bb] = regs[bb], regs[a]
        elif opname == 'MIX': regs[a] = (regs[a] - regs[b % R]) & 0xFF
        elif opname == 'MUL': regs[a] = (regs[a] * pow(b | 1, -1, 256)) & 0xFF
        elif opname == 'XORMIX': regs[a] ^= regs[b % R]
    short_tr = sorted(canon, key=lambda t: len(t[1]))[:12]
    op_map = None
    for perm_names in itertools.permutations(OPNAMES):
        mp = dict(zip(op_list, perm_names))
        ok = True
        for bef, insns, aft in short_tr:
            regs = list(bef)
            for op, a, b in insns: exec_one(regs, mp[op], a, b)
            if regs != aft: ok = False; break
        if ok:
            if all((lambda regs: [exec_one(regs, mp[op], a, b) for op, a, b in insns] and regs == aft)(list(bef)) for bef, insns, aft in canon):
                op_map = mp; break
    assert op_map is not None
    term_exp = list(bytes.fromhex(prog['exported_terminal']))
    regs = [0] * R
    for e in range(R): regs[export_order[e]] = term_exp[e]
    for op, a, b in reversed(prog['instructions']): inv_one(regs, op_map[op], a, b)
    op_str = ",".join(f"{op}:{op_map[op]}" for op in op_list)
    return f"{bytes(regs).hex()}|{','.join(map(str, export_order))}|{op_str}"

def solve_composite_register(rec):
    j = rec['observations'][0]['json']
    P = j['p']; probes = j['probes']; target = j['target']; tsha = j['answer_sha256']
    D = len(probes[0][0])
    A_rows = []; b_vec = []
    rng = random.Random(71)
    for coord in range(D):
        sol_c = None
        for _ in range(50000):
            samp = rng.sample(probes, D + 1)
            M = [list(x) + [1] for x, _ in samp]
            rhs = [y[coord] for _, y in samp]
            sol = solve_mod(M, rhs, P)
            if sol is None: continue
            bad = sum(1 for x, y in probes if (sum(sol[k]*x[k] for k in range(D)) + sol[D]) % P != y[coord])
            if bad <= 6:
                sol_c = sol; break
        assert sol_c is not None
        A_rows.append(sol_c[:D]); b_vec.append(sol_c[D])
    out = bytearray()
    for y in target:
        rhs = [(y[i] - b_vec[i]) % P for i in range(D)]
        x = solve_mod(A_rows, rhs, P)
        out.extend(x)
    mb = bytes(out).rstrip(b'\x00')
    ans = mb.decode('ascii')
    assert hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha
    return ans

def solve_feedback_cell(rec):
    j = rec['observations'][0]['json']
    P = j['p']; probes = j['probes']; inputs = j['inputs']; val = j['terminal']; tsha = j['answer_sha256']
    votes = Counter()
    for i in range(len(probes)):
        s1, u1, n1 = probes[i]
        for k in range(i + 1, len(probes)):
            s2, u2, n2 = probes[k]
            sol = solve_mod([[s1, u1], [s2, u2]], [n1, n2], P)
            if sol is not None: votes[tuple(sol)] += 1
    a, b = votes.most_common(1)[0][0]
    inv_a = pow(a, -1, P)
    for inp in reversed(inputs):
        val = ((val - b * inp) * inv_a) % P
    ans = str(val)
    assert hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha
    return ans

def solve_residue_mirror(rec):
    j = rec['observations'][0]['json']
    rows = j['rows']; tsha = j['answer_sha256']
    pts = []
    for p, sr, pr, a, b, qt, ct in rows:
        # roots of v^2 - sr*v + pr = 0 mod p: v = (sr +- sqrt(sr^2 - 4*pr)) / 2
        disc = (sr * sr - 4 * pr) % p
        s = tonelli_shanks(disc, p)
        inv2 = pow(2, -1, p)
        r1 = ((sr + s) * inv2) % p
        r2 = ((sr - s) * inv2) % p
        cands = [v for v in {r1, r2} if (a*v*v + b*v) % p == qt and (v*v*v + 3*v + 5) % p == ct]
        if len(cands) == 1:
            pts.append((p, cands[0]))
    # Try direct CRT of all matched rows first
    def crt(subset):
        x = 0; mod = 1
        for p, r in subset:
            t = ((r - x) * pow(mod, -1, p)) % p
            x += mod * t; mod *= p
        return x, mod
    x, mod = crt(pts)
    if hashlib.sha256(str(x).encode('ascii')).hexdigest() == tsha:
        return str(x)
    # Fallback RANSAC CRT below 2^105 if any faulty rows
    bound = 1 << 105
    pts.sort(key=lambda t: -t[0])
    prod = 1; k_min = 0
    for p, _ in reversed(pts):
        prod *= p; k_min += 1
        if prod > bound: break
    rng = random.Random(109)
    for _ in range(100000):
        samp = rng.sample(pts, k_min)
        x, _ = crt(samp)
        if x < bound and hashlib.sha256(str(x).encode('ascii')).hexdigest() == tsha:
            return str(x)
    raise RuntimeError("Residue Mirror failed")

def solve_subset_transcript(rec):
    import re
    j = rec['observations'][0]['json']
    ws = j['weights']; target_s = j['sum']; target_c = j['check']; tsha = j['answer_sha256']
    N = len(ws)
    m = re.search(r'exactly\s+(\d+)\s+set\s+bits', rec['specification'])
    K = int(m.group(1)) if m else 15
    cubes = [(i + 1) ** 3 for i in range(N)]
    half = N // 2
    # Build left half subsets via Gray-like or iterative expansion (only 2^17 = 131072)
    def gen_half(start, end):
        # returns list of (cnt, wsum, csum, mask_local)
        res = [(0, 0, 0, 0)]
        for i in range(start, end):
            wi = ws[i]; ci = cubes[i]; bit = 1 << (i - start)
            res.extend([(c + 1, w + wi, cb + ci, m | bit) for c, w, cb, m in res if c < K])
        return res
    left_map = defaultdict(list)
    for c, w, cb, m in gen_half(0, half):
        left_map[(c, w, cb)].append(m)
    for c, w, cb, m in gen_half(half, N):
        need = (K - c, target_s - w, target_c - cb)
        if need in left_map:
            for lm in left_map[need]:
                full_m = lm | (m << half)
                idxs = [i for i in range(N) if (full_m >> i) & 1]
                ans = ",".join(map(str, idxs))
                if hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha:
                    return ans
    raise RuntimeError("Subset Transcript failed")

def solve_prism_matrix(rec):
    obs = obs_by_name(rec)
    cal = obs['calibration.json']['json']; cap = obs['capture.json']['json']
    P = cal['modulus']; D = len(cal['channel_labels'][0]['canonical'])
    # Step 1: Export permutation exp_order[e] = canonical_idx
    exp_order = []
    for e in range(D):
        best = max(((sum(1 for lb in cal['channel_labels'] if lb['exported'][e] == lb['canonical'][c]), c) for c in range(D)))
        exp_order.append(best[1])
    assert len(set(exp_order)) == D
    def unperm(vec):
        out = [0] * D
        for e in range(D): out[exp_order[e]] = vec[e]
        return out
    samples = [(s['id'], s['stimulus'], unperm(s['exported'])) for s in cal['samples']]
    # Step 2: RANSAC for 6x6 affine map y = A*x + b mod P
    # Note: 9 of 36 samples are completely corrupted (all 6 coords), so find one clean 7-sample subset for ALL coords!
    rng = random.Random(89); sf = cal['sample_faults']
    A_rows = None; b_vec = None; bad_ids = None
    for _ in range(50000):
        samp = rng.sample(samples, D + 1)
        M = [list(x) + [1] for _, x, _ in samp]
        rows = []; bs = []; ok = True
        for coord in range(D):
            sol = solve_mod(M, [y[coord] for _, _, y in samp], P)
            if sol is None: ok = False; break
            rows.append(sol[:D]); bs.append(sol[D])
        if not ok: continue
        bad = []
        for sid, x, y in samples:
            pred = [(sum(rows[c][k]*x[k] for k in range(D)) + bs[c]) % P for c in range(D)]
            if pred != y:
                bad.append(sid)
                if len(bad) > sf: break
        if len(bad) == sf:
            A_rows = rows; b_vec = bs; bad_ids = sorted(bad); break
    assert A_rows is not None
    # Step 3: Decrypt chained capture blocks
    alpha = cap['alphabet']; fb = list(cap['initial_feedback'])
    chars = []
    for blk in cap['blocks']:
        y = unperm(blk)
        rhs = [(y[i] - b_vec[i]) % P for i in range(D)]
        u = solve_mod(A_rows, rhs, P)
        pt = [(u[i] - fb[i]) % P for i in range(D)]
        for v in pt: chars.append(alpha[v])
        fb = y
    msg = ''.join(chars)
    assert (zlib.crc32(msg.encode('ascii')) & 0xffffffff) == cap['crc32']
    return msg + "|" + ",".join(bad_ids)

def solve_sable_grammar(rec):
    j = rec['observations'][0]['json']
    exs = j['examples']; queries = j['queries']
    by_tense = defaultdict(list)
    for ex in exs:
        by_tense[ex['gloss'][5]].append((ex['utterance'].split(), ex['gloss']))
    tenses = sorted(by_tense.keys())

    # Step 1: For each tense, identify which slot (0,1,2) is S, O, V by determinism wrt gloss fields
    role_pos = {}  # tense -> {'S': p, 'O': p, 'V': p}
    for t, items in by_tense.items():
        scores = {}
        for pos in range(3):
            # Check consistency of mapping gloss_key -> token
            def consistency(key_fn):
                mp = defaultdict(set)
                for toks, g in items:
                    k = key_fn(g)
                    if '?' not in k: mp[k].add(toks[pos])
                if not mp: return 999
                return sum(len(v) - 1 for v in mp.values())
            scores[pos] = {
                'S': consistency(lambda g: (g[0], g[1])),
                'O': consistency(lambda g: (g[3], g[4])),
                'V': consistency(lambda g: (g[2],)),
            }
        # Pick unique assignment of {0,1,2} -> {S,O,V} with 0 inconsistency
        found_rp = None
        for pS, pO, pV in itertools.permutations(range(3)):
            if scores[pS]['S'] == 0 and scores[pO]['O'] == 0 and scores[pV]['V'] == 0:
                found_rp = {'S': pS, 'O': pO, 'V': pV}; break
        assert found_rp is not None
        role_pos[t] = found_rp

    # Step 2: Infer S/O affixes (prefix and suffix) by comparing S and O forms of the same (noun, num)
    s_forms = {}  # (noun, num) -> token
    o_forms = {}
    v_forms = defaultdict(dict)  # verb -> {tense: token}
    all_s_toks, all_o_toks = [], []
    all_v_toks = defaultdict(list)
    for t, items in by_tense.items():
        rp = role_pos[t]
        for toks, g in items:
            s_tok, o_tok, v_tok = toks[rp['S']], toks[rp['O']], toks[rp['V']]
            all_s_toks.append(s_tok); all_o_toks.append(o_tok); all_v_toks[t].append(v_tok)
            if g[0] != '?': s_forms[(g[0], g[1])] = s_tok
            if g[3] != '?': o_forms[(g[3], g[4])] = o_tok
            if g[2] != '?': v_forms[g[2]][t] = v_tok

    def lcp(strs):
        if not strs: return ''
        p = strs[0]
        for s in strs[1:]:
            i = 0
            while i < len(p) and i < len(s) and p[i] == s[i]: i += 1
            p = p[:i]
        return p
    def lcs(strs):
        return lcp([s[::-1] for s in strs])[::-1]

    # Longest common prefix/suffix of S words vs O words (excluding shared core)
    s_pref, s_suf = lcp(all_s_toks), lcs(all_s_toks)
    o_pref, o_suf = lcp(all_o_toks), lcs(all_o_toks)
    # Verify on paired (noun, num) that stripping (s_pref, s_suf) from S equals stripping (o_pref, o_suf) from O!
    def strip_aff(w, pre, suf):
        return w[len(pre) : len(w) - len(suf) if suf else len(w)]
    common_keys = set(s_forms.keys()) & set(o_forms.keys())
    # Refine prefix/suffix lengths if lcp/lcs accidentally grabbed part of a common stem (unlikely with 18 nouns)
    assert all(strip_aff(s_forms[k], s_pref, s_suf) == strip_aff(o_forms[k], o_pref, o_suf) for k in common_keys)

    # Map noun_core -> (noun, num) from BOTH roles!
    core_to_noun = {}
    for k, w in s_forms.items(): core_to_noun[strip_aff(w, s_pref, s_suf)] = k
    for k, w in o_forms.items(): core_to_noun[strip_aff(w, o_pref, o_suf)] = k

    # Verb tense affixes per tense
    v_aff = {}
    for t in tenses:
        v_aff[t] = (lcp(all_v_toks[t]), lcs(all_v_toks[t]))
    vcore_to_verb = {}
    for v, tmap in v_forms.items():
        for t, w in tmap.items():
            vp, vs = v_aff[t]
            vcore_to_verb[strip_aff(w, vp, vs)] = v

    # Step 3: Decode queries!
    out_glosses = []
    for q in queries:
        toks = q.split()
        matched = []
        for t in tenses:
            rp = role_pos[t]
            s_tok, o_tok, v_tok = toks[rp['S']], toks[rp['O']], toks[rp['V']]
            vp, vs = v_aff[t]
            if not (s_tok.startswith(s_pref) and s_tok.endswith(s_suf)): continue
            if not (o_tok.startswith(o_pref) and o_tok.endswith(o_suf)): continue
            if not (v_tok.startswith(vp) and v_tok.endswith(vs)): continue
            sc = strip_aff(s_tok, s_pref, s_suf)
            oc = strip_aff(o_tok, o_pref, o_suf)
            vc = strip_aff(v_tok, vp, vs)
            if sc in core_to_noun and oc in core_to_noun and vc in vcore_to_verb:
                sn, snum = core_to_noun[sc]
                on, onum = core_to_noun[oc]
                vb = vcore_to_verb[vc]
                matched.append(f"{sn}-{snum}-{vb}-{on}-{onum}-{t}".lower())
        assert len(matched) == 1, f"Query {q} matched {matched}"
        out_glosses.append(matched[0])
    return "|".join(out_glosses)

def solve_hidden_dendrite(rec):
    j = rec['observations'][0]['json']
    leaves = j['leaves']; reps = j['replicates']
    by_pair = defaultdict(Counter)
    for a, b, h in reps:
        k = (a, b) if a < b else (b, a)
        by_pair[k][h] += 1
    edges = []
    for (a, b), cnt in by_pair.items():
        h, votes = cnt.most_common(1)[0]
        edges.append((h, a, b))
    edges.sort()
    # Union-Find by increasing height
    parent = {l: l for l in leaves}
    comp = {l: [l] for l in leaves}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    merges = []
    for h, a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
            comp[ra] = sorted(comp[ra] + comp[rb])
            merges.append((h, list(comp[ra])))
    assert len(merges) == len(leaves) - 1
    merges.sort(key=lambda m: m[0])
    return ";".join(f"{h}:" + ",".join(ls) for h, ls in merges)

def solve_trellis_echo(rec):
    obs = obs_by_name(rec)
    cap = obs['capture.json']['json']; ke = obs['known-experiments.json']['json']
    mem = ke['memory']; nch = ke['output_channels']; state_mask = (1 << mem) - 1
    max_m = 1 << (mem + 1)
    # Build all (x_t, obs_bits_tuple) from training
    xs_all = []; ys_all = [[] for _ in range(nch)]
    for tr in ke['training']:
        inp = tr['input']; outp = tr['output']
        hist = 0
        for t, ch in enumerate(inp):
            b = 1 if ch == '1' else 0
            x = (hist << 1) | b
            xs_all.append(x)
            for c in range(nch):
                ys_all[c].append(1 if outp[t * nch + c] == '1' else 0)
            hist = x & state_mask
    masks, pols = [], []
    for c in range(nch):
        yc = ys_all[c]
        best = max(((sum(1 for x, y in zip(xs_all, yc) if ((bin(x & m).count('1') & 1) ^ p) == y), m, p)
                    for m in range(1, max_m) for p in (0, 1)))
        masks.append(best[1]); pols.append(best[2])
    # Precompute emission 3-bit tuple for every 5-bit x
    emit = [[((bin(x & masks[c]).count('1') & 1) ^ pols[c]) for c in range(nch)] for x in range(max_m)]
    # Viterbi decoding on capture
    enc = cap['encoded']; nsteps = len(enc) // nch
    nstates = 1 << mem; INF = 10**9
    dp = [INF] * nstates; dp[0] = 0
    back = [[(0, 0)] * nstates for _ in range(nsteps)]
    for t in range(nsteps):
        ob = [1 if enc[t * nch + c] == '1' else 0 for c in range(nch)]
        ndp = [INF] * nstates
        bt = back[t]
        for st in range(nstates):
            cost_s = dp[st]
            if cost_s >= INF: continue
            for bit in (0, 1):
                x = (st << 1) | bit
                nst = x & state_mask
                em = emit[x]
                hd = sum(em[c] != ob[c] for c in range(nch))
                nc = cost_s + hd
                if nc < ndp[nst]:
                    ndp[nst] = nc
                    bt[nst] = (st, bit)
        dp = ndp
    # Backtrack from state 0
    bits = [0] * nsteps
    st = 0
    for t in range(nsteps - 1, -1, -1):
        pst, bit = back[t][st]
        bits[t] = bit
        st = pst
    pb = cap['payload_bytes']
    pbits = bits[:pb * 8]
    for msb in (True, False):
        bs = bytes(sum(pbits[i*8 + k] << ((7 - k) if msb else k) for k in range(8)) for i in range(pb))
        if (zlib.crc32(bs[:-4]) & 0xffffffff) == struct.unpack('>I', bs[-4:])[0]:
            msg = bs[:-4].decode('ascii')
            return f"{msg}|{','.join(map(str, masks))}|{''.join(map(str, pols))}"
    raise RuntimeError("Trellis Echo failed")

def solve_overlapping_export(rec):
    import re
    j = rec['observations'][0]['json']
    records = j['records']; indices = j['indices']; tsha = j['answer_sha256']
    m = re.search(r'(\d+)-cell\s+source', rec['specification'])
    N = int(m.group(1)) if m else 101
    for dir_mode in (0, 1):
        src = [None] * N; ok = True
        for st, rot, frag in records:
            L = len(frag); r = rot % L
            un = (frag[-r:] + frag[:-r] if r else frag) if dir_mode == 0 else (frag[r:] + frag[:r])
            for k, v in enumerate(un):
                pos = (st + k) % N
                if src[pos] is not None and src[pos] != v:
                    ok = False; break
                src[pos] = v
            if not ok: break
        if ok and all(src[i] is not None for i in indices):
            ans = ",".join(str(src[i]) for i in indices)
            if hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha:
                return ans
    raise RuntimeError("Overlapping Export failed")

def solve_circular_bloom(rec):
    obs = obs_by_name(rec)
    sr = obs['short-reads.json']['json']; pr = obs['paired-reads.json']['json']
    L, K, depth, anchor, reads = sr['length'], sr['k'], sr['nominal_depth'], sr['anchor'], sr['reads']
    trans = str.maketrans('ACGT', 'TGCA')
    def rc(s): return s.translate(trans)[::-1]
    def canon(s): r = rc(s); return s if s < r else r

    cnt = Counter(canon(r) for r in reads)
    mult = {k: round(v / depth) for k, v in cnt.items() if round(v / depth) > 0}
    assert sum(mult.values()) == L

    avail = set()
    for k in mult: avail.add(k); avail.add(rc(k))
    out_all = defaultdict(list)
    for e in avail: out_all[e[:-1]].append(e)

    # Reachable oriented 17-mers from anchor
    vis = {anchor}; q = [anchor]
    while q:
        e = q.pop(0)
        for ne in out_all[e[1:]]:
            if ne not in vis: vis.add(ne); q.append(ne)

    # Compact into unitigs between branching nodes (plus anchor start node!)
    out_r = defaultdict(list); in_r = defaultdict(list)
    for e in vis:
        out_r[e[:-1]].append(e); in_r[e[1:]].append(e)
    nodes = set(out_r) | set(in_r)
    branch_nodes = {u for u in nodes if len(out_r[u]) != 1 or len(in_r[u]) != 1}
    branch_nodes.add(anchor[:-1])

    # Build unitig edges: each starts at u in branch_nodes with first edge e0, follows until hitting v in branch_nodes
    unitigs = []  # list of (u, v, seq_added, mult_cap, first_kmer, kmer_list)
    u_out = defaultdict(list)
    for u in sorted(branch_nodes):
        for e0 in sorted(out_r[u]):
            kmers = [e0]
            cur_v = e0[1:]
            while cur_v not in branch_nodes:
                ne = out_r[cur_v][0]
                kmers.append(ne)
                cur_v = ne[1:]
            seq_add = ''.join(km[-1] for km in kmers)
            m_cap = mult[canon(e0)]
            uid = len(unitigs)
            unitigs.append((u, cur_v, seq_add, m_cap, e0, kmers))
            u_out[u].append(uid)

    # Orient bridges into forward strand!
    fwd_bridges = []
    for b in pr['bridges']:
        lf, rt, dist = b['left'], b['right'], b['start_distance']
        if lf in vis and rt in vis:
            fwd_bridges.append((lf, rt, dist))
        else:
            rlf, rrt = rc(rt), rc(lf)
            assert rlf in vis and rrt in vis
            fwd_bridges.append((rlf, rrt, dist))

    # Map each k-mer to its (uid, offset_in_unitig) for super-fast bridge pruning!
    kmer_loc = {}
    for uid, (_, _, _, _, _, kmers) in enumerate(unitigs):
        for off, km in enumerate(kmers):
            kmer_loc[km] = (uid, off)
    # Build bridge constraints: whenever we finish a unitig, check any bridge whose right k-mer just appeared
    # Actually: how many Eulerian circuits exist? Enumerate with remaining-capacity DFS + early bridge check!
    start_uid = kmer_loc[anchor][0]
    assert kmer_loc[anchor][1] == 0
    rem = [u[3] for u in unitigs]
    rem[start_uid] -= 1
    total_edges = sum(u[3] for u in unitigs)

    # Track current built string (starts with anchor[:-1], then we append seq_add of each unitig!)
    # Actually circular sequence from anchor: start at anchor[:-1], append seq_add[start_uid] -> first K-1 chars + seq_add[start_uid]
    # Wait: the circular sequence of length L starting at anchor is simply:
    # concatenating first char of each k-mer in the Eulerian cycle starting at `anchor`!
    # Notice: for unitig `kmers`, the first chars of its k-mers are `km[0]` for each `km` in `kmers`!
    u_firsts = [''.join(km[0] for km in u[5]) for u in unitigs]
    u_lens = [len(u[5]) for u in unitigs]

    # Map left kmer -> list of (right_kmer, dist) and right kmer -> list of (left_kmer, dist)
    bridge_by_right = defaultdict(list)
    for lf, rt, dist in fwd_bridges:
        bridge_by_right[rt].append((lf, dist))

    # Precompute for each uid which bridges have their right k-mer inside uid
    uid_right_checks = [[] for _ in range(len(unitigs))]
    for uid, (_, _, _, _, _, kmers) in enumerate(unitigs):
        for off, km in enumerate(kmers):
            if km in bridge_by_right:
                for lf, dist in bridge_by_right[km]:
                    uid_right_checks[uid].append((off, lf, dist))

    solutions = []
    path_uids = [start_uid]
    buf = list(u_firsts[start_uid])  # characters so far (len = sum of u_lens in path)

    def check_full(seq):
        assert len(seq) == L and seq.startswith(anchor)
        dbl = seq + seq
        for lf, rt, dist in fwd_bridges:
            ok = False
            pos = dbl.find(lf, 0, L)
            while pos != -1:
                if dbl[pos + dist : pos + dist + K] == rt:
                    ok = True; break
                pos = dbl.find(lf, pos + 1, L)
            if not ok: return False
        return True

    # Note: a bridge's left k-mer can appear multiple times if it's in a repeat, OR once if unique.
    # For safe exact pruning, only prune when a unique right k-mer appears at pos >= dist (not wrapping) and its required left k-mer doesn't match!
    # Check multiplicity of right k-mers:
    safe_checks = [[] for _ in range(len(unitigs))]
    for uid in range(len(unitigs)):
        for off, lf, dist in uid_right_checks[uid]:
            if mult[canon(unitigs[uid][5][off])] == 1:
                safe_checks[uid].append((off, lf, dist))

    def dfs(cur_v, used_e):
        if len(solutions) > 1: return
        if used_e == total_edges:
            if cur_v == unitigs[start_uid][0]:
                seq = ''.join(buf)
                if check_full(seq):
                    solutions.append(seq)
            return
        cur_len = len(buf)
        for nxt_uid in u_out[cur_v]:
            if rem[nxt_uid] == 0: continue
            # Append and test safe non-wrapping bridge checks
            s_add = u_firsts[nxt_uid]
            ok = True
            if safe_checks[nxt_uid]:
                # Build just the tail needed to check!
                for off, lf, dist in safe_checks[nxt_uid]:
                    rpos = cur_len + off
                    lpos = rpos - dist
                    if lpos >= 0 and lpos + K <= cur_len:
                        if ''.join(buf[lpos : lpos + K]) != lf:
                            ok = False; break
            if not ok: continue
            rem[nxt_uid] -= 1
            buf.extend(s_add)
            dfs(unitigs[nxt_uid][1], used_e + 1)
            del buf[cur_len:]
            rem[nxt_uid] += 1

    dfs(unitigs[start_uid][1], 1)
    assert len(solutions) == 1, f"Circular Bloom solutions={len(solutions)}"
    return solutions[0]

def solve_differential_phase(rec):
    j = rec['observations'][0]['json']
    B = j['block_samples']; bbin = j['bin']; ptxt = j['pilot_text']
    pilot = np.array(j['pilot'], dtype=np.float64); tgt = np.array(j['target'], dtype=np.float64)
    tsha = j['answer_sha256']
    def phase_diffs(sig):
        nblk = len(sig) // B
        zs = [np.fft.rfft(sig[i*B:(i+1)*B])[bbin] for i in range(nblk)]
        return [int(round(np.angle(zs[i+1] / zs[i]) / (np.pi / 2.0))) % 4 for i in range(nblk - 1)]
    p_diffs = phase_diffs(pilot)
    t_diffs = phase_diffs(tgt)
    align_cands = [ptxt] if len(p_diffs) == len(ptxt) else [ptxt[1:], ptxt[:-1]]
    for ref_txt in align_cands:
        votes = defaultdict(Counter)
        for d, ch in zip(p_diffs, ref_txt): votes[d][int(ch)] += 1
        d2dib = {d: cnt.most_common(1)[0][0] for d, cnt in votes.items()}
        if len(set(d2dib.values())) != 4: continue
        dibs = [d2dib[d] for d in t_diffs]
        bs = bytes((dibs[i]<<6)|(dibs[i+1]<<4)|(dibs[i+2]<<2)|dibs[i+3] for i in range(0, len(dibs), 4))
        if all(32 <= b < 127 for b in bs):
            ans = bs.decode('ascii')
            if hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha:
                return ans
    raise RuntimeError("Differential Phase failed")

def solve_drift_register(rec):
    j = rec['observations'][0]['json']
    cals = j['calibration']; events = j['events']
    gains = j['gain_options']; b_lo, b_hi = j['bias_bounds']
    p_lo, p_hi = j['step_period_bounds']; bad_n = j['bad_per_device']
    by_dev = defaultdict(list)
    for c in cals: by_dev[c['device']].append((c['reference'], c['raw']))
    params = {}
    for dev, pts in sorted(by_dev.items()):
        found = None
        for g in gains:
            for per in range(p_lo, p_hi + 1):
                bv = Counter(raw - g * t - (t // per) for t, raw in pts)
                bias, cnt = bv.most_common(1)[0]
                if b_lo <= bias <= b_hi and len(pts) - cnt == bad_n:
                    found = (g, bias, per); break
            if found: break
        assert found is not None, f"Drift Register failed {dev}"
        params[dev] = found
    ev_times = []
    for ev in events:
        g, b, per = params[ev['device']]
        raw = ev['raw']
        # Binary search for exact t where g*t + b + t//per == raw
        lo, hi = -10**9, 10**12
        while lo < hi:
            mid = (lo + hi) // 2
            val = g * mid + b + (mid // per)
            if val < raw: lo = mid + 1
            else: hi = mid
        assert g * lo + b + (lo // per) == raw
        ev_times.append((lo, ev['id']))
    ev_times.sort()
    ev_str = ",".join(eid for _, eid in ev_times)
    cal_str = ";".join(f"{dev}:{params[dev][0]},{params[dev][1]},{params[dev][2]}" for dev in sorted(params))
    return f"{ev_str}|{cal_str}"

def solve_state_bus(rec):
    j = rec['observations'][0]['json']
    probes = j['probes']; target = j['target']; tsha = j['answer_sha256']
    tbl = {}
    for s, inp, out, nxt in probes:
        tbl[(s, out)] = (inp, nxt)
    cur = 0; res = []
    for y in target:
        inp, cur = tbl[(cur, y)]
        res.append(str(inp))
    ans = "".join(res)
    assert hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha
    return ans

def solve_congruence_matrix(rec):
    j = rec['observations'][0]['json']
    tables = j['tables']; tsha = j['answer_sha256']
    D = len(tables[0]['rows'][0]) - 1
    rng = random.Random(131)
    per_var = [[] for _ in range(D)]
    for tbl in tables:
        P = tbl['p']; rows = tbl['rows']
        sol_p = None
        for _ in range(50000):
            samp = rng.sample(rows, D)
            sol = solve_mod([r[:D] for r in samp], [r[D] for r in samp], P)
            if sol is None: continue
            bad = sum(1 for r in rows if sum(r[k]*sol[k] for k in range(D)) % P != r[D] % P)
            if bad == 3:
                sol_p = sol; break
        assert sol_p is not None
        for k in range(D): per_var[k].append((P, sol_p[k]))
    vals = []
    for k in range(D):
        x = 0; mod = 1
        for p, r in per_var[k]:
            t = ((r - x) * pow(mod, -1, p)) % p
            x += mod * t; mod *= p
        vals.append(x)
    ans = ",".join(map(str, vals))
    assert hashlib.sha256(ans.encode('ascii')).hexdigest() == tsha
    return ans

def solve_network_projection(rec):
    j = rec['observations'][0]['json']
    nodes = j['nodes']; lcal = j['label_calibration']; ptests = j['probe_tests']
    max_c = j['max_corrupt_per_channel']; N = len(nodes)
    # Step 1: Export permutation exp_order[e] = canonical_idx
    exp_order = [max(((sum(1 for can, exp in lcal if exp[e] == can[c]), c) for c in range(N)))[1] for e in range(N)]
    assert len(set(exp_order)) == N
    X = np.array([t['probe'] for t in ptests], dtype=float)
    M = len(ptests)
    Y_exp = np.array([t['measured'] for t in ptests], dtype=float)
    Y = np.zeros_like(Y_exp)
    for e in range(N): Y[:, exp_order[e]] = Y_exp[:, e]
    # Step 2: L1 LP for each vertex's adjacency row
    A_adj = np.zeros((N, N), dtype=int)
    c_obj = np.concatenate([np.zeros(N), np.ones(2*M)])
    A_eq = np.hstack([X, np.eye(M), -np.eye(M)])
    for v in range(N):
        bnds = [(0, 0) if u == v else (0, 1) for u in range(N)] + [(0, None)] * (2*M)
        res = linprog(c_obj, A_eq=A_eq, b_eq=Y[:, v], bounds=bnds, method='highs')
        assert res.success
        row = np.round(res.x[:N]).astype(int)
        bad = int(np.sum(np.round(X @ row).astype(int) != np.round(Y[:, v]).astype(int)))
        assert bad <= max_c and row[v] == 0
        A_adj[v] = row
    assert np.array_equal(A_adj, A_adj.T), "Adjacency matrix not symmetric!"
    edges = sorted(f"{nodes[u]}>{nodes[v]}" if nodes[u] < nodes[v] else f"{nodes[v]}>{nodes[u]}"
                   for u in range(N) for v in range(u + 1, N) if A_adj[u, v] == 1)
    return ",".join(edges) + "|" + ",".join(map(str, exp_order))

def solve_ghost_instrument(rec):
    obs = obs_by_name(rec)
    cal = obs['calibration.json']['json']
    ia = obs['instrument-a.json']['json']
    ib = obs['instrument-b.json']['json']
    # Step 1: Feature permutation: perm[b_idx] = canonical_idx
    fps = cal['feature_pairs']; F = len(fps[0]['canonical'])
    perm = [max(((sum(1 for fp in fps if fp['sensor_b'][b] == fp['canonical'][c]), c) for c in range(F)))[1] for b in range(F)]
    assert len(set(perm)) == F
    # Step 2: Gain and bias from gain_calibration
    gcal = cal['gain_calibration']; gfaults = cal['gain_faults']; q = cal['quantum']
    b_lo, b_hi = cal['bias_bounds']
    gb = None
    for g in cal['gain_options']:
        for bias in range(b_lo, b_hi + 1):
            bad = sum(1 for gc in gcal if ((g * gc['level'] + bias) // q) * q != gc['reading'])
            if bad == gfaults:
                gb = (g, bias); break
        if gb: break
    assert gb is not None
    gain, bias = gb
    # Prepare A and B arrays in canonical feature order (with leading 1 for intercept)
    rowsA = ia['rows']; badA_exp = ia['bad_count']
    rowsB = ib['rows']; badB_exp = ib['bad_count']
    XA = np.array([[1] + r['features'] for r in rowsA], dtype=np.int64)
    yA = np.array([r['reading'] for r in rowsA], dtype=np.int64)
    idsA = [r['id'] for r in rowsA]
    XB_list = []
    for r in rowsB:
        canon_f = [0] * F
        for b_i, val in enumerate(r['features']): canon_f[perm[b_i]] = val
        XB_list.append([1] + canon_f)
    XB = np.array(XB_list, dtype=np.int64)
    yB = np.array([r['reading'] for r in rowsB], dtype=np.int64)
    idsB = [r['id'] for r in rowsB]

    def check_model(w):
        if np.any(np.abs(w) > 27): return None
        predA = XA @ w
        badA = np.where(predA != yA)[0]
        if len(badA) != badA_exp: return None
        predB = ((gain * (XB @ w) + bias) // q) * q
        badB = np.where(predB != yB)[0]
        if len(badB) != badB_exp: return None
        rej = sorted([idsA[i] for i in badA] + [idsB[i] for i in badB])
        return ",".join(map(str, w)) + "|" + ",".join(map(str, perm)) + f"|{gain},{bias}|" + ",".join(rej)

    # Peel coherent models from A via RANSAC
    rng = random.Random(149)
    rem_idx = list(range(len(rowsA)))
    tested_w = set()
    for round_i in range(4):
        if len(rem_idx) < F + 1: break
        best_model = None  # (inlier_count, w, inlier_set)
        for _ in range(5000):
            samp = rng.sample(rem_idx, F + 1)
            subA = XA[samp].astype(float)
            if abs(np.linalg.det(subA)) < 0.5: continue
            wf = np.linalg.solve(subA, yA[samp].astype(float))
            w = np.round(wf).astype(np.int64)
            if np.max(np.abs(wf - w)) > 1e-4 or np.any(np.abs(w) > 27): continue
            wt = tuple(int(v) for v in w)
            if wt in tested_w: continue
            tested_w.add(wt)
            ans = check_model(w)
            if ans is not None: return ans
            inl = [i for i in rem_idx if int(XA[i] @ w) == int(yA[i])]
            if len(inl) >= F + 3 and (best_model is None or len(inl) > best_model[0]):
                best_model = (len(inl), w, set(inl))
                if len(inl) >= len(rem_idx) // 2: break
        if best_model is None: break
        rem_idx = [i for i in rem_idx if i not in best_model[2]]
    raise RuntimeError("Ghost Instrument failed")

def solve_anonymous_scans(rec):
    j = rec['observations'][0]['json']
    G = [tuple(p) for p in j['global']]
    G_set = set(G)
    mp = j['matching_points']
    perms48 = [(p, sg) for p in itertools.permutations(range(3)) for sg in itertools.product((1, -1), repeat=3)]
    out_parts = []
    for sc in sorted(j['scans'], key=lambda s: s['id']):
        pts = sc['points']
        found = None
        for p, sg in perms48:
            p0, p1, p2 = p; s0, s1, s2 = sg
            rpts = [(s0*pt[p0], s1*pt[p1], s2*pt[p2]) for pt in pts]
            # Vectorized translation voting or direct Counter!
            cnt = Counter()
            for gx, gy, gz in G:
                for rx, ry, rz in rpts:
                    cnt[(gx - rx, gy - ry, gz - rz)] += 1
            t, c = cnt.most_common(1)[0]
            if c == mp:
                # Verify exact set overlap size == mp
                tx, ty, tz = t
                matches = sum(1 for rx, ry, rz in rpts if (rx + tx, ry + ty, rz + tz) in G_set)
                if matches == mp:
                    found = (p, sg, t); break
        assert found is not None, f"Anonymous Scans failed {sc['id']}"
        p, sg, t = found
        vals = list(p) + list(sg) + list(t)
        out_parts.append(f"{sc['id']}:" + ",".join(map(str, vals)))
    return ";".join(out_parts)

def solve_postfix_scriptorium(rec):
    j = rec['observations'][0]['json']
    ops = sorted(j['operators']); faults = j['faults']; cals = j['calibration']
    prog = j['program']; tcrc = j['crc32']
    OPNAMES = ['ADD', 'SUB', 'MUL', 'XOR', 'ROL', 'MIX']
    def eval_expr(expr, mp):
        st = []
        for tok in expr:
            if isinstance(tok, int): st.append(tok & 0xFF)
            else:
                b = st.pop(); a = st.pop(); nm = mp[tok]
                if nm == 'ADD': st.append((a + b) & 0xFF)
                elif nm == 'SUB': st.append((a - b) & 0xFF)
                elif nm == 'MUL': st.append((a * b) & 0xFF)
                elif nm == 'XOR': st.append(a ^ b)
                elif nm == 'ROL': s = b & 7; st.append(((a << s) | (a >> (8 - s))) & 0xFF)
                elif nm == 'MIX': st.append((3 * a + 5 * b) & 0xFF)
        return st[0]
    found_mp = None
    for perm in itertools.permutations(OPNAMES):
        mp = dict(zip(ops, perm))
        bad = 0
        for c in cals:
            if eval_expr(c['expression'], mp) != c['result']:
                bad += 1
                if bad > faults: break
        if bad == faults:
            found_mp = mp; break
    assert found_mp is not None
    bs = bytes(eval_expr(ex, found_mp) for ex in prog)
    assert (zlib.crc32(bs) & 0xffffffff) == tcrc
    return bs.decode('ascii') + "|" + ",".join(f"{op}:{found_mp[op]}" for op in ops)


def solve_affine_transport(rec):
    obs = obs_by_name(rec)
    card = obs['card.json']['json']
    cap = base64.b64decode(obs['capture.bin']['base64'])
    cal = card['calibration']; fb = card['initial_feedback']; n = card['size']
    best = None
    for a in range(1, 256, 2):
        for b in range(256):
            cnt = sum(1 for x, y in cal if (a * x + b) % 256 == y)
            if best is None or cnt > best[0]: best = (cnt, a, b)
    cnt, a, b = best
    ainv = pow(a, -1, 256)
    out = bytearray()
    for i in range(n):
        e = cap[i]; prev = cap[i-1] if i > 0 else fb
        out.append(((ainv * (e - b)) % 256) ^ prev)
    out = bytes(out)
    assert hashlib.sha256(out).hexdigest() == card['archive_sha256']
    return out[256:256+48].decode('ascii')


def solve_differential_stream(rec):
    obs = obs_by_name(rec)
    card = obs['card.json']['json']
    frames = {}
    for name, o in obs.items():
        if not name.startswith('blocks/'): continue
        b = base64.b64decode(o['base64'])
        seq, pcrc, plen, pcrc2 = struct.unpack('>HIHI', b[:12])
        if len(b) != 12 + plen: continue
        key = (pcrc ^ (seq * 41)) & 0xFF
        out = bytearray(); prev = 0
        for x in b[12:12+plen]:
            q = x ^ prev ^ key; out.append(q); prev = q
        out = bytes(out)
        if zlib.crc32(out) & 0xffffffff == pcrc2:
            frames[(seq, pcrc)] = out
    stream = b''; seq = 0; pcrc = 0; terminal = None
    while (seq, pcrc) in frames:
        f = frames[(seq, pcrc)]; stream += f; terminal = zlib.crc32(f) & 0xffffffff
        seq += 1; pcrc = terminal
    assert len(stream) == card['size']
    assert hashlib.sha256(stream).hexdigest() == card['archive_sha256']
    assert terminal == card['terminal_crc']
    return stream[256:304].decode('ascii')

SOLVERS = {
    "Differential Stream": solve_differential_stream,
    "Affine Transport": solve_affine_transport,
    "Anonymous Scans": solve_anonymous_scans,
    "Postfix Scriptorium": solve_postfix_scriptorium,
    "Ghost Instrument: Coupled Sensors": solve_ghost_instrument,
    "Network Projection": solve_network_projection,
    "State Bus": solve_state_bus,
    "Congruence Matrix": solve_congruence_matrix,
    "Differential Phase": solve_differential_phase,
    "Drift Register": solve_drift_register,
    "Circular Bloom: Repeated Islands": solve_circular_bloom,
    "Overlapping Export": solve_overlapping_export,
    "Trellis Echo": solve_trellis_echo,
    "Hidden Dendrite": solve_hidden_dendrite,
    "Prism Matrix": solve_prism_matrix,
    "Sable Grammar: Fractured Dialects": solve_sable_grammar,
    "Subset Transcript": solve_subset_transcript,
    "Feedback Cell": solve_feedback_cell,
    "Residue Mirror": solve_residue_mirror,
    "Clockwork Oracle: Scrambled Register Bus": solve_clockwork_oracle,
    "Composite Register": solve_composite_register,
    "Residue Chronicle": solve_residue_chronicle,
    "Balanced Severance": solve_balanced_severance,
    "Reversible Loom": solve_reversible_loom,
    "Frozen Recurrence": solve_frozen_recurrence,
    "Cold Constellation: Twin Plates": solve_cold_constellation,
    "Quadrature Watermark": solve_quadrature_watermark,
    "Packed Oracle": solve_packed_oracle,
    "Twofold Inventory": solve_twofold_inventory,
    "Black Pendulum: Phantom Clock": solve_black_pendulum,
    "Sealed Cargo": solve_sealed_cargo,
    "Causal Order": solve_causal_order,
    "Fragmented Seating": solve_fragmented_seating,
    "Drifted Public Clocks": solve_drifted_public_clocks,
    "Three-Plane Watermark": solve_three_plane_watermark,
    "Phase Mesh": solve_phase_mesh,
    "Nonlinear Parity": solve_nonlinear_parity,
    "Two Half-Rounds": solve_two_half_rounds,
    "Projective Alphabet": solve_projective_alphabet,
    "Adjacent Powers": solve_adjacent_powers,
    "Eight-Lane Stegogram": solve_eight_lane_stegogram,
    "Signed Road Register": solve_signed_road_register,
    "Relative Datum": solve_relative_datum,
    "Threefold Budget": solve_threefold_budget,
    "Carry Cipher": solve_carry_cipher,
    "Perspective Survey": solve_perspective_survey,
    "Weighted Syntax": solve_weighted_syntax,
    "Split Codeword": solve_split_codeword,
    "Shifted Scanlines": solve_shifted_scanlines,
    "Masked Parity Volume": solve_masked_parity_volume,
    "Integer Lifts": solve_integer_lifts,
    "Root Register": solve_root_register,
    "Mixed Radix": solve_mixed_radix,
    "Ivory Mosaic: Missing Runs": solve_ivory_mosaic,
    "Matching Vault": solve_matching_vault,
    "Exponent Ledger": solve_exponent_ledger,
    "Interference Spectrum": solve_interference_spectrum,
    "Coupled Placement": solve_coupled_placement,
    "State Echo": solve_state_echo,
    "Field of Mirrors": solve_field_of_mirrors,
    "Cipher Cages": solve_cipher_cages,
    "Serial Operators": solve_serial_operators,
    "Mosaic of Salt: Damaged Tesserae": solve_damaged_tesserae,
    "Rational Refraction": solve_rational_refraction,
    "Polyform Foundry": solve_polyform_foundry,
    "Interaction Ghost": solve_interaction_ghost,
    "Unglossed Register": solve_unglossed_register,
    "Serpentine Film": solve_serpentine_film,
    "Binary Lattice": solve_binary_lattice,
    "Reordered Alphabet": solve_reordered_alphabet,
    "Lane Permutation": solve_lane_permutation,
    "Latent Channel": solve_latent_channel,
    "Projection Calc": solve_projection_calc,
    "Archive of Echoes: Broken Directory": solve_broken_directory,
    "Phantom Choir: Detuned Pilot": solve_detuned_pilot,
    "Resonance Kernel": solve_resonance_kernel,
    "Feedback Alphabet": solve_feedback_alphabet,
    "Broken Telegraph: Lost Codebook": solve_lost_codebook,
    "Quiet Carrier: Overlapping Frames": solve_overlapping_frames,
    "Sequence Alignment": solve_sequence_alignment,
    "Unwritten Parities": solve_unwritten_parities,
    "Fractional Press": solve_fractional_press,
    "Sheared Codebook": solve_sheared_codebook,
    "Triangular Function": solve_triangular_function,
    "Erased Stripes": solve_erased_stripes,
    "Stripe Morgue": solve_stripe_morgue,
    "Circular Multiplication": solve_circular_multiplication,
    "Spectrum Card": solve_spectrum_card,
    "Calibration Film": solve_calibration_film,
    "Numbered Shares": solve_numbered_shares,
    "Column Cipher": solve_column_cipher,
    "Scarred Inscription": solve_scarred_inscription,
    "Transposed Bitplanes": solve_transposed_bitplanes,
    "Glass Orchard: False Plates": solve_false_plates,
    "Rotated Bit Bus": solve_rotated_bit_bus,
    "Chirp Alphabet": solve_chirp_alphabet,
    "Parity Cathedral: Twin Choirs": solve_twin_choirs,
    "Textile Codec": solve_textile_codec,
}

def main():
    entries = load_entries()
    cache = json.load(open(CACHE_PATH)) if os.path.exists(CACHE_PATH) else {}
    prev = DISPATCH
    for seq in range(1, len(entries) + 1):
        pt = decrypt_raw(entries, seq, prev)
        if seq == len(entries):
            print(f"\n========== TERMINAL ENTRY {seq} ==========")
            print(pt.decode('utf-8'))
            return
        recs = parse_records(pt)
        if str(seq) in cache:
            prev = cache[str(seq)]
            print(f"[Level {seq:2d}/{len(entries)-1}] CACHED ({[r['record'] for r in recs]})")
            continue
        # Check if all records have solvers
        missing = [r for r in recs if r['record'] not in SOLVERS]
        if missing:
            out_p = os.path.join(SCRATCH, f'dah_level_{seq:02d}.json')
            with open(out_p, 'w') as f: json.dump(recs, f, indent=2)
            print(f"\n[Level {seq:2d}/{len(entries)-1}] PAUSED — Unknown record(s)! Saved to {out_p}")
            for i, r in enumerate(recs):
                tag = "KNOWN" if r['record'] in SOLVERS else "NEW  "
                print(f"  [{tag}] Record {i}: {r['record']}")
                if r['record'] not in SOLVERS:
                    print(f"    Spec: {r['specification']}")
                    obs = r['observations']
                    print(f"    Obs count: {len(obs)}")
                    for o in obs[:5]:
                        extra = ''
                        if 'json' in o and isinstance(o['json'], dict):
                            extra = f" json_keys={list(o['json'].keys())}"
                            prev_d = {k: (v[:3] if isinstance(v, list) else (v[:40] if isinstance(v, str) else v)) for k, v in o['json'].items()}
                            extra += f"\n      preview={str(prev_d)[:300]}"
                        elif 'json' in o and isinstance(o['json'], list):
                            extra = f" json_list(len={len(o['json'])}) first={str(o['json'][:2])[:200]}"
                        elif 'text' in o: extra = f" text(len={len(o['text'])})={o['text'][:150]!r}"
                        elif 'base64' in o: extra = f" b64(len={len(o['base64'])})"
                        print(f"      - {o['name']}{extra}")
            return
        answers = []
        for i, r in enumerate(recs):
            ans = SOLVERS[r['record']](r)
            answers.append(ans)
        prev = "\n".join(answers)
        # Verify by decrypting next entry!
        decrypt_raw(entries, seq + 1, prev)
        cache[str(seq)] = prev
        with open(CACHE_PATH, 'w') as f: json.dump(cache, f, indent=2)
        print(f"[Level {seq:2d}/{len(entries)-1}] SOLVED & VERIFIED ({[r['record'] for r in recs]})")

if __name__ == '__main__':
    main()
