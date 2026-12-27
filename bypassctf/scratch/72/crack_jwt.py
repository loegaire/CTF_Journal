import base64,hmac,hashlib,sys,time
tok=open('/home/thinh/ctf/bypassctf/scratch/72/viewer_token.txt').read().strip()
h,p,s=tok.split('.')
msg=f"{h}.{p}".encode()
target=base64.urlsafe_b64decode(s+'='*(-len(s)%4))
files=sys.argv[1:]
n=0; t0=time.time()
for f in files:
    try:
        fh=open(f,'rb')
    except Exception as e:
        print("skip",f,e); continue
    for line in fh:
        w=line.rstrip(b'\r\n')
        if not w: continue
        n+=1
        if hmac.new(w,msg,hashlib.sha256).digest()==target:
            print("FOUND",f,repr(w)); sys.exit(0)
    fh.close()
print("not found in",n,"words in %.1fs"%(time.time()-t0))
