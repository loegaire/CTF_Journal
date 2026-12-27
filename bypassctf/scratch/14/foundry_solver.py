import re, json
from itertools import product

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_002.html','r',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
js=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])
f=js[0]['json']
W,H=f['width'],f['height']; holes=set(map(tuple,f['holes']))
pieces=f['pieces']; anchors=f['anchors']
board=set((r,c) for r in range(H) for c in range(W))-holes

def transforms(cells):
    # 8 dihedral transforms (normalize by subtracting min r,c)
    out=set()
    pts=[tuple(p) for p in cells]
    for flip in (False,True):
      for rot in range(4):
        q=[]
        for r,c in pts:
            if flip: c=-c
            for _ in range(rot): r,c=c,-r  # rotate 90 CCW? either way all 4 rotations covered
            q.append((r,c))
        minr=min(p[0] for p in q); minc=min(p[1] for p in q)
        norm=tuple(sorted((r-minr,c-minc) for r,c in q))
        out.add(norm)
    return out

placements={}
for pid,cells in pieces.items():
    ar,ac=anchors[pid]
    pls=set()
    for t in transforms(cells):
        for (lr,lc) in t:
            dr=ar-lr; dc=ac-lc
            placed=[(r+dr,c+dc) for r,c in t]
            if all(0<=r<H and 0<=c<W and (r,c) not in holes for r,c in placed):
                pls.add(frozenset(placed))
    placements[pid]=sorted(pls,key=lambda s:sorted(s))
    print(pid,"placements",len(placements[pid]))
# Exact cover: cells -> list of (pid,placement) covering them
cell_options={cell:[] for cell in board}
for pid,pls in placements.items():
    for pl in pls:
        for cell in pl: cell_options[cell].append((pid,pl))
# Algorithm X style backtracking over pieces; pick uncovered cell with fewest options
pid_list=sorted(pieces)
allcells=set(board)
solutions=[]
def search(covered, used):
    if len(solutions)>=2: return
    if len(covered)==len(board):
        solutions.append(dict(used)); return
    # pick uncovered cell with min options
    best=None; bestopts=None
    for cell in board-covered:
        opts=[(pid,pl) for (pid,pl) in cell_options[cell] if pid not in used and not (pl & covered)]
        if bestopts is None or len(opts)<len(bestopts):
            best=cell; bestopts=opts
            if len(opts)==0: break
    if not bestopts: return
    for pid,pl in bestopts:
        used[pid]=pl
        search(covered|pl, used)
        del used[pid]
        if len(solutions)>=2: return
search(frozenset(), {})
print("solutions found (limit2):",len(solutions))
if solutions:
    sol=solutions[0]
    ans_parts=[]
    for pid in pid_list:
        cells=sorted(sol[pid])
        ans_parts.append(pid+":"+','.join(f"{r}.{c}" for r,c in cells))
    ans='|'.join(ans_parts)
    print("ANSWER:",ans)
    open('foundry_answer.txt','w').write(ans)
