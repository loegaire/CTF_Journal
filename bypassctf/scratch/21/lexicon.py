import sys, json, collections
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq45_clock_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq45_datum_answer.txt').read().strip()
blocks=chain.get_seq(46,prev)
rec,files=blocks[0]; fd={n:d for n,d in files}
cl=json.loads(fd['compound-lexicon.json']); li=json.loads(fd['long-inscription.json'])
ex=cl['examples']; symbols=cl['symbols']; lo=cl['minimum_lexeme_length']; hi=cl['maximum_lexeme_length']
print("symbols",len(symbols),"lo,hi",lo,hi,"examples",len(ex))
def splits(w):
    # all (l1,l2,l3) length triples in [lo,hi] summing len(w)
    L=len(w); out=[]
    for l1 in range(lo,hi+1):
        for l2 in range(lo,hi+1):
            l3=L-l1-l2
            if lo<=l3<=hi:
                out.append((w[:l1],w[l1:l1+l2],w[l1+l2:]))
    return out
cands=[[ (e['gloss'], slices) for slices in splits(e['encoded'])] for e in ex]
print("candidate counts distribution:",collections.Counter(len(splits(e['encoded'])) for e in ex))
# count how many examples have unique split with repeated-symbol constraints
def selfcons(slices, gloss):
    # slices: tuple of 3; check equal gloss symbols -> equal slices
    for i in range(3):
        for j in range(i+1,3):
            if gloss[i]==gloss[j] and slices[i]!=slices[j]: return False
    for i in range(3):
        for j in range(i+1,3):
            if gloss[i]!=gloss[j] and slices[i]==slices[j]: return False
    return True
cnt0=0
for e,spl in zip(ex,[splits(e['encoded']) for e in ex]):
    good=[s for s in spl if selfcons(s,e['gloss'])]
    if len(good)==1: cnt0+=1
print("examples where self-consistency leaves unique split:",cnt0,"of",len(ex))
# Backtracking: assignments sym->lexeme; propagate.
# Precompute per example the list of (a,b,c) slices
exs=[(e['gloss'], splits(e['encoded'])) for e in ex]
def prop_ok(assign):
    # check each example has at least one consistent split with assignments
    for gloss,spl in exs:
        ok=False
        for s in spl:
            good=True
            for i in range(3):
                g=gloss[i]
                if g in assign and assign[g]!=s[i]: good=False; break
            if good:
                # also check assigned symbols distinctness/prefix-free among themselves is global
                ok=True; break
        if not ok: return False
    return True
def prefix_free_ok(assign):
    vals=list(assign.values())
    for i in range(len(vals)):
        for j in range(len(vals)):
            if i!=j and vals[j].startswith(vals[i]): return False
    return True
# MRV: choose symbol with fewest possible lexemes among unresolved candidates given current assign
def unresolved_syms(assign):
    return [s for s in symbols if s not in assign]
def possible_lexemes(assign):
    # for each unassigned symbol, intersect candidate lexemes across examples? approximate via examples containing only assigned others
    poss=collections.defaultdict(set)
    for gloss,spl in exs:
        for s in spl:
            good=True
            for i in range(3):
                if gloss[i] in assign and assign[gloss[i]]!=s[i]: good=False; break
            if good:
                for i in range(3):
                    if gloss[i] not in assign: poss[gloss[i]].add(s[i])
    return poss
import sys
sys.setrecursionlimit(100000)
solution=[None]
def dfs(assign):
    if solution[0] is not None: return True
    if len(assign)==len(symbols):
        solution[0]=dict(assign); return True
    poss=possible_lexemes(assign)
    # pick unassigned symbol with smallest poss
    un=[s for s in symbols if s not in assign]
    if not un: return False
    pick=min(un, key=lambda s: len(poss.get(s,())))
    vals=poss.get(pick,set())
    if not vals: return False
    for v in sorted(vals):
        na=dict(assign); na[pick]=v
        if not prefix_free_ok(na): continue
        if not prop_ok(na): continue
        if dfs(na): return True
    return False
ok=dfs({})
print("solution found:",ok)
if solution[0]:
    assign=solution[0]
    print("num symbols assigned:",len(assign))
    # verify all examples
    bad=0
    for e in ex:
        enc="".join(assign[g] for g in e['gloss'])
        if enc!=e['encoded']: bad+=1
    print("examples mismatching:",bad)
    # prefix-free check
    vals=list(assign.values()); print("distinct lexemes:",len(set(vals))==len(vals),"prefix-free:",all(not (a!=b and b.startswith(a)) for a in vals for b in vals))
    # decode long
    w=li['encoded']; outp=[]; i=0; dec=[]
    # prefix-free decode: try match lexeme
    lex_to_sym={v:k for k,v in assign.items()}
    decodes=True
    while i<len(w):
        found=None
        for L in range(lo,hi+1):
            if i+L<=len(w) and w[i:i+L] in lex_to_sym: found=w[i:i+L]; break
        if found is None: decodes=False; break
        dec.append(lex_to_sym[found]); i+=len(found)
    print("decoded len",len(dec),"expected",li['symbol_count'],"decodes",decodes)
    msg="".join(dec)
    import zlib
    print("crc32:",zlib.crc32(msg.encode())&0xffffffff,"want",li['crc32'])
    ans=msg+"|"+",".join(assign[s] for s in symbols)
    print("ANSWER head:",ans[:200])
    open('/home/thinh/ctf/bypassctf/scratch/21/seq46_lexicon_answer.txt','w').write(ans)
