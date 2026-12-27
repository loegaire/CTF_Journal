import json, itertools

d=json.load(open('bursts_symbols.json'))
bursts={item['name']:item['syms'] for item in d}
big = [bursts[f'burst{i}'] for i in (1,2,3,4,6,7,8)]
small = bursts['burst5']
print("lens:", [len(x) for x in big], len(small))

def syms_to_bits(syms, lsb_nibble=False):
    bits=[]
    for v in syms:
        if lsb_nibble:
            for b in range(4): bits.append((v>>b)&1)
        else:
            for b in range(3,-1,-1): bits.append((v>>b)&1)
    return bits

def decode_codewords(bits, data_positions, revpos=False, correct=False):
    # bits: list of bits, decode 7-bit chunks
    out=[]
    n=len(bits)//7
    for i in range(n):
        cw=bits[i*7:(i+1)*7]
        # extract data positions
        pos = list(data_positions)
        if revpos: pos=pos[::-1]
        val=0
        for p in pos:
            val=(val<<1)|cw[p]
        out.append(val)
    return out

def nibbles_to_bytes(nibs):
    return bytes(((nibs[i]<<4)|nibs[i+1]) for i in range(0,len(nibs)-1,2))

found=[]
for off in (0,6,9):
    for lsbn in (False,True):
        for data_pos in itertools.combinations(range(7),4):
            for revpos in (False,True):
                for revcw in (False,True):
                    bits=syms_to_bits(big[0][off:], lsbn)
                    if revcw:
                        bits=[b for i in range(0,len(bits),7) for b in bits[i:i+7][::-1]]
                    nibs=decode_codewords(bits, data_pos, revpos)
                    bs=nibbles_to_bytes(nibs)
                    if bs[:2]==b'NR' or b'NR' in bs[:8] or bs[:1]==b'\x78' or b'PK' in bs[:4]:
                        found.append((off,lsbn,data_pos,revpos,revcw,bs[:20]))
print("simple hits:", found)
# also check all offsets 0..10 quickly for NR
for off in range(0,12):
    for lsbn in (False,True):
        for data_pos in itertools.combinations(range(7),4):
            for revpos in (False,True):
                bits=syms_to_bits(big[0][off:], lsbn)
                nibs=decode_codewords(bits, data_pos, revpos)
                bs=nibbles_to_bytes(nibs)
                if bs[:2]==b'NR':
                    print("HIT off",off,"lsbn",lsbn,"pos",data_pos,"rev",revpos,bs[:24])
# print sample decodings for standard positions to eyeball
for off in (6,9):
    for pos in [(2,4,5,6),(0,1,2,3),(0,2,4,6)]:
        bits=syms_to_bits(big[0][off:], False)
        nibs=decode_codewords(bits, pos, False)
        print("off",off,"pos",pos,"->",nibbles_to_bytes(nibs)[:20].hex(), nibbles_to_bytes(nibs)[:20])
