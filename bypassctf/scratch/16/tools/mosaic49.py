import sys, json, time
from collections import deque
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib
import mosaic8

def solve_search(mural, mc, verbose=True):
    TH = mc['threshold']; N = mc['size']; anchor = mc['anchor']
    tiles = mosaic8.load_tiles(mural); tids = sorted(tiles)
    OE = {}; darks = {}
    for t in tids:
        E0 = tiles[t]; darks[t] = [mosaic8.dark(e) for e in E0]
        OE[t] = [[E0[(s-k) % 4] for s in range(4)] for k in range(4)]
    states = [(t, k) for t in tids for k in range(4)]
    idx = {s: i for i, s in enumerate(states)}
    S = len(states)
    def dist(a, b): return sum(abs(a[i][ch]-b[21-i][ch]) for i in range(22) for ch in range(3))
    H = [0]*S; V = [0]*S
    for ai, (ta, ka) in enumerate(states):
        er = OE[ta][ka][1]; eb = OE[ta][ka][2]
        hm = 0; vm = 0
        for bi, (tb, kb) in enumerate(states):
            if ta == tb: continue
            if dist(er, OE[tb][kb][3]) <= TH: hm |= 1 << bi
            if dist(eb, OE[tb][kb][0]) <= TH: vm |= 1 << bi
        H[ai] = hm; V[ai] = vm
    corners = [t for t in tids if sum(darks[t]) == 2]
    border = [t for t in tids if sum(darks[t]) == 1]
    inner = [t for t in tids if sum(darks[t]) == 0]
    def outward_sides(r, c):
        o = []
        if r == 0: o.append(0)
        if c == N-1: o.append(1)
        if r == N-1: o.append(2)
        if c == 0: o.append(3)
        return o
    dom = [0]*(N*N)
    for r in range(N):
        for c in range(N):
            p = r*N+c; osides = outward_sides(r, c); m = 0
            if len(osides) == 2:
                for t in corners:
                    ds = [s for s in range(4) if darks[t][s]]
                    for k in range(4):
                        if set((s+k) % 4 for s in ds) == set(osides): m |= 1 << idx[(t, k)]
            elif len(osides) == 1:
                o = osides[0]
                for t in border:
                    d = [s for s in range(4) if darks[t][s]][0]
                    k = (o-d) % 4
                    m |= 1 << idx[(t, k)]
            else:
                for t in inner:
                    for k in range(4): m |= 1 << idx[(t, k)]
            dom[p] = m
    ad = [s for s in range(4) if darks[anchor][s]]
    ak = None
    for k in range(4):
        if set((s+k) % 4 for s in ad) == {3, 0}: ak = k
    dom[0] = 1 << idx[(anchor, ak)]
    if verbose: print('anchor k', ak)
    def neigh(p):
        r, c = divmod(p, N); out = []
        if c > 0: out.append(p-1)
        if c < N-1: out.append(p+1)
        if r > 0: out.append(p-N)
        if r < N-1: out.append(p+N)
        return out
    # AC-3 with domains list; propagate supports
    def ac3(dom):
        dq = deque()
        for p in range(N*N):
            for q in neigh(p): dq.append((p, q))
        while dq:
            p, q = dq.popleft()
            rp, cp = divmod(p, N); rq, cq = divmod(q, N)
            m = dom[p]; dm = dom[q]
            if m == 0: return False
            ok = 0
            mm = m
            if rq == rp and cq == cp+1:  # q right of p: need H[a] & dm
                while mm:
                    lb = mm & -mm; a = lb.bit_length()-1; mm ^= lb
                    if H[a] & dm: ok |= lb
            elif rq == rp and cq == cp-1:  # q left of p: need exists b in dm with H[b] bit a
                u = 0
                while mm:
                    lb = mm & -mm; b = lb.bit_length()-1; mm ^= lb
                    u |= H[b]
                ok = m & u
            elif rq == rp+1 and cq == cp:  # q below p: V[a] & dm
                while mm:
                    lb = mm & -mm; a = lb.bit_length()-1; mm ^= lb
                    if V[a] & dm: ok |= lb
            else:  # q above p
                u = 0
                while mm:
                    lb = mm & -mm; b = lb.bit_length()-1; mm ^= lb
                    u |= V[b]
                ok = m & u
            if ok != m:
                if ok == 0: return False
                dom[p] = ok
                for x in neigh(p):
                    if x != q: dq.append((x, p))
        return True
    ok = ac3(dom)
    if verbose:
        print('AC3', ok, 'domain sizes', [dom[p].bit_count() for p in range(N*N)])
    # tile all-different via used tiles in search
    sols = []
    def dfs(dom, usedtiles):
        if len(sols) >= 2: return
        # find unassigned cell with smallest domain >1
        bestp = None; bestsz = 99
        for p in range(N*N):
            sz = dom[p].bit_count()
            if sz > 1 and sz < bestsz: bestsz = sz; bestp = p
            if sz == 0: return
        if bestp is None:
            # all singletons -> solution
            assign = [(dom[p] & -dom[p]).bit_length()-1 for p in range(N*N)]
            sols.append([states[a] for a in assign])
            return
        p = bestp
        mm = dom[p]
        while mm:
            lb = mm & -mm; a = lb.bit_length()-1; mm ^= lb
            t, k = states[a]
            if t in usedtiles: continue
            d2 = list(dom)
            d2[p] = lb
            # remove same tile from other cells
            for q in range(N*N):
                if q != p:
                    # clear states of tile t
                    for kk in range(4):
                        d2[q] &= ~(1 << idx[(t, kk)])
            if ac3(d2):
                dfs(d2, usedtiles | {t})
            if len(sols) >= 2: return
    dfs(list(dom), {anchor} if False else set())
    return sols, states, idx

if __name__ == '__main__':
    byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
    state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
    cs = lib.parse(lib.decrypt(byseq, 49, '\n'.join(state['48']).encode(), b'PI'))
    mural = cs[1][1]; mc = json.loads(mural['mural-card.json'])
    t0 = time.time()
    sols, states, idx = solve_search(mural, mc, True)
    print('solutions', len(sols), 'time', round(time.time()-t0, 1))
    if sols:
        sol = sols[0]
        ans1 = ','.join(f"{t}:{k}" for t, k in sol)
        print('ans1:', ans1)
        json.dump({'ans1': ans1}, open('/home/thinh/ctf/bypassctf/scratch/16/tools/mosaic49.json', 'w'))
