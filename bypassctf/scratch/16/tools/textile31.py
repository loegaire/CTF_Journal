import sys, json, struct, zlib
from collections import Counter
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

def load_seq31():
    byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
    state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
    return lib.parse(lib.decrypt(byseq, 31, '\n'.join(state['30']).encode(), b'PI'))

def init_table(cal):
    chars = cal['possible_characters']
    tab = [None]*len(chars)
    for w in cal['witnesses']:
        idx = w['index']; obs = w['observations']
        c = Counter(obs).most_common(1)[0][0]
        tab[idx] = c
    assert all(c is not None for c in tab) and len(set(tab)) == len(tab), "incomplete"
    return tab

def mtf_decode(rs, init):
    table = list(init); out = bytearray()
    if len(rs) % 2: return None
    for i in range(0, len(rs), 2):
        cnt, idx = rs[i], rs[i+1]
        if cnt == 0 or idx >= len(table): return None
        sym = table.pop(idx); table.insert(0, sym)
        out.extend([sym]*cnt)
    return bytes(out)

def bwt_inverse(L, primary):
    n = len(L)
    # standard inverse
    F = sorted(L)
    # LF mapping: for each row, LF[i] = rank of L[i] among L
    from collections import defaultdict
    occ = defaultdict(int)
    LF = [0]*n
    for i, c in enumerate(L):
        LF[i] = occ[c]
        occ[c] += 1
    starts = {}
    pos = 0
    for c in F:
        if c not in starts: starts[c] = pos
        pos += 1
    LF = [starts[L[i]] + LF[i] for i in range(n)]
    # LF[i] = row in F... standard: table row i is rotation; T[i] = L. Recover from primary:
    row = primary; out = bytearray()
    for _ in range(n):
        out.append(L[row]); row = LF[row]
    return bytes(out[::-1])

def decode_weave(v, init):
    if len(v) < 7: return None
    crc = struct.unpack('>I', v[:4])[0]; size = struct.unpack('>H', v[4:6])[0]; prev = v[6]
    rs = v[7:]
    L = mtf_decode(rs, init)
    if L is None or len(L) != size: return None
    # inverse with primary 0 gives a rotation; find rotation with dd|
    s = bwt_inverse(L, 0)
    cands = []
    for r in range(size):
        t = s[r:] + s[:r]
        if size == 69 and t[2:3] == b'|' and t[0:2].isdigit():
            return {'crc': crc, 'size': size, 'prev': prev, 'plain': t, 'ok': zlib.crc32(t) & 0xffffffff == crc}
    return None

if __name__ == '__main__':
    r0, r1 = load_seq31()
    files = r1[1]
    cal = json.loads(files['codec-calibration.json'])
    card = json.loads(files['archive-card.json'])
    init = init_table(cal)
    print('init table:', ''.join(chr(c) for c in init))
    weaves = sorted(k for k in files if k.startswith('weaves/'))
    good = {}
    for k in weaves:
        d = decode_weave(files[k], init)
        if d is None:
            print(k, 'DECODE_FAIL')
        elif d['ok']:
            print(k, 'OK crc', d['crc'], 'prev', d['prev'], d['plain'])
            good[k] = d
        else:
            print(k, 'crc', d['crc'], 'prev', d['prev'], 'ROT_BAD', d['plain'])
    print('good count', len(good))
