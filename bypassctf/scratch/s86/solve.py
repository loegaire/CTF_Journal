
import sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/s86')
from cipher import SBOX, encrypt_block, gmul, diffuse, round_key, keystream_block, encrypt

# check SBOX linearity over GF(2)
def lin8(f):
    for a in range(256):
        for b in range(256):
            if f(a)^f(b) != f(a^b): return (a,b)
        if f(a) != f(a^0): pass
    return None
print("SBOX affine:", [( (SBOX[a]^SBOX[b]^SBOX[0]^SBOX[a^b]) ) for a,b in [(1,2),(3,5),(0x80,0x7f)]])
print("SBOX[0]=",SBOX[0], "SBOX[1]=",SBOX[1])

nonce = bytes.fromhex("7c7d270478f4b00bbab4afb4")
ct = bytes.fromhex("f5c366776ce3985e0899f49503e30799c1fb58425ed7a23031befdca47a0635ab0fd6b327decce013a9eb295ea1543eab3da576f3ceace4717a7e48cad2f7d40b290315c7cf1ce0154cbf583")
pt0 = b"vantage-markets:"
ks0 = bytes(a^b for a,b in zip(ct[:16], pt0))
print("ks0", ks0.hex())
blk0 = nonce + (0).to_bytes(4,'big')

# affine representation: F(m,b) = A(b) ^ B(m) ^ C
C = encrypt_block(bytes(16), bytes(16))
def B(m):
    x = encrypt_block(m, bytes(16))
    return bytes(a^b^c for a,b,c in zip(x, C, C))  # x ^ C  -- linear part of master
# careful: F(m,0)=B(m)^C ; so B(m)=F(m,0)^C
def linB(m):
    x = encrypt_block(m, bytes(16))
    return bytes(a^b for a,b in zip(x, C))
# build matrix columns: outputs for master basis e_j (128 bits)
cols = []
for j in range(128):
    m = bytearray(16); m[j//8] |= 1 << (7-(j%8))
    cols.append(linB(bytes(m)))
# A(b) linear part of block
def linA(blk):
    x = encrypt_block(bytes(16), blk)
    return bytes(a^b for a,b in zip(x, C))

# solve M * master = target, where target = ks0 ^ linA(blk0) ^ C
target = bytes(a^b^c for a,b,c in zip(ks0, linA(blk0), C))
# matrix rows: bit i of output as linear combo of 128 master bits. Build 128x128 bitmatrix rows
rows = []
for i in range(128):
    row = 0
    for j in range(128):
        bit = (cols[j][i//8] >> (7-(i%8))) & 1
        row |= bit << j
    rhs = (target[i//8] >> (7-(i%8))) & 1
    rows.append((row, rhs))

# Gaussian elimination
piv = {}
rank = 0
inconsistent = False
mat = rows[:]
for col in range(128):
    p = None
    for r in range(rank, 128):
        if (mat[r][0] >> col) & 1:
            p = r; break
    if p is None: continue
    mat[rank], mat[p] = mat[p], mat[rank]
    for r in range(128):
        if r != rank and ((mat[r][0] >> col) & 1):
            mat[r] = (mat[r][0] ^ mat[rank][0], mat[r][1] ^ mat[rank][1])
    rank += 1
for r in range(rank,128):
    if mat[r][0]==0 and mat[r][1]==1: inconsistent=True
print("rank", rank, "inconsistent", inconsistent)
if rank == 128 and not inconsistent:
    sol = 0
    for r in range(128):
        # find pivot col
        row, rhs = mat[r]
        col = (row & -row).bit_length()-1
        if rhs: sol |= 1 << col
    master = bytes((sol >> (8*(15-k))) & 0xff for k in range(16))
    # actually bit index j maps to master byte j//8 bit 7-(j%8)
    mb = bytearray(16)
    for j in range(128):
        if (sol >> j) & 1:
            mb[j//8] |= 1 << (7-(j%8))
    master = bytes(mb)
    print("master", master.hex())
    print("verify ks0", encrypt_block(master, blk0).hex(), ks0.hex(), encrypt_block(master,blk0)==ks0)
    pt = encrypt(master, nonce, ct)
    print("PT:", pt)
