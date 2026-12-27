import sys, json, itertools
from collections import Counter
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

def codewords():
    cw = []
    for n in range(16):
        d1 = (n >> 3) & 1; d2 = (n >> 2) & 1; d3 = (n >> 1) & 1; d4 = n & 1
        p1 = d1 ^ d2 ^ d4; p2 = d1 ^ d3 ^ d4; p4 = d2 ^ d3 ^ d4
        cw.append([p1, p2, d1, p4, d2, d3, d4])
    return cw
CW = codewords()

def fit(training):
    # find perm p (exported j -> canonical index), pol
    best = None
    for p in itertools.permutations(range(7)):
        pol = []
        for j in range(7):
            cnt = Counter(obs[j] ^ CW[nib][p[j]] for nib, obs in training)
            pol.append(cnt.most_common(1)[0][0])
        score = 0
        for nib, obs in training:
            dist = sum(obs[j] != (CW[nib][p[j]] ^ pol[j]) for j in range(7))
            if dist <= 1: score += 1
        if best is None or score > best[0]:
            best = (score, p, tuple(pol))
    return best

if __name__ == '__main__':
    # validate on seq18
    byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
    state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
    cs18 = lib.parse(lib.decrypt(byseq, 18, '\n'.join(state['17']).encode(), b'PI'))
    cal18 = json.loads(cs18[1][1]['codebook-calibration.json'])
    tr18 = cal18['training']
    s, p, pol = fit(tr18)
    print('seq18 fit score', s, '/', len(tr18), 'p', p, 'pol', ''.join(map(str, pol)))
    print('seq18 expected p [5,2,4,1,0,3,6] pol 0111000')
