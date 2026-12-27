import json, itertools, zlib, hashlib
d=json.load(open('scratch/ch43/folio04.json'))
def sheared(obs):
    cap=obs['capture.json']; cal=obs['codebook-calibration.json']
    def encode_hamming(nib):
        d0=(nib>>3)&1; d1=(nib>>2)&1; d2=(nib>>1)&1; d3=nib&1
        p1=d0^d1^d3; p2=d0^d2^d3; p4=d1^d2^d3
        return [p1,p2,d0,p4,d1,d2,d3]
    train=cal['training']
    scores=[[[0,0] for k in range(7)] for j in range(7)]
    for nib,ob in train:
        cw=encode_hamming(nib)
        for j in range(7):
            for k in range(7):
                for pol in [0,1]:
                    if ob[j]==(cw[k]^pol): scores[j][k][pol]+=1
    best=(0,None,None)
    for perm in itertools.permutations(range(7)):
        total=0; pols=[]
        for j,k in enumerate(perm):
            s0=scores[j][k][0]; s1=scores[j][k][1]
            if s1>s0: total+=s1; pols.append(1)
            else: total+=s0; pols.append(0)
        if total>best[0]: best=(total,perm,pols)
    total,perm,pols=best
    print('sheared best total',total,'perm',perm,'pols',pols)
    planes=cap['planes']; bits=cap['bits']; wc=cap['word_count']
    tag2actual={x['tag']:x['actual_plane'] for x in cal['plane_tags']}
    actual={}
    for idx,tag in enumerate(planes):
        actual[tag2actual[tag]]=bits[idx*wc:(idx+1)*wc]
    words=[]
    for w in range(wc):
        words.append([int(actual[ap][w]) for ap in range(7)])
    nibbles=[]; dists=[]
    for w in words:
        restored=[0]*7
        for j,k in enumerate(perm): restored[k]=w[j]^pols[j]
        bestd=(99,None)
        for nib in range(16):
            cw=encode_hamming(nib); dd=sum(cw[i]!=restored[i] for i in range(7))
            if dd<bestd[0]: bestd=(dd,nib)
        dists.append(bestd[0]); nibbles.append(bestd[1])
    from collections import Counter
    print('capture decode distances',Counter(dists))
    bs=bytes((nibbles[i]<<4)|nibbles[i+1] for i in range(0,len(nibbles),2))
    msg=bs[:-4]; stored=int.from_bytes(bs[-4:],'big'); crc=zlib.crc32(msg)&0xffffffff
    print('crc match',crc==stored,'msg',msg)
    assert crc==stored
    return msg.decode('latin1')+'|'+','.join(map(str,perm))+'|'+''.join(map(str,pols))
def projection(o):
    W=o['width']; H=o['height']; maxc=o['max_cell']; rt=o['row_totals']; ct=o['column_totals']
    meas=o['measurements']; faults=o['faults']
    import z3
    cells=[z3.Int(f'c{i}') for i in range(W*H)]
    s=z3.Solver()
    for v in cells: s.add(v>=0, v<=maxc)
    for r in range(H): s.add(z3.Sum([cells[r*W+cc] for cc in range(W)])==rt[r])
    for cc in range(W): s.add(z3.Sum([cells[r*W+cc] for r in range(H)])==ct[cc])
    vs=[]
    for mi,m in enumerate(meas):
        mask=m['mask']; reading=m['reading']
        expr=z3.Sum([mask[k]*cells[k] for k in range(W*H)])
        b=z3.Bool(f'v{mi}'); s.add(b==(expr!=reading)); vs.append(b)
    s.add(z3.Sum([z3.If(b,1,0) for b in vs])<=faults)
    res=s.check(); print('proj solve',res)
    if res!=z3.sat: raise ValueError('proj unsat')
    m=s.model(); vals=[m.eval(v).as_long() for v in cells]
    # identify violated
    bad=[]
    for mi,mm in enumerate(meas):
        val=sum(mm['mask'][k]*vals[k] for k in range(W*H))
        if val!=mm['reading']: bad.append(mm['id'])
    print('grid',''.join(map(str,vals)),'bad',len(bad),bad)
    # check uniqueness of grid if minimize? first check total bad == faults
    return ''.join(map(str,vals))+'|'+','.join(sorted(bad))
obs0={o['name']:o['json'] for o in d['cryptograms'][0]['observations']}
a0=sheared(obs0); print('Sheared ->',a0)
o1=d['cryptograms'][1]['observations'][0]['json']
print('projection keys',list(o1.keys()))
a1=projection(o1); print('Projection ->',a1)
json.dump([a0,a1],open('scratch/ch43/folio04_answers.json','w'))
