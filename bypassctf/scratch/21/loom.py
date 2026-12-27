import json
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq5_loom.json'))
w=d['width']; cal=d['calibration']; main_steps=d['main_steps']; term=d['exported_terminal']
print("w",w,"ncal",len(cal),"steps",main_steps,"term",term)

def f_rule(B, rule, lsb):
    out=0
    for i in range(w):
        def cell(j):
            j%=w
            if lsb: return (B>>j)&1
            else: return (B>>(w-1-j))&1
        l=cell(i-1); c=cell(i); r=cell(i+1)
        idx=4*l+2*c+r
        bit=(rule>>idx)&1
        if bit:
            if lsb: out |= 1<<i
            else: out |= 1<<(w-1-i)
    return out

def step(A,B,rule,lsb):
    return B, A ^ f_rule(B,rule,lsb)

def rot(row,k,lsb,direction):
    out=0
    for i in range(w):
        j=(i+k)%w if direction=='L' else (i-k)%w
        if lsb: bit=(row>>j)&1
        else: bit=(row>>(w-1-j))&1
        if bit:
            out |= (1<<i) if lsb else (1<<(w-1-i))
    return out

solutions=[]
for lsb in (True,False):
    for direction in ('L','R'):
        # precompute forward states per rule and calibration entry
        for rule in range(256):
            viable=None
            ok=True
            for ci,e in enumerate(cal):
                initial=e['initial']; s=e['steps']; exported=e['exported']
                A,B=initial
                for _ in range(s): A,B=step(A,B,rule,lsb)
                rots=set()
                for k in range(w):
                    if rot(A,k,lsb,direction)==exported[0] and rot(B,k,lsb,direction)==exported[1]:
                        rots.add(k)
                if not rots: ok=False; break
                viable = rots if viable is None else (viable & rots)
                if not viable: ok=False; break
            if ok and viable:
                solutions.append((lsb,direction,rule,sorted(viable)))
print("solutions:",solutions)
