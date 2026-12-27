import sys, json, struct, zlib
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import textile31 as T
from collections import defaultdict, Counter

def bwt_inv(L, primary):
    n = len(L)
    # counting sort LF
    from collections import Counter as C
    cnt = [0]*256
    for c in L: cnt[c]+=1
    start=[0]*256; s=0
    for c in range(256): start[c]=s; s+=cnt[c]
    rank=[0]*256
    LF=[0]*n
    for i,c in enumerate(L):
        LF[i]=start[c]+rank[c]; rank[c]+=1
    row=primary; out=bytearray()
    for _ in range(n):
        out.append(L[row]); row=LF[row]
    return bytes(out[::-1])

def plain_from_stream(st, init, n=69):
    rs=st[7:]
    if len(rs)%2: return None
    table=list(init); out=bytearray()
    for i in range(0,len(rs),2):
        cnt=rs[i]; idx=rs[i+1]
        if cnt==0 or idx>=95 or len(out)+cnt>n: return None
        sym=table.pop(idx); table.insert(0,sym); out.extend([sym]*cnt)
    if len(out)!=n: return None
    L=bytes(out)
    s=bwt_inv(L,0)
    # find all rotations starting dd|
    dd=s+s
    for r in range(n):
        if 48<=dd[r]<=57 and 48<=dd[r+1]<=57 and dd[r+2]==124:
            t=dd[r:r+n]
            yield t
            break

def check_crc(t, crc):
    return zlib.crc32(t)&0xffffffff==crc

if __name__=='__main__':
    r0,r1=T.load_seq31(); files=r1[1]
    cal=json.loads(files['codec-calibration.json']); init=T.init_table(cal)
    groups=defaultdict(list)
    for k in sorted(files):
        if not k.startswith('weaves/'): continue
        w=files[k]; crc=struct.unpack('>I',w[:4])[0]; prev=w[6]
        groups[(crc,prev)].append(k)
    for (crc,prev),ms in sorted(groups.items(), key=lambda x:x[0][1]):
        arr=[files[m] for m in ms]; n=len(ms); Ls=len(arr[0])
        base=bytearray(arr[0])
        for i in range(Ls):
            base[i]=Counter(a[i] for a in arr).most_common(1)[0][0]
        base=bytes(base)
        sol=None
        # single substitution
        for i in range(7,Ls):
            for val in range(256):
                if val==base[i]: continue
                st=base[:i]+bytes([val])+base[i+1:]
                for t in plain_from_stream(st,init):
                    if check_crc(t,crc): sol=(i,val,t); break
                if sol: break
            if sol: break
        print(crc,prev,'n',n,'len',Ls,'->',('1SUB SOLVED '+sol[2].decode() if sol else 'no 1-sub'))
