import json
d=json.load(open('bursts_symbols.json'))
strs={item['name']:''.join('%X'%v for v in item['syms']) for item in d}
# Mapping A value -> tone pair -> mapping B value:
A2B = {0:1,1:2,2:3,3:0xA,4:4,5:5,6:6,7:0xB,8:7,9:8,0xA:9,0xB:0xC,0xC:0xE,0xD:0,0xE:0xF,0xF:0xD}
def toB(s): return ''.join('%X'%A2B[int(c,16)] for c in s)
BR = {0:0,1:8,2:4,3:0xC,4:2,5:0xA,6:6,7:0xE,8:1,9:9,0xA:5,0xB:0xD,0xC:3,0xD:0xB,0xE:7,0xF:0xF}
def vset(s):
    out={'id':s,'rev':s[::-1],'bitrev':''.join('%X'%BR[int(c,16)] for c in s),
         'not':''.join('%X'%(15-int(c,16)) for c in s)}
    return out
# Under B mapping the sync "DABCA1" is A-string F37B30
targets_A = {'syncB_as_A':'F37B30', 'syncA':'DABCA1'}
for tgtname, tgt in targets_A.items():
    for nm,s in strs.items():
        for base_label, base in [('A',s),('B',toB(s))]:
            for vn,v in vset(base).items():
                if tgt in v:
                    print("FOUND", tgtname, nm, base_label, vn, v.index(tgt))
# Also search for target in B-string under vset
for nm,s in strs.items():
    sb=toB(s)
    for vn,v in vset(sb).items():
        for tgtname,tgt in targets_A.items():
            if tgt in v:
                print("FOUND(rev-mapping)", tgtname, nm, vn)
# print all 6-symbol windows equal to F37B30 or DABCA1? done.
# Let's look at first 12 A-values and B-values of each burst
for nm in ['burst1','burst2','burst3','burst4','burst5','burst6','burst7','burst8']:
    s=strs[nm]
    print(nm, "A:", s[:16], " B:", toB(s)[:16])
