import numpy as np

# labels per plate: (r,c) cell -> number
L = {
'A': {(3,9):10,(5,4):15,(6,2):6,(6,5):4,(6,7):13,(7,3):3,(7,7):2,(7,9):12,(8,5):16,(8,8):5,(9,1):1,(9,5):8,(9,6):11,(10,0):14,(10,2):9,(10,6):7},
'B': {(0,1):7,(0,6):13,(1,4):1,(2,9):15,(3,3):6,(3,7):2,(4,3):8,(5,4):4,(6,1):16,(6,7):14,(6,8):10,(6,10):9,(9,7):5,(9,10):3,(10,3):11,(10,7):12},
'C': {(0,0):2,(0,1):5,(0,2):6,(0,7):4,(1,6):11,(3,5):10,(4,0):14,(5,4):7,(5,9):13,(7,7):8,(7,8):9,(8,0):1,(8,9):15,(9,7):12,(10,1):3},
'D': {(0,3):3,(0,9):13,(2,0):15,(2,2):2,(2,3):14,(2,9):8,(4,1):7,(4,8):5,(6,3):4,(6,5):9,(7,0):1,(8,7):11,(9,4):12,(9,7):10,(10,5):6},
'E': {(0,8):3,(0,10):9,(1,4):14,(1,9):5,(2,1):15,(4,7):10,(5,9):11,(6,2):7,(6,10):12,(7,7):8,(8,6):6,(9,0):13,(10,0):4,(10,2):1,(10,9):2},
'F': {(0,6):3,(1,3):5,(3,6):13,(4,2):1,(4,3):4,(4,5):7,(4,6):12,(4,8):14,(5,7):9,(6,0):10,(6,1):15,(8,6):6,(9,5):2,(9,6):8,(10,0):11},
}
# matched placements: plate -> (r0,c0,orientation)
PLACE = {
'A': (2,30,'r180'),
'B': (2,16,'r180'),
'C': (72,2,'r0+flip'),
'D': (30,2,'r270'),
'E': (30,30,'r90+flip'),
'F': (16,72,'r90+flip'),
}
rows = open('atlas_chars.txt').read().split('\n')
N=96

def dihedral_idx(pr,pc,k,flip):
    # produce version of 11x11 array after rot90(k) then fliplr if flip
    idx = np.arange(121).reshape(11,11)
    a = np.rot90(idx, k)
    if flip: a = np.fliplr(a)
    # find where original index (pr,pc) landed: value pr*11+pc
    pos = np.argwhere(a == pr*11+pc)[0]
    return int(pos[0]), int(pos[1])

def atlas_pos(plate, pr,pc):
    r0,c0,on = PLACE[plate]
    k = int(on[1]); flip = on.endswith('flip')
    i,j = dihedral_idx(pr,pc,k,flip)
    return r0+i, c0+j

data={}
for plate in 'ABCDEF':
    for (pr,pc),num in L[plate].items():
        ar,ac = atlas_pos(plate,pr,pc)
        ch = rows[ar][ac]
        data.setdefault(num,{})[plate]=(pr,pc,ar,ac,ch)

print("=== by label number ===")
for num in range(1,17):
    d=data[num]
    print(f"{num:02d}:", " ".join(f"{pl}:({d[pl][2]},{d[pl][3]})={d[pl][4]}" for pl in 'ABCDEF' if pl in d),
          "  seq=" + "".join(d[pl][4] for pl in 'ABCDEF' if pl in d))

# sequences
seq_num_plate = ''.join(data[n][pl][4] for n in range(1,17) for pl in 'ABCDEF' if pl in data[n])
seq_plate_num = ''.join(data[n][pl][4] for pl in 'ABCDEF' for n in range(1,17) if n in data[n] and pl in data[n])
print("\nseq by number then plate (%d):"%len(seq_num_plate), seq_num_plate)
print("seq by plate then number (%d):"%len(seq_plate_num), seq_plate_num)
open('seq_num_plate.txt','w').write(seq_num_plate)
open('seq_plate_num.txt','w').write(seq_plate_num)
import base64
for name,s in [('num_plate',seq_num_plate),('plate_num',seq_plate_num)]:
    pad = s + '='*((8-len(s)%8)%8)
    try:
        b = base64.b32decode(pad)
        print(name, "b32decode ->", b[:80])
    except Exception as e:
        print(name, "b32 decode err", e)
