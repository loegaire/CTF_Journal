import json
d=json.load(open('bursts_symbols.json'))
bursts={item['name']:item['syms'] for item in d}

def pair_from_A(v): return (v>>2, v&3)
def A_val(low,high): return low*4+high
def bits_of(vals, lsbn=False):
    bits=''
    for v in vals:
        rng = range(4) if lsbn else range(3,-1,-1)
        for b in rng: bits += str((v>>b)&1)
    return bits

targets = {
 'DABCA1':'110110101011110010100001',
}
rev = lambda s: s[::-1]
comp = lambda s: ''.join('1' if c=='0' else '0' for c in s)
for nm,item in bursts.items():
    syms=item
    for lsbn in (False,True):
        bits=bits_of(syms,lsbn)
        for tn,t in targets.items():
            for vn,v in [('id',t),('rev',rev(t)),('comp',comp(t)),('revcomp',rev(comp(t)))]:
                for off in (0,4):
                    # search any offset
                    p=bits.find(v)
                    if p>=0:
                        print("FOUND", nm, 'lsbn',lsbn, tn, vn, "at bit", p, "sym", p/4)
        # search byte-aligned "NR" bits and zlib 0x78 0x9c at any bit offset
        for tname, t in [('NR','0100111001010010'), ('zlib789c','0111100010011100'), ('zlib78da','0111100011011010')]:
            p=bits.find(t)
            if p>=0: print("FOUND", nm,'lsbn',lsbn,tname,"at bit",p,"sym",p/4)
print("done")
