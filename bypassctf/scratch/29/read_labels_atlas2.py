import numpy as np, base64, itertools

L = {
'A': {(3,9):10,(5,4):15,(6,2):6,(6,5):4,(6,7):13,(7,3):3,(7,7):2,(7,9):12,(8,5):16,(8,8):5,(9,1):1,(9,5):8,(9,6):11,(10,0):14,(10,2):9,(10,6):7},
'B': {(0,1):7,(0,6):13,(1,4):1,(2,9):15,(3,3):6,(3,7):2,(4,3):8,(5,4):4,(6,1):16,(6,7):14,(6,8):10,(6,10):9,(9,7):5,(9,10):3,(10,3):11,(10,7):12},
'C': {(0,0):2,(0,1):5,(0,2):6,(0,7):4,(1,6):11,(3,5):10,(4,0):14,(5,4):7,(5,9):13,(7,7):8,(7,8):9,(8,0):1,(8,9):15,(9,7):12,(10,1):3},
'D': {(0,3):3,(0,9):13,(2,0):15,(2,2):2,(2,3):14,(2,9):8,(4,1):7,(4,8):5,(6,3):4,(6,5):9,(7,0):1,(8,7):11,(9,4):12,(9,7):10,(10,5):6},
'E': {(0,8):3,(0,10):9,(1,4):14,(1,9):5,(2,1):15,(4,7):10,(5,9):11,(6,2):7,(6,10):12,(7,7):8,(8,6):6,(9,0):13,(10,0):4,(10,2):1,(10,9):2},
'F': {(0,6):3,(1,3):5,(3,6):13,(4,2):1,(4,3):4,(4,5):7,(4,6):12,(4,8):14,(5,7):9,(6,0):10,(6,1):15,(8,6):6,(9,5):2,(9,6):8,(10,0):11},
}
# (r0,c0, k rot90, flip)
PLACE = {'A':(2,30,2,False),'B':(2,16,2,False),'C':(72,2,0,True),'D':(30,2,3,False),'E':(30,30,1,True),'F':(16,72,1,True)}
rows=open('atlas_chars.txt').read().split('\n')

def dihedral_idx(pr,pc,k,flip):
    idx=np.arange(121).reshape(11,11)
    a=np.rot90(idx,k)
    if flip: a=np.fliplr(a)
    pos=np.argwhere(a==pr*11+pc)[0]
    return int(pos[0]),int(pos[1])

data={}
for plate in 'ABCDEF':
    r0,c0,k,flip = PLACE[plate]
    for (pr,pc),num in L[plate].items():
        i,j=dihedral_idx(pr,pc,k,flip)
        ar,ac=r0+i,c0+j
        data.setdefault(num,{})[plate]=(pr,pc,i,j,ar,ac,rows[ar][ac])

print("=== by label number ===")
for num in range(1,17):
    d=data[num]
    print(f"{num:02d}:", " ".join(f"{pl}:({d[pl][4]},{d[pl][5]})={d[pl][6]}" for pl in 'ABCDEF' if pl in d),
          "  seq=" + "".join(d[pl][6] for pl in 'ABCDEF' if pl in d))

def show(name, s):
    print(name, len(s), s)
    pad=s+'='*((8-len(s)%8)%8)
    try:
        b=base64.b32decode(pad)
        print("  b32 ->", b)
    except Exception as e:
        print("  err", e)

show("num-major ABCDEF", ''.join(data[n][pl][6] for n in range(1,17) for pl in 'ABCDEF' if pl in data[n]))
show("plate-major", ''.join(data[n][pl][6] for pl in 'ABCDEF' for n in range(1,17) if pl in data[n]))
for pl in 'ABCDEF':
    show("plate "+pl, ''.join(data[n][pl][6] for n in range(1,17) if pl in data[n]))
import json
json.dump({str(n):{pl:list(data[n][pl]) for pl in data[n]} for n in data}, open('label_atlas_data.json','w'))
