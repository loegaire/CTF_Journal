import hmac, hashlib, base64, sys, time
PAY=b"eyJ1aWQiOiI0NDA3OTNlYjYxMGM1YTFkMzk2NGQxNjUifQ"
SIG=base64.urlsafe_b64decode("b3vBbFDN0UZ8qVbG-mq3at9NrXTgZwselDHioP5yxCc=")
SALTS=[b"itsdangerous", b"itsdangerous.Signer", b"lumora", b"lumora-session", b"lsid", b"session", b"lumora.signer", b"lumora-signer", b"lumora_session", b"lumora-market", b"lumora.market", b"flask-session", b"cookie-session"]
def check(secret_bytes):
    # none
    if hmac.new(secret_bytes, PAY, hashlib.sha256).digest()==SIG: return "none"
    for salt in SALTS:
        if hmac.new(hashlib.sha256(salt+secret_bytes).digest(), PAY, hashlib.sha256).digest()==SIG: return "concat:"+salt.decode()
        if hmac.new(hashlib.sha256(salt+b"signer"+secret_bytes).digest(), PAY, hashlib.sha256).digest()==SIG: return "dc:"+salt.decode()
        if hmac.new(hmac.new(secret_bytes, salt, hashlib.sha256).digest(), PAY, hashlib.sha256).digest()==SIG: return "hmac:"+salt.decode()
    return None
def gen():
    # candidate transforms around words
    bases=["lumora","bypassctf","bypass","ctf","secret","admin","staff","seller","ledger","marketplace","lumora-market","lumora_market","devjr","vantage","crosstalk","brick","firefly","bond","verified"]
    suffs=["","1","12","123","1234","2025","2026","!","@","#","@123","!@#","-2026","_2026","2026!","_secret","-secret","-key","_key","key","secret","-session","_session"]
    for b in bases:
        for s in suffs:
            yield b+s; yield b.capitalize()+s; yield b.upper()+s
    yield "BYPASS_CTF{just_a_decoy_env_keep_digging}"
    yield "just_a_decoy_env_keep_digging"
print("checking generated...", flush=True)
for c in gen():
    r=check(c.encode())
    if r: print("FOUND", repr(c), r); sys.exit(0)
print("generated done; reading wordlist", flush=True)
path=sys.argv[1]
t0=time.time(); n=0
with open(path,'rb') as f:
    for line in f:
        w=line.strip()
        if not w: continue
        n+=1
        r=check(w)
        if r:
            print("FOUND", w.decode('utf8','replace'), r, flush=True); sys.exit(0)
        if n%200000==0:
            print("progress", n, "%.1fs"%(time.time()-t0), flush=True)
print("done", n, "%.1fs"%(time.time()-t0))
