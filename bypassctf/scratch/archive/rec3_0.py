import json, zlib
d=json.load(open('scratch/archive/folio03.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
W=o['width']; known={int(k):v for k,v in o['known'].items()}; parities=o['parities']; checksum=o['checksum']
N=W*W
print('N',N,'known',len(known),'parities',len(parities),'checksum',checksum)
rows=[]
# equation as int bitmask over N vars + rhs bit at position N
for i,v in known.items():
    rows.append((1<<i) | ((v&1)<<N))
for p in parities:
    mask=0
    for cell in p['cells']: mask ^= (1<<cell)
    rows.append(mask | ((p['parity']&1)<<N))
# gauss over GF2
basis={}  # pivot -> row incl rhs
for r in rows:
    x=r
    while x & ((1<<N)-1):
        pv=(x & ((1<<N)-1)).bit_length()-1  # highest bit
        if pv in basis: x^=basis[pv]
        else:
            basis[pv]=x; break
    else:
        if (x>>N)&1:
            print('INCONSISTENT'); break
print('rank',len(basis))
if len(basis)==N:
    sol=0
    # back-substitute low? basis pivot highest bit; solve from low to high? Since pivot is highest bit, row has pivot and lower bits unknown -> solve in increasing pivot order? Actually highest pivot row contains only bits <=pivot; to solve solve ascending pivots.
    for pv in sorted(basis):
        row=basis[pv]
        rhs=(row>>N)&1
        # bits below pv
        mask=(1<<pv)-1
        par=((row & mask) & sol).bit_count()&1
        val=rhs^par
        if val: sol|=1<<pv
    bits=''.join('1' if (sol>>i)&1 else '0' for i in range(N))
    crc=zlib.crc32(bits.encode())&0xffffffff
    print('crc',crc,'expected',checksum,'match',crc==checksum)
    print('bitstring',bits)
    open('scratch/archive/rec3_0_answer.txt','w').write(bits)
else:
    print('underdetermined/overdetermined rank',len(basis),'pivots missing',N-len(basis))
