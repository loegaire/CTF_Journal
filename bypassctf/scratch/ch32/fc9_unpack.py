import json, zlib, struct, itertools
res=json.load(open('scratch/ch32/fc9_result.json'))
# organize polynomials
polys={}
for s in res:
    polys[('s%d'%s['stream'],'P')]=s['P']
    polys[('s%d'%s['stream'],'Q')]=s['Q']
for k,v in polys.items():
    print(k,'max',max(v),'coeffs',v)
def bytes_of(coef, rev=False, little=False):
    seq=list(reversed(coef)) if rev else coef
    fmt='<H' if little else '>H'
    return b''.join(struct.pack(fmt,c) for c in seq)
# candidate groupings
groups={
 'all4_PQ':[('s0','P'),('s0','Q'),('s1','P'),('s1','Q')],
 'all4_Q P':[('s0','Q'),('s0','P'),('s1','Q'),('s1','P')],
 'all4_PPQQ':[('s0','P'),('s1','P'),('s0','Q'),('s1','Q')],
 'all4_QP_Q P':[('s0','Q'),('s1','Q'),('s0','P'),('s1','P')],
 's0_PQ':[('s0','P'),('s0','Q')],
 's0_QP':[('s0','Q'),('s0','P')],
 's1_PQ':[('s1','P'),('s1','Q')],
 's1_QP':[('s1','Q'),('s1','P')],
}
def try_parse(bs, label):
    # length u16be at start
    if len(bs)<6: return
    L=int.from_bytes(bs[:2],'big')
    if 0<L<=len(bs)-6:
        data=bs[2:2+L]; crc=bs[2+L:2+L+4]
        ok=(zlib.crc32(data)&0xffffffff)==int.from_bytes(crc,'big')
        printable=all(32<=b<127 or b in (9,10,13) for b in data)
        if ok or printable:
            print('MAYBE',label,'L',L,'crcok',ok,'print',printable,'data',data[:200],'crc',crc.hex(),'tail',bs[2+L+4:].hex()[:40])
for name,grp in groups.items():
    for rev in [False,True]:
        for little in [False,True]:
            bs=b''.join(bytes_of(polys[g],rev,little) for g in grp)
            try_parse(bs,f'{name} rev={rev} little={little}')
            # also maybe length is per-polynomial? parse each poly bytes
for k,v in polys.items():
    for rev in [False,True]:
        for little in [False,True]:
            bs=bytes_of(v,rev,little)
            try_parse(bs,f'poly {k} rev={rev} little={little}')
# also print hex of all4 for manual look
bs=b''.join(bytes_of(polys[g]) for g in groups['all4_PQ'])
print('all4 hex',bs.hex())
print('all4 ascii-ish', ''.join(chr(b) if 32<=b<127 else '.' for b in bs))
