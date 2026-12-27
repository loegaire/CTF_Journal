import itertools
from collections import Counter
L = {
'A': {(3,9):10,(5,4):15,(6,2):6,(6,5):4,(6,7):13,(7,3):3,(7,7):2,(7,9):12,(8,5):16,(8,8):5,(9,1):1,(9,5):8,(9,6):11,(10,0):14,(10,2):9,(10,6):7},
'B': {(0,1):7,(0,6):13,(1,4):1,(2,9):15,(3,3):6,(3,7):2,(4,3):8,(5,4):4,(6,1):16,(6,7):14,(6,8):10,(6,10):9,(9,7):5,(9,10):3,(10,3):11,(10,7):12},
'C': {(0,0):2,(0,1):5,(0,2):6,(0,7):4,(1,6):11,(3,5):10,(4,0):14,(5,4):7,(5,9):13,(7,7):8,(7,8):9,(8,0):1,(8,9):15,(9,7):12,(10,1):3},
'D': {(0,3):3,(0,9):13,(2,0):15,(2,2):2,(2,3):14,(2,9):8,(4,1):7,(4,8):5,(6,3):4,(6,5):9,(7,0):1,(8,7):11,(9,4):12,(9,7):10,(10,5):6},
'E': {(0,8):3,(0,10):9,(1,4):14,(1,9):5,(2,1):15,(4,7):10,(5,9):11,(6,2):7,(6,10):12,(7,7):8,(8,6):6,(9,0):13,(10,0):4,(10,2):1,(10,9):2},
'F': {(0,6):3,(1,3):5,(3,6):13,(4,2):1,(4,3):4,(4,5):7,(4,6):12,(4,8):14,(5,7):9,(6,0):10,(6,1):15,(8,6):6,(9,5):2,(9,6):8,(10,0):11},
}
# pos[plate][n] = (r,c)
pos={pl:{} for pl in 'ABCDEF'}
for pl,d in L.items():
    for rc,n in d.items(): pos[pl][n]=rc
names='ABCDEF'
def dihed(rc, k, flip):
    r,c=rc
    # apply numpy-consistent rot90 k on an 11x11 index: rot90 k=1 -> (r,c) -> (10-c, r)
    for _ in range(k): r,c = 10-c, r
    if flip: c = 10-c
    return (r,c)
# precompute transformed coords for each plate, orientation (k,flip) index 0..7
def orients(): return [(k,f) for k in range(4) for f in (False,True)]
OR=orients()
P={}
for pl in names:
    P[pl]=[]
    for (k,f) in OR:
        P[pl].append({n:dihed(pos[pl][n],k,f) for n in pos[pl] if True})
# fix A orientation 0; search B..F orientations
best=[]
for combo in itertools.product(range(8), repeat=5):
    o={'A':0,'B':combo[0],'C':combo[1],'D':combo[2],'E':combo[3],'F':combo[4]}
    score=0
    for a in range(6):
        for b in range(a+1,6):
            X,Y=names[a],names[b]
            cnt=Counter()
            for n in range(1,17):
                if n in pos[X] and n in pos[Y]:
                    dx=P[X][o[X]][n][0]-P[Y][o[Y]][n][0]
                    dy=P[X][o[X]][n][1]-P[Y][o[Y]][n][1]
                    cnt[(dx,dy)]+=1
            score+=cnt.most_common(1)[0][1]
    best.append((score,combo))
best.sort(reverse=True)
print("top orientation combos by modal alignment score:")
for s,c in best[:10]: print(s, c)
print("max possible score:", 15*15-0)  # 15 shared pairs * ... actually 15 pairs * ~15 labels = 225
