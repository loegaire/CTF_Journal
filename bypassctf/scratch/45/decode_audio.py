#!/usr/bin/env python3
"""Challenge 45: Joel's Tuning Fork -- audio filter + symbol decode -> token."""
import struct, json, math, sys, os

WAV = os.path.join(os.path.dirname(__file__), '..', '..', 'artifacts', '45', 'Joels_Tuning_Fork.wav')

def load():
    d = open(os.path.abspath(WAV), 'rb').read()
    o = 12
    pcm = None; cfg = None
    while o + 8 <= len(d):
        cid = d[o:o+4]; sz = struct.unpack('<I', d[o+4:o+8])[0]
        if cid == b'data':
            pcm = struct.unpack('<%dh' % (sz // 2), d[o+8:o+8+sz])
        elif cid == b'qCFG':
            cfg = json.loads(d[o+8:o+8+sz])
        o += 8 + sz + (sz & 1)
    return pcm, cfg

def tmpl(mode, k, t):
    if mode == 'two-tone':
        return (math.sin(2*math.pi*(3+k//4)*t) + math.cos(2*math.pi*(8+k%4)*t)) / 2
    if mode == 'phase':
        return math.cos(2*math.pi*5*t + math.pi*k/8)
    if mode == 'chirp':
        return math.sin(2*math.pi*(2*t + (k+2)*t*t/2))
    if mode == 'position':
        return 1.0 if math.floor(16*t) == k else -0.15
    if mode == 'amplitude':
        return (k-7.5)/8*math.sin(2*math.pi*4*t)
    if mode == 'parallel':
        return sum((1 if (k >> j) & 1 else -1)*math.sin(2*math.pi*(j+2)*t) for j in range(4)) / 4
    raise ValueError(mode)

def classify_symbol(seg, mode, N):
    """seg: deconvolved source samples for one symbol, length N. Return (k, sse)."""
    best = None
    for k in range(16):
        sse = 0.0
        for i in range(N):
            p = 1200.0 * tmpl(mode, k, i / N)
            d = seg[i] - p
            sse += d*d
        if best is None or sse < best[1]:
            best = (k, sse)
    return best

def main():
    pcm, cfg = load()
    h = [pcm[t] / 100.0 for t in range(5)]
    print('h =', h)
    # bursts use the causal filter with delays 0..4 on source x; invert it.
    nibbles = []   # original k labels, in stream order (burst order)
    per_burst = []
    for b in cfg['bursts']:
        mode = b['mode']; s = b['frame_start']; L = b['frame_count']; N = b['symbol_samples']
        x = []
        for t in range(L):
            v = float(pcm[s+t])
            for dd in range(1, 5):
                if t - dd >= 0:
                    v -= h[dd] * x[t-dd]
            x.append(v / h[0])
        nsym = L // N
        assert nsym * N == L, (L, N)
        obs = []
        for i in range(nsym):
            seg = x[i*N:(i+1)*N]
            k, sse = classify_symbol(seg, mode, N)
            obs.append((k, sse))
        # affine mapping from known_prefix (original labels of first 3 symbols)
        kpref = b['known_prefix']
        sols = []
        for a in range(1, 16, 2):
            for bb in range(16):
                if all((a*obs[i][0] + bb) % 16 == kpref[i] for i in range(3)):
                    sols.append((a, bb))
        print('burst', b['burst'], mode, 'nsym', nsym, 'sols', sols,
              'max sse', round(max(s for _, s in obs), 2))
        assert len(sols) == 1, sols
        a, bb = sols[0]
        # mapping rule: original label k = (a * x + b) % 16, x = observed template index
        orig = [((a * obs[i][0] + bb) % 16) for i in range(nsym)]
        assert orig[:3] == kpref
        per_burst.append((b['burst'], obs, orig))
        nibbles.extend(orig)
        print('   observed x:', [o[0] for o in obs])
        print('   original k:', orig)
    # Form data bytes per burst: the first 3 nibbles are the known prefix (header);
    # the remaining 16 nibbles pair high-then-low into 8 bytes per burst.
    data = bytearray()
    for b, obs, orig in per_burst:
        body = orig[3:]
        assert len(body) % 2 == 0, (b, len(body))
        data += bytes((body[i] << 4) | body[i+1] for i in range(0, len(body), 2))
    token = bytes(data).hex()
    print('nibbles per burst', [len(x) for _, _, x in per_burst], 'data bytes', len(data))
    print('TOKEN =', token)
    return token, per_burst

if __name__ == '__main__':
    tok, _ = main()
    json.dump({'token': tok}, open(os.path.join(os.path.dirname(__file__), 'token.json'), 'w'))
