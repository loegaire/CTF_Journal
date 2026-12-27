import hashlib,hmac,sys
pairs=[("agent72@example.com","314cb24d84871363865af6232a1ef3c41220095905ccad256e38b36140102989"),
       ("other72@example.com","7d0484759d847dc89e2eedb01d923193543743d648d4afff76083531162e270c")]
words=set()
try:
    with open('/usr/share/dict/words','r',errors='ignore') as f:
        for line in f:
            w=line.strip()
            if w: words.add(w)
except Exception as e: print("dict err",e)
# add our scanned tokens
import re,glob
for fn in glob.glob('/home/thinh/ctf/bypassctf/scratch/72/*.py'):
    for m in re.findall(r'"([a-z0-9][a-z0-9_\-]{1,40})"', open(fn,errors='ignore').read()):
        words.add(m)
for w in ["renderer-preview-seed","continuum-2026.12-ga","c33cf4a323e5043fd359e84015fa9fa3","continuum-orchestrator","continuum-edge","backoffice","backoffice admin","adm_sig","admin granted","session upgraded to backoffice admin"]:
    words.add(w)
print("words",len(words),flush=True)
def check(name, fn):
    for em,sig in pairs:
        if fn(em)==sig:
            print("MATCH",name,em,flush=True)
            return True
    return False
found=False
n=0
for w in words:
    wb=w.encode()
    cands=[
      ("hmac_w_email", lambda em,wb=wb: hmac.new(wb, em.encode(), hashlib.sha256).hexdigest()),
      ("hmac_email_w", lambda em,wb=wb: hmac.new(em.encode(), wb, hashlib.sha256).hexdigest()),
      ("sha_w_email", lambda em,wb=wb: hashlib.sha256(wb+em.encode()).hexdigest()),
      ("sha_email_w", lambda em,wb=wb: hashlib.sha256(em.encode()+wb).hexdigest()),
      ("sha_w_colon_email", lambda em,wb=wb: hashlib.sha256(wb+b":"+em.encode()).hexdigest()),
      ("sha_email_colon_w", lambda em,wb=wb: hashlib.sha256(em.encode()+b":"+wb).hexdigest()),
      ("sha_w_pipe_email", lambda em,wb=wb: hashlib.sha256(wb+b"|"+em.encode()).hexdigest()),
      ("sha_email_pipe_w", lambda em,wb=wb: hashlib.sha256(em.encode()+b"|"+wb).hexdigest()),
      ("hmac_w_email_role_scope", lambda em,wb=wb: hmac.new(wb, (em+":admin:backoffice").encode(), hashlib.sha256).hexdigest()),
      ("hmac_email_role_scope_w", lambda em,wb=wb: hmac.new((em+":admin:backoffice").encode(), wb, hashlib.sha256).hexdigest()),
      ("sha_w_email_role_scope", lambda em,wb=wb: hashlib.sha256(wb+(em+":admin:backoffice").encode()).hexdigest()),
      ("sha_email_role_scope_w", lambda em,wb=wb: hashlib.sha256((em+":admin:backoffice").encode()+wb).hexdigest()),
      ("sha_email_admin_backoffice_colon_w", lambda em,wb=wb: hashlib.sha256((em+":admin:backoffice:").encode()+wb).hexdigest()),
      ("hmac_w_email_admin_backoffice_colon", lambda em,wb=wb: hmac.new(wb, (em+":admin:backoffice").encode(), hashlib.sha256).hexdigest()),
    ]
    for name,fn in cands:
        for em,sig in pairs:
            if fn(em)==sig:
                print("MATCH",name,"word=",repr(w),em,flush=True); found=True
    n+=1
    if n%20000==0: print("progress",n,flush=True)
print("DONE found=",found)
