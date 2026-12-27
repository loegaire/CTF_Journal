import hmac, hashlib, base64, os, sys, time, multiprocessing as mp
PAY=b"eyJ1aWQiOiI0NDA3OTNlYjYxMGM1YTFkMzk2NGQxNjUifQ"
SIG=base64.urlsafe_b64decode("b3vBbFDN0UZ8qVbG-mq3at9NrXTgZwselDHioP5yxCc=")
SALTS=[b"itsdangerous", b"itsdangerous.Signer", b"lumora", b"lumora-session", b"lsid", b"session", b"lumora.signer", b"lumora-signer", b"lumora_session", b"lumora-market", b"lumora.market", b"flask-session", b"cookie-session"]
def check(w):
    if hmac.new(w, PAY, hashlib.sha256).digest()==SIG: return "none"
    for salt in SALTS:
        if hmac.new(hashlib.sha256(salt+w).digest(), PAY, hashlib.sha256).digest()==SIG: return "concat:"+salt.decode()
        if hmac.new(hashlib.sha256(salt+b"signer"+w).digest(), PAY, hashlib.sha256).digest()==SIG: return "dc:"+salt.decode()
        if hmac.new(hmac.new(w, salt, hashlib.sha256).digest(), PAY, hashlib.sha256).digest()==SIG: return "hmac:"+salt.decode()
    return None
def worker(args):
    path,start,end=args
    with open(path,'rb') as f:
        f.seek(start)
        if start>0: f.readline()
        pos=f.tell()
        while pos < end:
            line=f.readline()
            if not line: break
            pos=f.tell()
            w=line.strip()
            if not w: continue
            r=check(w)
            if r: return (w.decode('utf8','replace'), r)
    return None
if __name__=='__main__':
    path=sys.argv[1]; size=os.path.getsize(path)
    nproc=min(16, os.cpu_count() or 4)
    nchunks=nproc*8
    step=size//nchunks
    chunks=[(path, i*step, size if i==nchunks-1 else (i+1)*step) for i in range(nchunks)]
    t0=time.time(); done=0
    print("start", path, "size", size, "chunks", nchunks, "procs", nproc, flush=True)
    ctx=mp.get_context('fork')
    with ctx.Pool(nproc) as pool:
        for res in pool.imap_unordered(worker, chunks):
            done+=1
            if res:
                print("FOUND", res, flush=True)
                pool.terminate(); break
            if done%16==0: print("chunks done", done, "/", nchunks, "%.0fs"%(time.time()-t0), flush=True)
        else:
            print("NOT FOUND", "%.0fs"%(time.time()-t0), flush=True)
