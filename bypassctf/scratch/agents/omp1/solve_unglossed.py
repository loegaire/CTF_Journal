#!/usr/bin/env python3
"""Unglossed Register: infer prefix-free lexeme dictionary for 32 symbols from 224 3-symbol glosses."""
import json, itertools, collections, zlib, hashlib

f=json.load(open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/43_rec2.bin"))
c0=f["cryptograms"][0]
obs=c0["observations"]
examples=[(e["gloss"], e["encoded"]) for e in obs[0]["json"]["examples"]]
symbols=obs[0]["json"]["symbols"]
encobs=obs[1]["json"]
encoded=encobs["encoded"]
Lmin=obs[0]["json"]["minimum_lexeme_length"]; Lmax=obs[0]["json"]["maximum_lexeme_length"]

# candidate lexemes per symbol
cand={s:set() for s in symbols}
splits_of=[]
for gloss, enc in examples:
    assert len(gloss)==3
    n=len(enc)
    opts=[]
    for l1 in range(Lmin, Lmax+1):
        for l2 in range(Lmin, Lmax+1):
            l3=n-l1-l2
            if Lmin<=l3<=Lmax:
                opts.append((enc[:l1], enc[l1:l1+l2], enc[l1+l2:]))
    splits_of.append((gloss, opts))
for gloss, opts in splits_of:
    s1,s2,s3=gloss
    for a,b,cc in opts:
        cand[s1].add(a); cand[s2].add(b); cand[s3].add(cc)
print("initial candidate sizes:", {s:len(cand[s]) for s in symbols})

# AC3
changed=True
while changed:
    changed=False
    for gloss, opts in splits_of:
        s1,s2,s3=gloss
        valid=[(a,b,cc) for a,b,cc in opts if a in cand[s1] and b in cand[s2] and cc in cand[s3]]
        allowed1={o[0] for o in valid}; allowed2={o[1] for o in valid}; allowed3={o[2] for o in valid}
        for s,al in ((s1,allowed1),(s2,allowed2),(s3,allowed3)):
            new=cand[s] & al
            if len(new)<len(cand[s]):
                cand[s]=new; changed=True
print("after AC3 candidate sizes:", {s:len(cand[s]) for s in symbols})

# prefix-free + all-different pruning
def prefix_conflict(a,b):
    return a!=b and (b.startswith(a) or a.startswith(b))

changed=True
while changed:
    changed=False
    for s in symbols:
        rem=set(cand[s])
        for lx in cand[s]:
            for t in symbols:
                if t==s: continue
                # if every candidate of t conflicts with lx -> lx impossible
                if all(prefix_conflict(lx, other) for other in cand[t]):
                    rem.discard(lx); break
        if len(rem)<len(cand[s]):
            cand[s]=rem; changed=True
    # re-run AC3
    for gloss, opts in splits_of:
        s1,s2,s3=gloss
        valid=[(a,b,cc) for a,b,cc in opts if a in cand[s1] and b in cand[s2] and cc in cand[s3]]
        allowed1={o[0] for o in valid}; allowed2={o[1] for o in valid}; allowed3={o[2] for o in valid}
        for s,al in ((s1,allowed1),(s2,allowed2),(s3,allowed3)):
            new=cand[s] & al
            if len(new)<len(cand[s]):
                cand[s]=new; changed=True
print("after prefix pruning:", {s:len(cand[s]) for s in symbols})
for s in symbols:
    if len(cand[s])<=3: print("  ", s, sorted(cand[s]))

# unique solution
lex={s:next(iter(cand[s])) for s in symbols}
rev={v:k for k,v in lex.items()}
# prefix-free check
assert len(set(lex.values()))==len(symbols)
for a in lex.values():
    for b in lex.values():
        assert a==b or not (a.startswith(b) or b.startswith(a))

# decode
out=[]; i=0
while i<len(encoded):
    found=None
    for L in range(Lmin, Lmax+1):
        piece=encoded[i:i+L]
        if piece in rev:
            found=(piece, rev[piece]); break
    assert found, (i, encoded[i:i+8])
    out.append(found[1]); i+=Lmax if False else len(found[0])
decoded="".join(out)
print("decoded symbols:", decoded)
print("symbol count:", len(decoded), "expected", encobs["symbol_count"])
import zlib
print("crc32 of decoded:", zlib.crc32(decoded.encode()), "expected", encobs["crc32"])
print("crc of encoded len?", zlib.crc32(encoded.encode()))
print("crc of packed symbols?", end=" ")
# maybe symbols as nums? try base? print also crc of decoded+? 
lexemes=",".join(lex[s] for s in symbols)
ans=decoded+"|"+lexemes
print("ANSWER:", ans)
open("scratch/agents/omp1/43_folio2_c0.txt","w").write(ans)
