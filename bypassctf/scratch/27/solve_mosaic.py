import json, base64, sys, time
sys.setrecursionlimit(10000)

REC = json.load(open('/home/thinh/ctf/bypassctf/scratch/27/rec1.json'))
c = REC['cases'][1]
obs = c['observations']
card = [o['json'] for o in obs if o['name'] == 'mural-card.json'][0]
TH = card['threshold']
ANCHOR = card['anchor']
SIZE = card['size']

tiles = {}
for o in obs:
    if o['name'].endswith('.ppm'):
        tid = o['name'].split('/')[-1][:-4]
        raw = base64.b64decode(o['base64'])
        idx = 0; toks = []
        while len(toks) < 4:
            while raw[idx:idx+1].isspace():
                idx += 1
            s = idx
            while not raw[idx:idx+1].isspace():
                idx += 1
            toks.append(raw[s:idx])
        idx += 1
        tiles[tid] = raw[idx:]
TIDS = sorted(tiles)
N = 24


def rot_cw(px):
    out = bytearray(N*N*3)
    for r in range(N):
        for cc in range(N):
            nr, nc = cc, N-1-r
            out[(nr*N+nc)*3:(nr*N+nc)*3+3] = px[(r*N+cc)*3:(r*N+cc)*3+3]
    return bytes(out)


def rot(px, k):
    for _ in range(k):
        px = rot_cw(px)
    return px


def edges(px):
    get = lambda r, c: px[(r*N+c)*3:(r*N+c)*3+3]
    return (b''.join(get(0, cc) for cc in range(1, 23)),      # top   L->R
            b''.join(get(r, N-1) for r in range(1, 23)),       # right T->B
            b''.join(get(N-1, cc) for cc in range(22, 0, -1)), # bottom R->L
            b''.join(get(r, 0) for r in range(22, 0, -1)))     # left  B->T


def is_dark(seq):
    return all(v <= 6 for v in seq)


def dist(a, b):
    return sum(abs(x-y) for x, y in zip(a, b))


def revpix(seq):
    # reverse the sequence of 22 RGB pixels (not the raw bytes within a pixel)
    return b''.join(seq[i*3:i*3+3] for i in range(21, -1, -1))


# state id = integer index; arrays for speed
STATES = []  # (tile, k, edges, darkflags)
for t in TIDS:
    for k in range(4):
        e = edges(rot(tiles[t], k))
        STATES.append((t, k, e, tuple(is_dark(s) for s in e)))
S = len(STATES)
tile_of = [s[0] for s in STATES]
rot_of = [s[1] for s in STATES]
edges_of = [s[2] for s in STATES]
dark_of = [s[3] for s in STATES]

# compat_right[a] = list of b: a's right edge matches b's left edge
compat_right = [[] for _ in range(S)]
compat_below = [[] for _ in range(S)]
for a in range(S):
    if dark_of[a][1]:
        continue
    ea = edges_of[a]
    for b in range(S):
        if tile_of[a] == tile_of[b] or dark_of[b][3]:
            continue
        if dist(ea[1], revpix(edges_of[b][3])) <= TH:
            compat_right[a].append(b)
for a in range(S):
    if dark_of[a][2]:
        continue
    ea = edges_of[a]
    for b in range(S):
        if tile_of[a] == tile_of[b] or dark_of[b][0]:
            continue
        if dist(ea[2], revpix(edges_of[b][0])) <= TH:
            compat_below[a].append(b)

compat_right_set = [set(x) for x in compat_right]
compat_below_set = [set(x) for x in compat_below]
print("compat right counts: min %d max %d avg %.1f" % (
    min(map(len, compat_right)), max(map(len, compat_right)),
    sum(map(len, compat_right))/S))
print("compat below counts: min %d max %d avg %.1f" % (
    min(map(len, compat_below)), max(map(len, compat_below)),
    sum(map(len, compat_below))/S))

# Precompute compat_left[b] = states a with b in compat_right[a]
compat_left_set = [set() for _ in range(S)]
for a in range(S):
    for b in compat_right[a]:
        compat_left_set[b].add(a)
compat_above_set = [set() for _ in range(S)]
for a in range(S):
    for b in compat_below[a]:
        compat_above_set[b].add(a)

# domain per cell by position class
# cell idx = r*SIZE+c
dom_class = [[0]*SIZE for _ in range(SIZE)]
for r in range(SIZE):
    for cc in range(SIZE):
        dom = []
        for st in range(S):
            d = dark_of[st]
            n_dark = sum(d)
            if r == 0 and cc == 0:
                ok = d[0] and d[3] and n_dark == 2 and tile_of[st] == ANCHOR
            elif r == 0 and cc == SIZE-1:
                ok = d[0] and d[1] and n_dark == 2
            elif r == SIZE-1 and cc == 0:
                ok = d[2] and d[3] and n_dark == 2
            elif r == SIZE-1 and cc == SIZE-1:
                ok = d[2] and d[1] and n_dark == 2
            elif r == 0:
                ok = d[0] and n_dark == 1
            elif r == SIZE-1:
                ok = d[2] and n_dark == 1
            elif cc == 0:
                ok = d[3] and n_dark == 1
            elif cc == SIZE-1:
                ok = d[1] and n_dark == 1
            else:
                ok = n_dark == 0
            if ok:
                dom.append(st)
        dom_class[r][cc] = dom

print("class domain sizes: corner=%d edge=%d interior=%d anchor=%d" % (
    len(dom_class[0][1]), len(dom_class[0][1]), len(dom_class[3][3]), len(dom_class[0][0])))
for r in range(SIZE):
    print([len(dom_class[r][cc]) for cc in range(SIZE)])

grid = [-1]*(SIZE*SIZE)
used_tile = set()
nodes = [0]
t0 = time.time()


def domain_for(idx):
    r, cc = divmod(idx, SIZE)
    dom = dom_class[r][cc]
    # filter by placed neighbors
    if cc > 0:
        left = grid[idx-1]
        if left >= 0:
            sset = compat_right_set[left]
            dom = [st for st in dom if st in sset]
    if r > 0:
        up = grid[idx-SIZE]
        if up >= 0:
            sset = compat_below_set[up]
            dom = [st for st in dom if st in sset]
    if cc < SIZE-1:
        right = grid[idx+1]
        if right >= 0:
            sset = compat_left_set[right]
            dom = [st for st in dom if st in sset]
    if r < SIZE-1:
        down = grid[idx+SIZE]
        if down >= 0:
            sset = compat_above_set[down]
            dom = [st for st in dom if st in sset]
    return dom


solutions = []


def solve(assigned):
    nodes[0] += 1
    if assigned == SIZE*SIZE:
        solutions.append(grid[:])
        print("FOUND SOLUTION after", nodes[0], "nodes, %.1fs" % (time.time()-t0))
        return True
    # MRV: pick unassigned cell with smallest filtered domain
    best_idx = -1
    best_dom = None
    for idx in range(SIZE*SIZE):
        if grid[idx] >= 0:
            continue
        dom = domain_for(idx)
        if len(dom) == 0:
            return False
        if best_dom is None or len(dom) < len(best_dom):
            best_idx = idx
            best_dom = dom
            if len(dom) == 1:
                break
    if best_idx < 0:
        return False
    # order candidates by number of compatible below/right? just iterate
    for st in best_dom:
        t = tile_of[st]
        if t in used_tile:
            continue
        grid[best_idx] = st
        used_tile.add(t)
        if solve(assigned+1):
            return True
        used_tile.discard(t)
        grid[best_idx] = -1
    return False


ok = solve(0)
print("solved:", ok, "nodes:", nodes[0], "time %.2fs" % (time.time()-t0))
if ok:
    sol = solutions[0]
    rows = []
    for r in range(SIZE):
        row = []
        for cc in range(SIZE):
            st = sol[r*SIZE+cc]
            row.append("%s:%d" % (tile_of[st], rot_of[st]))
        rows.append(",".join(row))
        print(" | ".join(row))
    ans = ",".join(rows)
    print("ANSWER:", ans)
    json.dump(ans, open('/home/thinh/ctf/bypassctf/scratch/27/mosaic_answer.json', 'w'))
    print("len answer", len(ans))
