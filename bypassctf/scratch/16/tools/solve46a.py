import sys, json, itertools, random
from collections import Counter, defaultdict
from fractions import Fraction
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 46, '\n'.join(state['45']).encode(), b'PI'))
rc = json.loads(cs[0][1]['relative-control.json']); br = json.loads(cs[0][1]['beacon-ranges.json'])
ties = rc['ties']; scales = rc['scales']; gpp = rc['genuine_per_pair']
# signed permutation matrices on 3 coords: out[i] = sgn[i]*p[perm[i]]
mats = []
for perm in itertools.permutations(range(3)):
    for sg in itertools.product((1, -1), repeat=3):
        mats.append((perm, sg))

def apply(M, p):
    perm, sg = M
    return (sg[0]*p[perm[0]], sg[1]*p[perm[1]], sg[2]*p[perm[2]])

bypair = defaultdict(list)
for t in ties: bypair[(t['a'], t['b'])].append(t)

def solve_pair(ts):
    out = []
    for (perm, sg) in mats:
        for s in scales:
            def M(p, perm=perm, sg=sg, s=s): return (s*sg[0]*p[perm[0]], s*sg[1]*p[perm[1]], s*sg[2]*p[perm[2]])
            offs = Counter()
            for t in ts:
                m = M(t['a_local'])
                off = (t['b_local'][0]-m[0], t['b_local'][1]-m[1], t['b_local'][2]-m[2])
                offs[off] += 1
            for off, c in offs.items():
                if c == gpp:
                    out.append(((perm, sg, s), off))
    return out

pair_tf = {}
for pair, ts in bypair.items():
    sols = solve_pair(ts)
    print('pair', pair, 'solutions', len(sols), sols[:3])
    pair_tf[pair] = sols
