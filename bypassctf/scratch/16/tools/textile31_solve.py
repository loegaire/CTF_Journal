import sys, json, struct, zlib, itertools
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import textile31 as T
from collections import defaultdict, Counter

def load():
    r0, r1 = T.load_seq31()
    files = r1[1]
    cal = json.loads(files['codec-calibration.json'])
    init = T.init_table(cal)
    groups = defaultdict(list)
    for k in sorted(files):
        if not k.startswith('weaves/'): continue
        w = files[k]; crc = struct.unpack('>I', w[:4])[0]; prev = w[6]
        groups[(crc, prev)].append(k)
    return files, init, groups

def decode_expand(rs, init, n=69):
    if len(rs) % 2: return None
    seq = []; out = bytearray(); table = list(init)
    total = 0
    for i in range(0, len(rs), 2):
        cnt, idx = rs[i], rs[i+1]
        if cnt == 0 or idx >= 95: return None
        total += cnt
        if total > n: return None
        for _ in range(cnt):
            sym = table.pop(idx); table.insert(0, sym); out.append(sym)
    if total != n: return None
    return bytes(out)

def lf_cycles(L):
    n = len(L); cnt = [0]*256
    for c in L: cnt[c]+=1
    start = [0]*256; s = 0
    for c in range(256): start[c]=s; s+=cnt[c]
    rank = [0]*256; LF = [0]*n
    for i,c in enumerate(L): LF[i]=start[c]+rank[c]; rank[c]+=1
    seen=[False]*n; cyc=[]
    for i in range(n):
        if not seen[i]:
            j=i; cl=0
            while not seen[j]: seen[j]=True; j=LF[j]; cl+=1
            cyc.append(cl)
    return LF, cyc

def bwt_solve(L, crc):
    LF, cyc = lf_cycles(L)
    n=len(L)
    if cyc != [n]: return None
    # reconstruct from every row quickly via rotation of one reconstruction
    row=0; o=bytearray()
    for _ in range(n): o.append(L[row]); row=LF[row]
    s=bytes(o[::-1])
    dd=s+s
    for r in range(n):
        if 48<=dd[r]<=57 and 48<=dd[r+1]<=57 and dd[r+2]==124:
            t=dd[r:r+n]
            if zlib.crc32(t)&0xffffffff==crc: return t
    return None

def try_stream(st, init, crc):
    L = decode_expand(st[7:], init)
    if L is None: return None
    return bwt_solve(L, crc)

def majority(arr):
    base=bytearray(arr[0])
    for i in range(len(arr[0])):
        base[i]=Counter(a[i] for a in arr).most_common(1)[0][0]
    return bytes(base)

if __name__ == '__main__':
    files, init, groups = load()
    solved = {}
    for (crc,prev),ms in sorted(groups.items(), key=lambda x:x[0][1]):
        arr=[files[m] for m in ms]; n=len(arr); Ls=len(arr[0])
        base=majority(arr)
        t=try_stream(base,init,crc)
        if t:
            solved[prev]=t; print(f"crc={crc} prev={prev} MAJORITY {t.decode()}"); continue
        # combos over differing positions
        diffpos=[(i,tuple(sorted(set(a[i] for a in arr)))) for i in range(Ls) if len(set(a[i] for a in arr))>1]
        found=None
        for combo in itertools.product(*[v for _,v in diffpos]):
            st=bytearray(base)
            for (i,_),val in zip(diffpos,combo): st[i]=val
            t=try_stream(bytes(st),init,crc)
            if t: found=(combo,t); break
        if found:
            solved[prev]=found[1]; print(f"crc={crc} prev={prev} COMBO {found[1].decode()} diffpos={len(diffpos)}"); continue
        print(f"crc={crc} prev={prev} FAIL n={n} len={Ls} diffpos={len(diffpos)}")
