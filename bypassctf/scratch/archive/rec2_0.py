import json, random, itertools, hashlib, math
d=json.load(open('scratch/archive/folio02.json'))
c=d['cryptograms'][0]
obs={o['name']:o['json'] for o in c['observations']}
cap=obs['captures.json']; cal=obs['channel-calibration.json']
print('bit_limit',cap['bit_limit'],'faults',cap['faults'],'sha',cap['sha256'],'channels',len(cal['channels']),'fpc',cal['faults_per_channel'])
# fit affine per channel
chans={}
for ch in cal['channels']:
    name=ch['channel']; p=ch['modulus']; tv=ch['test_vectors']
    best=(0,None,None)
    for i,j in itertools.combinations(range(len(tv)),2):
        x1,y1=tv[i]; x2,y2=tv[j]
        if (x2-x1)%p==0: continue
        a=(y2-y1)*pow((x2-x1)%p,-1,p)%p
        b=(y1-a*x1)%p
        good=[k for k,(x,y) in enumerate(tv) if (a*x+b)%p==y%p]
        if len(good)>best[0]: best=(len(good),(a,b),good)
    goodn,(a,b),good=best
    chans[name]={'p':p,'a':a,'b':b,'good':goodn,'goodidx':good}
    print(name,'p',p,'good',goodn,'a',a,'b',b)
# residues from captures
records=cap['records']
ids=[r['channel'] for r in records]
res={}
caps={}
for r in records:
    name=r['channel']; captured=r['captured']; p=chans[name]['p']; a=chans[name]['a']; b=chans[name]['b']
    res[name]=(captured-b)*pow(a,-1,p)%p
    caps[name]=captured
print('records ids',ids)
# CRT helper
def crt(rems,mods):
    x=0; M=1
    for r,m in zip(rems,mods):
        t=((r-x)%m)*pow(M%m,-1,m)%m
        x+=M*t; M*=m
    return x%M,M
Nlim=1<<cap['bit_limit']
# check product of 16 smallest? compute products
ps=sorted(chans[i]['p'] for i in ids)
prod16=math.prod(ps[:16]); prod15=math.prod(ps[:15])
print('prod15 bits',prod15.bit_length(),'prod16 bits',prod16.bit_length(),'limit bits',cap['bit_limit'])
random.seed(0)
ids24=ids[:]
found=None
for trial in range(200000):
    sub=random.sample(ids24,16)
    x,M=crt([res[i] for i in sub],[chans[i]['p'] for i in sub])
    if x < Nlim:
        good=[i for i in ids24 if x%chans[i]['p']==res[i]]
        if len(good)>=19:
            bad=[i for i in ids24 if i not in good]
            print('FOUND trial',trial,'x',x,'good',len(good),'bad',bad)
            found=(x,good,bad); break
print('found',found)
if found:
    x,good,bad=found
    # verify sha of 19-byte big endian
    bb=x.to_bytes(19,'big')
    h=hashlib.sha256(bb).hexdigest()
    print('sha match',h==cap['sha256'],h)
    bads=sorted(bad)
    ans=f"{x}|{','.join(bads)}"
    print('ANSWER',ans)
    open('scratch/archive/rec2_0_answer.txt','w').write(ans)
