#!/usr/bin/env python3
"""SHA-256 length-extension test for the guest-token signature.
If sig == sha256(SECRET || payload), then for the right secret length klen we can compute
a valid sig for P2 = P || glue(klen) || X without knowing SECRET.
Signal: handshake returns != 400 (e.g. 500 on JSON parse of extended payload, or 200)."""
import sys, json, base64, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization

K = [0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
     0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
     0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
     0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
     0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
     0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
     0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
     0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2]

def rotr(x, n): return ((x >> n) | (x << (32 - n))) & 0xffffffff

def compress(state, block):
    w = [int.from_bytes(block[i*4:i*4+4], 'big') for i in range(16)]
    for i in range(16, 64):
        s0 = rotr(w[i-15], 7) ^ rotr(w[i-15], 18) ^ (w[i-15] >> 3)
        s1 = rotr(w[i-2], 17) ^ rotr(w[i-2], 19) ^ (w[i-2] >> 10)
        w.append((w[i-16] + s0 + w[i-7] + s1) & 0xffffffff)
    a, b, c, d, e, f, g, h = state
    for i in range(64):
        S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)
        ch = (e & f) ^ ((~e & 0xffffffff) & g)
        t1 = (h + S1 + ch + K[i] + w[i]) & 0xffffffff
        S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (S0 + maj) & 0xffffffff
        h, g, f, e, d, c, b, a = g, f, e, (d + t1) & 0xffffffff, c, b, a, (t1 + t2) & 0xffffffff
    return [(state[0]+a)&0xffffffff, (state[1]+b)&0xffffffff, (state[2]+c)&0xffffffff, (state[3]+d)&0xffffffff,
            (state[4]+e)&0xffffffff, (state[5]+f)&0xffffffff, (state[6]+g)&0xffffffff, (state[7]+h)&0xffffffff]

def pad_len(msg_len):
    # SHA-256 padding for a message of msg_len bytes; returns bytes
    z = (56 - (msg_len + 1) % 64) % 64
    return b'\x80' + b'\x00' * z + (msg_len * 8).to_bytes(8, 'big')

def extend(sig32, klen, P, X):
    glue = pad_len(klen + len(P))
    total_prefix = klen + len(P) + len(glue)   # multiple of 64
    data = X + pad_len(total_prefix + len(X))
    assert (total_prefix + len(X) + len(pad_len(total_prefix + len(X)))) % 64 == 0
    st = [int.from_bytes(sig32[i*4:i*4+4], 'big') for i in range(8)]
    for off in range(0, len(data), 64):
        st = compress(st, data[off:off+64])
    out = b''.join(x.to_bytes(4, 'big') for x in st)
    return P + glue + X, out

def b64u(b): return base64.urlsafe_b64encode(b).rstrip(b'=').decode()
def mkpub():
    priv = ec.generate_private_key(ec.SECP256R1())
    return base64.b64encode(priv.public_key().public_bytes(
        serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)).decode()
def hs(tok):
    return gw.http_post_json("/api/transport/handshake", {"guest_token": tok, "client_pub": mkpub()})

def main():
    tok = open('/home/thinh/ctf/bypassctf/scratch/73/fresh_tok.txt').read().strip()
    P64, S64 = tok.split('.')
    P = base64.urlsafe_b64decode(P64 + '==')
    SIG = base64.urlsafe_b64decode(S64 + '==')
    print("P len", len(P), "sig len", len(SIG), flush=True)
    n = 0
    for X in [b"X", b""]:
        for klen in range(0, 81):
            P2, sig2 = extend(SIG, klen, P, X)
            t2 = b64u(P2) + "." + b64u(sig2)
            try:
                st, hd, b = hs(t2)
            except Exception as e:
                print("EXC", klen, str(e)[:40], flush=True); time.sleep(1.0); continue
            n += 1
            if st != 400:
                print("SIGNAL!!! klen", klen, "X", X, "=>", st, b[:200], flush=True)
                if st == 200:
                    print("TOKEN", t2, flush=True); return
            time.sleep(0.55)
        print("X done", X, "n", n, flush=True)
    print("DONE n", n, flush=True)

if __name__ == '__main__':
    main()
