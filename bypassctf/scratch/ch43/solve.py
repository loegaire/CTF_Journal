import json, struct, hashlib, hmac, zlib, random
from collections import Counter
b=open('artifacts/files/43_Cordyceps_Transmission.dat','rb').read()
L=struct.unpack('<I',b[4:8])[0]; j=json.loads(b[8:8+L].decode()); ct=b[8+L:]
recs=j['records']
print('records',len(recs),'ct len',len(ct),'archive bytes',j['archive']['bytes'])
def bits_of_int_msb(v,n): return ''.join('1' if (v>>(n-1-i))&1 else '0' for i in range(n))
def clmul(a,b):
    r=0
    while b:
        if b&1: r^=a
        a<<=1; b>>=1
    return r
def decode_nearest(words, encode_fn, maxerr, msgs, mbits, padbits, name):
    outbits=[]
    for wi,w in enumerate(words):
        best=[]
        for m in msgs:
            cw=encode_fn(m); dist=(cw^w).bit_count()
            if dist<=maxerr: best.append((dist,m))
        best.sort()
        if not best:
            print(name,'word',wi,'NO codeword within',maxerr,'w',w); outbits.append('?'*mbits); continue
        m=best[0][1]
        outbits.append(bits_of_int_msb(m,mbits))
    s=''.join(outbits)
    if padbits: s=s[:-padbits]
    bs=int(s,2).to_bytes(len(s)//8,'big')
    print(name,'bytes',len(bs),bs.hex())
    return bs
results=[]
r=recs[0]
def enc0(m):
    d=[(m>>i)&1 for i in range(4)]
    bits=[0]*8
    bits[2]=d[0]; bits[4]=d[1]; bits[5]=d[2]; bits[6]=d[3]
    bits[0]=bits[2]^bits[4]^bits[6]; bits[1]=bits[2]^bits[5]^bits[6]; bits[3]=bits[4]^bits[5]^bits[6]
    bits[7]=bits[0]^bits[1]^bits[2]^bits[3]^bits[4]^bits[5]^bits[6]
    return sum(bit<<i for i,bit in enumerate(bits))
results.append(decode_nearest(r['words'],enc0,r['max_errors'],range(1<<r['message_bits']),r['message_bits'],r['pad_bits'],'rec0'))
r=recs[1]; results.append(decode_nearest(r['words'],lambda m: clmul(m,r['generator']),r['max_errors'],range(1<<r['message_bits']),r['message_bits'],r['pad_bits'],'rec1'))
r=recs[2]; results.append(decode_nearest(r['words'],lambda m: clmul(m,r['generator']),r['max_errors'],range(1<<r['message_bits']),r['message_bits'],r['pad_bits'],'rec2'))
r=recs[3]
def enc3(m):
    w=0
    for x in range(32):
        bit=(((m&31)&x).bit_count()&1)^((m>>5)&1); w|=bit<<x
    return w
results.append(decode_nearest(r['words'],enc3,r['max_errors'],range(1<<r['message_bits']),r['message_bits'],r['pad_bits'],'rec3'))
r=recs[4]; basis=r['basis']
def enc4(m):
    cw=0
    for i in range(9):
        if (m>>i)&1: cw^=basis[i]
    return cw
results.append(decode_nearest(r['words'],enc4,r['max_errors'],range(1<<r['message_bits']),r['message_bits'],r['pad_bits'],'rec4'))
# rec5
r=recs[5]; bits=r['bits']; steps=len(bits)//2
print('rec5 steps',steps)
INF=10**9; dp=[INF]*4; path=['']*4; dp[0]=0; path[0]=''
for t in range(steps):
    ndp=[INF]*4; npath=[None]*4; rx0,rx1=bits[2*t],bits[2*t+1]
    vs=[0] if t>=steps-2 else [0,1]
    for st in range(4):
        if dp[st]>=INF: continue
        for v in vs:
            z=((st<<1)|v)&7; o0=(z&7).bit_count()&1; o1=(z&5).bit_count()&1
            cost=(o0!=rx0)+(o1!=rx1); ns=z&3; nc=dp[st]+cost; np=path[st]+str(v)
            if nc<ndp[ns] or (nc==ndp[ns] and (npath[ns] is None or np<npath[ns])):
                ndp[ns]=nc; npath[ns]=np
    dp=ndp; path=npath
print('rec5 final dp',dp,'cost0',dp[0],'len',len(path[0]))
tr=path[0][:-2]; bs5=int(tr,2).to_bytes(len(tr)//8,'big'); print('rec5',len(bs5),bs5.hex()); results.append(bs5)
# rec6
r=recs[6]; p=257; rows=r['rows']
def solvefl(A,bb,p):
    N=len(A); M=[A[i][:]+[bb[i]%p] for i in range(N)]
    for col in range(N):
        pv=next((i for i in range(col,N) if M[i][col]%p),None)
        if pv is None: return None
        M[col],M[pv]=M[pv],M[col]
        inv=pow(M[col][col],-1,p); M[col]=[(v*inv)%p for v in M[col]]
        for i in range(N):
            if i!=col and M[i][col]%p:
                f=M[i][col]; M[i]=[(M[i][j]-f*M[col][j])%p for j in range(N+1)]
    return [M[i][N] for i in range(N)]
def ev(co,x,p):
    v=0
    for a in reversed(co): v=(v*x+a)%p
    return v
random.seed(0); coef6=None
for trial in range(20000):
    sub=random.sample(range(len(rows)),14)
    if len(set(rows[i][0] for i in sub))<14: continue
    sol=solvefl([[pow(rows[i][0],k,p) for k in range(14)] for i in sub],[rows[i][1]%p for i in sub],p)
    if sol is None: continue
    good=sum(ev(sol,x,p)==y%p for x,y in rows)
    if good==22: coef6=sol; print('rec6 coef',coef6); break
bs6=bytes(coef6) if coef6 and all(v<256 for v in coef6) else None
print('rec6',bs6.hex() if bs6 else None); results.append(bs6)
# rec7
r=recs[7]; digits=[]
for w in r['words']:
    c=Counter(w); digits.append(c.most_common(1)[0][0])
print('rec7 digits',len(digits))
bs7=bytes(int(''.join(str(d) for d in digits[i:i+4]),4) for i in range(0,len(digits),4))
print('rec7',len(bs7),bs7.hex()); results.append(bs7)
# rec8
r=recs[8]; outs=[]; badtiles=0
for t,tile in enumerate(r['tiles']):
    T=[row[:] for row in tile]
    rows_odd=[i for i in range(5) if sum(T[i])%2]
    cols_odd=[j for j in range(5) if sum(T[i][j] for i in range(5))%2]
    if rows_odd or cols_odd:
        if len(rows_odd)==1 and len(cols_odd)==1:
            T[rows_odd[0]][cols_odd[0]]^=1; badtiles+=1
        else: print('rec8 unexpected',t,rows_odd,cols_odd)
    data_bits=[T[i][j] for i in range(4) for j in range(4)]
    val=0
    for bit in data_bits: val=(val<<1)|bit
    outs.append(val.to_bytes(2,'big'))
bs8=b''.join(outs); print('rec8',len(bs8),bs8.hex(),'fixed',badtiles); results.append(bs8)
# rec9
r=recs[9]; lengths=r['lengths']; bitstr=r['bits']
order=sorted(range(16),key=lambda s:(lengths[s],s))
codes={}; code=0; prev=lengths[order[0]]
for i,s in enumerate(order):
    if i>0: code=(code+1)<<(lengths[s]-prev)
    codes[s]=(code,lengths[s]); prev=lengths[s]
dec={ (l,c):s for s,(c,l) in codes.items() }
out=[]; cur=0; clen=0
for ch in bitstr:
    cur=(cur<<1)|int(ch); clen+=1
    if (clen,cur) in dec: out.append(dec[(clen,cur)]); cur=0; clen=0
print('rec9 nibbles',len(out),'leftover',clen)
bs9=bytes((out[i]<<4)|out[i+1] for i in range(0,len(out),2))
print('rec9',len(bs9),bs9.hex()); results.append(bs9)
# rec10
r=recs[10]; bs10=bytearray()
for ri,row in enumerate(r['rows']):
    masks=row['masks']; present=row['present']
    cands=[byte for byte in range(256) if all((((byte & masks[i]).bit_count()&1)==bit) for i,bit in present)]
    if len(cands)!=1: print('rec10 row',ri,'cands',cands)
    bs10.append(cands[0] if cands else 0)
bs10=bytes(bs10); print('rec10',len(bs10),bs10.hex()); results.append(bs10)
concat=b''.join(x for x in results if x is not None)
print('total bytes',len(concat),'missing',any(x is None for x in results))
token=concat.hex(); print('TOKEN',token)
arc=j['archive']; key=hashlib.sha256(token.encode()).digest(); nonce=bytes.fromhex(arc['nonce'])
ks=b''; c=0
while len(ks)<len(ct):
    ks+=hmac.new(key,nonce+struct.pack('>I',c),hashlib.sha256).digest(); c+=1
pt=bytes(a^bb for a,bb in zip(ct,ks))
try:
    dec=zlib.decompress(pt)
    print('inflated',len(dec),'expected',arc['bytes'],'sha',hashlib.sha256(dec).hexdigest(),'expected',arc['sha256'])
    open('artifacts/extracted/43_Cordyceps_Transmission_solved.bin','wb').write(dec)
    print('head',dec[:300])
except Exception as e:
    print('inflate fail',e)
