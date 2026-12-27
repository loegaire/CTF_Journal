import json, zlib, hashlib
d=json.load(open('scratch/archive/folio17.json'))
c=d['cryptograms'][1]; obs={o['name']:o['json'] for o in c['observations']}
cap=obs['capture.json']; ke=obs['known-experiments.json']
train=ke['training']; mem=ke['memory']; nch=ke['output_channels']
print('train',len(train),'mem',mem,'nch',nch)
def windows(bits):
    h=0; out=[]
    for ch in bits:
        b=int(ch); x=(h<<1)|b; out.append(x); h=x&15
    return out
# evaluate layouts
def eval_layout(layout):
    pars=[]
    total=0
    for chidx in range(nch):
        counts=[[0,0] for _ in range(32)]
        for tr in train:
            xs=windows(tr['input']); out=tr['output']
            for t,x in enumerate(xs):
                if layout=='interleaved': idx=3*t+chidx
                elif layout=='planes': idx=chidx*len(xs)+t
                bit=int(out[idx]); counts[x][bit]+=1
        best=[]
        for mask in range(1,32):
            for pol in (0,1):
                mis=0
                for x in range(32):
                    exp=((x&mask).bit_count()&1)^pol
                    mis+=counts[x][1-exp]
                best.append((mis,mask,pol))
        best.sort()
        print(layout,'ch',chidx,'top3',best[:3])
        pars.append((best[0][1],best[0][2])); total+=best[0][0]
    print(layout,'total mismatch',total,'params',pars)
    return total,pars
r1=eval_layout('interleaved')
r2=eval_layout('planes')
# choose layout with smaller total
layout, (total,pars)=('interleaved',r1) if r1[0]<r2[0] else ('planes',r2)
print('CHOSEN',layout,total,pars)
masks=[p[0] for p in pars]; pols=[p[1] for p in pars]
# Viterbi decode capture
bits=cap['encoded']; L=len(bits); steps=L//3
print('capture len',L,'steps',steps)
rvec=[]
for t in range(steps):
    if layout=='interleaved': rvec.append([int(bits[3*t+c]) for c in range(3)])
    else: rvec.append([int(bits[c*steps+t]) for c in range(3)])
# code lookup per x
code=[tuple((((x&masks[c]).bit_count()&1)^pols[c]) for c in range(3)) for x in range(32)]
INF=10**9
# DP state history 0..15
dp=[INF]*16; dp[0]=0
back=[]  # per step list of (prevstate, bit) for each newstate
for t in range(steps):
    ndp=[INF]*16; nb=[None]*16
    r=rvec[t]
    for h in range(16):
        if dp[h]>=INF: continue
        for b in (0,1):
            x=(h<<1)|b; nh=x&15
            cost=sum(code[x][c]!=r[c] for c in range(3))
            nc=dp[h]+cost
            if nc<ndp[nh]:
                ndp[nh]=nc; nb[nh]=(h,b)
    dp=ndp; back.append(nb)
print('final dp costs',dp)
# choose end state 0 (tail zero termination)
end=0
# reconstruct
inp=[0]*steps
state=end
for t in range(steps-1,-1,-1):
    prev,b=back[t][state]
    inp[t]=b; state=prev
print('start state',state,'end',end,'total cost',dp[end])
tail=inp[-cap['tail_bits']:]
print('tail bits',tail,'all zero?',all(b==0 for b in tail))
payload_bits=inp[:steps-cap['tail_bits']]
print('payload bits len',len(payload_bits),'expected',cap['payload_bytes']*8)
# pack bits to bytes MSB-first and LSB-first
def pack(bits,order):
    bs=bytearray()
    for i in range(0,len(bits),8):
        chunk=bits[i:i+8]
        if order=='msb':
            v=0
            for b in chunk: v=(v<<1)|b
        else:
            v=sum(b<<j for j,b in enumerate(chunk))
        bs.append(v)
    return bytes(bs)
for order in ['msb','lsb']:
    bs=pack(payload_bits,order)
    print(order,'len',len(bs),'head',bs[:90])
    msg=bs[:-4]; crc_stored=int.from_bytes(bs[-4:],'big')
    crc=zlib.crc32(msg)&0xffffffff
    print(order,'crc match',crc==crc_stored,'calc',hex(crc),'stored',hex(crc_stored),'msg printable',all(32<=x<127 for x in msg))
    if crc==crc_stored:
        polstr=''.join(str(p) for p in pols)
        ans=msg.decode('latin1')+'|'+','.join(map(str,masks))+'|'+polstr
        print('ANSWER',ans)
        open('scratch/archive/rec17_1_answer.txt','w').write(ans)
