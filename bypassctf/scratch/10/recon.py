import itertools, hashlib, os
base=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d=os.path.join(base,'artifacts/extracted/10')
reader=open(os.path.join(d,'reader.bin'),'rb').read()
# probe
probes=[(0x011C,0x51),(0x012B,0x82),(0x015A,0xFF),(0x0203,0xE0),(0x0204,0xC0),(0x0208,0xC0),(0x0238,0xA3),(0x0247,0x3D),(0x0257,0x00),(0x0283,0xBA)]
A_known={0:3,2:0,4:4,5:11,6:6,8:5,9:9,10:12,11:7}
# continuity: A logical->reader; fill unknown logical {1,3,7,12,13,14} with remaining reader {1,2,8,10,13,14}? Wait known readers used: 0,3,4,5,6,7,9,11,12; remaining = 1,2,8,10,13,14
# but summary said A12..A14 permutation of {10,13,14}; then A1,A3,A7 must map to {1,2,8}. Hmm let's brute force all 6! = 720 unknown assignments.
rem_reader=[r for r in range(15) if r not in A_known.values()]
unk_A=[l for l in range(15) if l not in A_known]
print('rem_reader',rem_reader,'unk_A',unk_A)
D_known={1:2,6:5}
rem_D=[r for r in range(8) if r not in D_known.values()]
unk_D=[l for l in range(8) if l not in D_known]
print('rem_D',rem_D,'unk_D',unk_D)

def make_maps(A,D):
    # logical byte bit j <- reader byte bit D[j]? try this; verify direction with probes
    pass

def decode(reader, A, D, bitdir):
    out=bytearray(len(reader))
    # build reader address for each logical address
    for L in range(len(reader)):
        ra=0
        for i in range(15):
            if (L>>i)&1: ra |= 1<<A[i]
        rb=reader[ra]
        lb=0
        for j in range(8):
            if bitdir==0:
                # logical bit j = reader bit D[j]
                if (rb>>D[j])&1: lb|=1<<j
            else:
                # reader bit j = logical bit D[j] => logical bit D[j] = reader bit j
                if (rb>>j)&1: lb|=1<<D[j]
        out[L]=lb
    return bytes(out)

import sys
sol=[]
for perm in itertools.permutations(rem_reader):
    A=dict(A_known); 
    for l,r in zip(unk_A,perm): A[l]=r
    for permD in itertools.permutations(rem_D):
        D=dict(D_known)
        for l,r in zip(unk_D,permD): D[l]=r
        for bitdir in (0,1):
            # test probes quickly
            ok=True
            for addr,val in probes:
                ra=0
                for i in range(15):
                    if (addr>>i)&1: ra|=1<<A[i]
                rb=reader[ra]
                lb=0
                for j in range(8):
                    if bitdir==0:
                        if (rb>>D[j])&1: lb|=1<<j
                    else:
                        if (rb>>j)&1: lb|=1<<D[j]
                if lb!=val: ok=False; break
            if ok:
                sol.append((dict(A),dict(D),bitdir))
print('solutions',len(sol))
for A,D,bd in sol[:20]:
    print('A',A,'D',D,'bitdir',bd, 'unkA', {l:A[l] for l in unk_A})

os.makedirs('scratch/10',exist_ok=True)
for k,(A,D,bd) in enumerate(sol):
    img=decode(reader,A,D,bd)
    fn=f'scratch/10/recon_{k}.bin'
    open(fn,'wb').write(img)
    # summarize 4KB blocks
    st=[]
    for b in range(8):
        blk=img[b*4096:(b+1)*4096]
        nz=sum(1 for x in blk if x not in (0xFF,0x00))
        st.append(f'{b}:{nz}')
    print(k, fn, ' '.join(st), 'reset=', img[:8].hex(), 'A12,13,14=',A[12],A[13],A[14])
