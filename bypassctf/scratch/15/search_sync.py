import json, itertools, zlib

d=json.load(open('bursts_symbols.json'))
A2B = {0:1,1:2,2:3,3:0xA,4:4,5:5,6:6,7:0xB,8:7,9:8,0xA:9,0xB:0xC,0xC:0xE,0xD:0,0xE:0xF,0xF:0xD}

def toB(syms): return ''.join('%X'%A2B[v] for v in syms)

def variants(s):
    vs = {}
    vs['id'] = s
    vs['rev'] = s[::-1]
    # nibble bit reverse
    br = {0:0,1:8,2:4,3:0xC,4:2,5:0xA,6:6,7:0xE,8:1,9:9,0xA:5,0xB:0xD,0xC:3,0xD:0xB,0xE:7,0xF:0xF}
    vs['bitrev'] = ''.join('%X'%br[int(c,16)] for c in s)
    vs['not'] = ''.join('%X'%(15-int(c,16)) for c in s)
    return vs

for item in d:
    nm=item['name']; syms=item['syms']; s=''.join('%X'%v for v in syms); sb=toB(syms)
    for label, st in [('A',s),('B',sb)]:
        for vn, v in variants(st).items():
            for tgt in ['DABCA1','1ACBAD']:
                if tgt in v:
                    print("FOUND", nm, label, vn, "at", v.index(tgt))
    # also check pairs for DABCA1 shape tone[1]==tone[4] anywhere
    found=[]
    for i in range(len(syms)-5):
        w=syms[i:i+6]
        if w[1]==w[4] and len(set(w))>=5:
            found.append((i,''.join('%X'%x for x in w)))
    if found: print(nm,"A-pattern(D A B C A 1 shape):",found[:10])
print("direct byte views (A):")
for item in d:
    syms=item['syms']; bs=bytes((syms[i]<<4)|syms[i+1] for i in range(0,len(syms)-1,2))
    print(item['name'], bs[:20].hex(), bs[:20])
