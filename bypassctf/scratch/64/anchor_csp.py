# Place the 20 text-confirmed stones (fixed seam tuples) into a 10x10 grid consistently.
import sys
anchors = {
 '1,8': (14,13,6,13),
 '4,0': (5,5,3,5),
 '5,2': (13,6,8,13),
 '6,4': (5,11,0,17),
 '6,9': (8,13,11,13),
 '9,2': (5,6,3,17),
 '9,3': (17,0,8,6),
 '9,8': (13,17,5,11),
 '4,4': (0,14,13,14),
 '9,9': (0,14,5,0),
 '7,7': (17,3,5,8),
 '3,8': (0,5,13,17),
 '2,7': (13,0,6,5),
 '3,9': (0,3,0,3),
 '1,5': (3,3,17,6),
 '2,0': (13,6,6,11),
 '2,1': (0,0,0,0),
 '5,3': (0,0,13,6),
 '9,0': (0,6,3,14),
 '4,7': (0,5,0,0),
}
keys=list(anchors)
# backtracking: place anchors one by one at any free cell; require consistent with placed neighbors and border rule
grid={}
used=set()
sols=[]
def ok_place(k, r, c, tp):
    N,E,S,W=tp
    if r==0 and N!=0: return False
    if r==9 and S!=0: return False
    if c==0 and W!=0: return False
    if c==9 and E!=0: return False
    if (r,c-1) in grid and grid[(r,c-1)][1]!=W: return False
    if (r,c+1) in grid and grid[(r,c+1)][3]!=E: return False
    if (r-1,c) in grid and grid[(r-1,c)][2]!=N: return False
    if (r+1,c) in grid and grid[(r+1,c)][0]!=S: return False
    return True
def bt(i):
    if len(sols)>=3: return
    if i==len(keys):
        sols.append(dict(grid)); return
    k=keys[i]; tp=anchors[k]
    for r in range(10):
        for c in range(10):
            if (r,c) in grid: continue
            if ok_place(k,r,c,tp):
                grid[(r,c)]=tp
                bt(i+1)
                del grid[(r,c)]
                if len(sols)>=3: return
bt(0)
print('anchor-only solutions (cap3):',len(sols))
for s in sols[:1]:
    for r in range(10):
        print(' '.join(f'{s.get((r,c),(0,0,0,0))[0]:2d}' if (r,c) in s else ' .' for c in range(10)))
