import sys, json, zlib, struct as st, itertools
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/31/tools')
import lib
from collections import Counter, defaultdict

BASE = '/home/thinh/ctf/bypassctf/scratch/31'

def get_files():
    byseq = lib.load(BASE + '/data/archive.bin')
    state = json.load(open(BASE + '/state.json'))
    prev = '\n'.join(state['5']).encode()
    cs = lib.parse(lib.decrypt(byseq, 6, prev, b'BA'))
    cc = json.loads(cs[1][1]['codec-calibration.json'])
    maj = {}
    for x in cc['witnesses']:
        maj[x['index']] = Counter(x['observations']).most_common(1)[0][0]
    init = [maj[i] for i in range(95)]
    files = {k: v for k, v in cs[1][1].items() if k.startswith('weaves/')}
    card = json.loads(cs[1][1]['archive-card.json'])
    return init, files, card

CLUSTERS = [
    ['weaves/000.dat','weaves/007.dat','weaves/013.dat','weaves/021.dat','weaves/022.dat','weaves/024.dat','weaves/038.dat'],
    ['weaves/001.dat','weaves/004.dat','weaves/005.dat','weaves/045.dat'],
    ['weaves/002.dat','weaves/006.dat','weaves/010.dat','weaves/014.dat','weaves/017.dat','weaves/026.dat','weaves/035.dat','weaves/036.dat','weaves/042.dat','weaves/043.dat','weaves/046.dat','weaves/049.dat','weaves/050.dat','weaves/053.dat','weaves/054.dat'],
    ['weaves/003.dat','weaves/012.dat','weaves/034.dat','weaves/040.dat','weaves/048.dat'],
    ['weaves/008.dat','weaves/023.dat','weaves/025.dat','weaves/039.dat','weaves/047.dat','weaves/052.dat'],
    ['weaves/009.dat','weaves/027.dat','weaves/051.dat'],
    ['weaves/011.dat','weaves/031.dat','weaves/032.dat','weaves/033.dat'],
    ['weaves/015.dat','weaves/020.dat','weaves/055.dat'],
    ['weaves/016.dat'],
    ['weaves/018.dat'],
    ['weaves/019.dat'],
    ['weaves/028.dat'],
    ['weaves/029.dat'],
    ['weaves/030.dat'],
    ['weaves/037.dat'],
    ['weaves/041.dat','weaves/044.dat'],
]

def mtf_decode(run, init):
    T = list(init); out = bytearray()
    if len(run) % 2: return None
    for i in range(0, len(run), 2):
        cnt = run[i]; idx = run[i+1]
        if cnt == 0 or idx >= 95: return None
        ch = T[idx]; out.extend(bytes([ch]) * cnt); del T[idx]; T.insert(0, ch)
    return bytes(out)

def decode_L(L):
    n = len(L); F = sorted(L); Fpos = defaultdict(list)
    for j, ch in enumerate(F): Fpos[ch].append(j)
    cnt = defaultdict(int); lf = [0] * n
    for i, ch in enumerate(L): lf[i] = Fpos[ch][cnt[ch]]; cnt[ch] += 1
    seen = [False] * n; ncy = 0
    for i in range(n):
        if not seen[i]:
            ncy += 1; j = i
            while not seen[j]: seen[j] = True; j = lf[j]
    if ncy != 1: return None, 'cycles%d' % ncy
    for p in range(n):
        out = bytearray(n); row = p
        for i in range(n-1, -1, -1): out[i] = L[row]; row = lf[row]
        s = bytes(out)
        if s[2:3] == b'|' and 48 <= s[0] <= 57 and 48 <= s[1] <= 57:
            return s, 'struct'
    return None, 'nostruct'

def try_raw(raw, init):
    if len(raw) < 7: return None, 'short'
    crc, size, parent = st.unpack('>IHB', raw[:7])
    L = mtf_decode(raw[7:], init)
    if L is None: return None, 'mtf'
    if len(L) != size: return None, 'len%d' % len(L)
    s, note = decode_L(L)
    if s is None: return None, note
    return (s, zlib.crc32(s) & 0xffffffff, crc, parent), 'ok'

def main():
    init, files, card = get_files()
    print("card", card)
    for ci, cl in enumerate(CLUSTERS):
        raws = [files[n] for n in cl]
        lens = Counter(len(r) for r in raws)
        print("=== cluster %d n=%d lens=%s first=%s" % (ci, len(cl), dict(lens), cl[0]))
        if len(lens) != 1:
            # check whether a single file decodes
            for n, r in zip(cl, raws):
                res, note = try_raw(r, init)
                print("   ", n, "decode:", note, res[:3] if res else None)
            continue
        # majority vote
        Lr = len(raws[0])
        cons = bytearray(); ties = []
        for i in range(Lr):
            c = Counter(r[i] for r in raws).most_common()
            cons.append(c[0][0])
            if len(c) > 1 and c[1][1] == c[0][1]: ties.append(i)
        cons = bytes(cons)
        res, note = try_raw(cons, init)
        print("   majority ties:", len(ties), "decode:", note, (res[0][:20], res[1], res[2], res[3]) if res else None)
        if res is None and ties:
            print("   tie positions:", ties)

if __name__ == '__main__':
    main()
