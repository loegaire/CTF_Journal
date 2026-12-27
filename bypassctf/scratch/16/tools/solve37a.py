import sys, json
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 37, '\n'.join(state['36']).encode(), b'PI'))
fd = json.loads(cs[0][1]['foundry.json'])
W, H = fd['width'], fd['height']; holes = set(map(tuple, fd['holes']))
pieces = fd['pieces']; anchors = {k: tuple(v) for k, v in fd['anchors'].items()}
board = [(r, c) for r in range(H) for c in range(W) if (r, c) not in holes]
print('board cells', len(board), 'pieces', len(pieces), 'sum sizes', sum(len(v) for v in pieces.values()))

def variants(cells):
    out = set()
    for refl in (False, True):
        for rot in range(4):
            pts = [(r, c) if not refl else (r, -c) for r, c in cells]
            for _ in range(rot):
                pts = [(c, -r) for r, c in pts]
            mr = min(r for r, c in pts); mc = min(c for r, c in pts)
            norm = tuple(sorted((r-mr, c-mc) for r, c in pts))
            out.add(norm)
    return out

placements = {}
for pid, cells in pieces.items():
    ar, ac = anchors[pid]
    pls = []
    for var in variants([tuple(x) for x in cells]):
        maxr = max(r for r, c in var); maxc = max(c for r, c in var)
        for dr in range(H - maxr):
            for dc in range(W - maxc):
                cells_g = [(r+dr, c+dc) for r, c in var]
                if any((r, c) in holes for r, c in cells_g): continue
                if (ar, ac) not in cells_g: continue
                pls.append(frozenset(cells_g))
    placements[pid] = list(set(pls))
    print(pid, 'placements covering anchor', len(placements[pid]))

pids = sorted(pieces)
# exact cover backtracking
cell_to_opts = {cell: [] for cell in board}
for p in pids:
    for pi, pl in enumerate(placements[p]):
        for c in pl: cell_to_opts[c].append((p, pi))
covered = {}; used = set(); sol = {}
# used_placements
def dfs(covered_cells, used):
    if len(covered_cells) == len(board):
        return True
    # choose uncovered cell with fewest feasible placements
    best = None
    for cell in board:
        if cell in covered_cells: continue
        opts = []
        for (p, pi) in cell_to_opts[cell]:
            if p in used: continue
            pl = placements[p][pi]
            if pl & covered_cells: continue
            opts.append((p, pi))
        if not opts: return False
        if best is None or len(opts) < len(best[1]):
            best = (cell, opts)
            if len(opts) == 1: break
    cell, opts = best
    for (p, pi) in opts:
        pl = placements[p][pi]
        sol[p] = (pi, pl)
        if dfs(covered_cells | pl, used | {p}): return True
        del sol[p]
    return False

ok = dfs(set(), set())
print('solved', ok)
if ok:
    parts = []
    for p in pids:
        pl = sol[p][1]
        cells = sorted(pl)
        parts.append(p + ':' + ','.join(f"{r}.{c}" for r, c in cells))
    ans0 = '|'.join(parts)
    print('ans0:', ans0)
    json.dump({'ans0': ans0}, open('/home/thinh/ctf/bypassctf/scratch/16/tools/foundry37.json', 'w'))
