import hashlib,hmac,json,itertools
pairs=[("agent72@example.com","314cb24d84871363865af6232a1ef3c41220095905ccad256e38b36140102989"),
       ("other72@example.com","7d0484759d847dc89e2eedb01d923193543743d648d4afff76083531162e270c"),
       ("r72-1798322536@example.com","56c9390599bb2fe3bb06c19b0eee4377566e05f7313ac05591eb74ef69b8c22c"),
       ("lx72@example.com","1d30b2d41bdf447d2c2bb0c0622035ff7d475aa327c5f2abdb25354ef915b66f")]
seed="c33cf4a323e5043fd359e84015fa9fa3"; der="6dc2aeaad03c5734b1fcd70728a68c120a2c1d3a5b14dfba5714be325434fb79"; de="88ba75c2c7def080307f3cdbb09e9845e0cac6469055f17c"
part="renderer-preview-seed"; rel="continuum-2026.12-ga"
atoms={"seed":seed,"der":der,"def":de,"part":part,"release":rel,"svc":"continuum-orchestrator","edge":"continuum-edge","cont":"continuum","bo":"backoffice","adm":"adm_sig","admin":"admin","sig":"sig","scope":"backoffice","role":"admin","ga":"ga","renderer":"renderer","preview":"preview","orchestrator":"orchestrator"}
def hashv(b):
    return {"sha256hex":hashlib.sha256(b).hexdigest(),"sha256raw":hashlib.sha256(b).digest()}
keys={}
for n,v in atoms.items():
    keys[n+"_str"]=v.encode()
    try: keys[n+"_hex"]=bytes.fromhex(v)
    except Exception: pass
    keys[n+"_sha256hex"]=hashlib.sha256(v.encode()).hexdigest().encode()
    keys[n+"_sha256raw"]=hashlib.sha256(v.encode()).digest()
# pairwise sha256 of "a:b" / "a|b" / "a-b"
for a,b in itertools.permutations(atoms.keys(),2):
    s=f"{atoms[a]}:{atoms[b]}"
    keys[f"sha256({a}:{b})hex"]=hashlib.sha256(s.encode()).hexdigest().encode()
    s2=f"{atoms[a]}|{atoms[b]}"
    keys[f"sha256({a}|{b})hex"]=hashlib.sha256(s2.encode()).hexdigest().encode()
# hmac-derived keys with adm_sig/admin purposes
for a in atoms:
    for p in ["adm_sig","admin","sig","proof","backoffice"]:
        keys[f"hmac({a},{p})hex"]=hmac.new(atoms[a].encode(), p.encode(), hashlib.sha256).hexdigest().encode()
print("keys",len(keys),flush=True)
def msgs_for(em):
    return {
      "email": em,
      "admin:email": f"admin:{em}",
      "email:admin": f"{em}:admin",
      "adm_sig:email": f"adm_sig:{em}",
      "email:adm_sig": f"{em}:adm_sig",
      "backoffice:email": f"backoffice:{em}",
      "email:backoffice": f"{em}:backoffice",
      "admin:backoffice:email": f"admin:backoffice:{em}",
      "email:admin:backoffice": f"{em}:admin:backoffice",
      "email|admin|backoffice": f"{em}|admin|backoffice",
      "adm_sig|email": f"adm_sig|{em}",
      "email|adm_sig": f"{em}|adm_sig",
      "adm:email": f"adm:{em}",
      "json_ers": json.dumps({"email":em,"role":"admin","scope":"backoffice"},separators=(",",":"),sort_keys=True),
      "json_er": json.dumps({"email":em,"role":"admin"},separators=(",",":"),sort_keys=True),
      "email\\n": em+"\n",
      "email-admin": f"{em}-admin",
    }
found=False
# Precompute msgs per email
allmsgs={em:msgs_for(em) for em,_ in pairs}
for kn,kb in keys.items():
    for em,sig in pairs:
        for mn,m in allmsgs[em].items():
            mb=m.encode()
            if hmac.new(kb, mb, hashlib.sha256).hexdigest()==sig:
                print("MATCH hmac key=",kn,"msg=",mn,em,flush=True); found=True
            if hashlib.sha256(kb+mb).hexdigest()==sig:
                print("MATCH sha(k+m) key=",kn,"msg=",mn,em,flush=True); found=True
            if hashlib.sha256(mb+kb).hexdigest()==sig:
                print("MATCH sha(m+k) key=",kn,"msg=",mn,em,flush=True); found=True
print("DONE found=",found)
