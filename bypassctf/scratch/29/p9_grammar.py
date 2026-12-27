import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json
from collections import defaultdict, Counter
from chainlib import parse_record
plain=open('chunk5_plain.bin','rb').read()
title,arts=parse_record(5,plain)
obs=arts[1]['obs'][0]['json']
ex=obs['examples']; qs=obs['queries']
POS={'past':{'O':0,'V':1,'S':2},'present':{'S':0,'O':1,'V':2},'future':{'V':0,'S':1,'O':2}}
TENSE_SUF={'ak':'past','um':'present','es':'future'}

# Build lexicon from examples
noun_map={}   # stem -> noun
verb_map={}   # stem -> verb
unknown=[]
for e in ex:
    ws=e['utterance'].split(); g=e['gloss']; t=g[5]; p=POS[t]
    for role,idx in p.items():
        w=ws[idx]
        if role=='V':
            # strip tense suffix
            suf=None
            for s in TENSE_SUF:
                if w.endswith(s): suf=s
            if suf is None: unknown.append(('V',w)); continue
            stem=w[:-len(suf)]
            if g[2]!='?':
                if stem in verb_map and verb_map[stem]!=g[2]: print("VERB CONFLICT",stem,verb_map[stem],g[2])
                verb_map[stem]=g[2]
            else:
                verb_map.setdefault(stem,None)
        else:
            pre = w[:2]
            if pre not in ('qu','za'): unknown.append((role,w)); continue
            body=w[2:]
            if body.endswith('il'): num='one'; stem=body[:-2]
            elif body.endswith('vor'): num='many'; stem=body[:-3]
            elif body.endswith('or'): num='many'; stem=body[:-2]
            else: unknown.append((role,w)); continue
            expected_role = 'S' if pre=='qu' else 'O'
            if role!=expected_role: print("ROLE CONFLICT",w,role)
            noun = g[0] if role=='S' else g[3]
            if noun!='?':
                if stem in noun_map and noun_map[stem] not in (noun,None): print("NOUN CONFLICT",stem,noun_map[stem],noun)
                noun_map[stem]=noun
            else:
                noun_map.setdefault(stem,None)
print("unknown parses:", unknown[:10], len(unknown))
print("noun stems:", len(noun_map), "unlabeled:", sum(1 for v in noun_map.values() if v is None))
print("verb stems:", len(verb_map), "unlabeled:", sum(1 for v in verb_map.values() if v is None))
# list stems
print("NOUN MAP:")
for s in sorted(noun_map, key=lambda x:(str(noun_map[x]),x)): print("  ",s,noun_map[s])
print("VERB MAP:")
for s in sorted(verb_map, key=lambda x:(str(verb_map[x]),x)): print("  ",s,verb_map[s])

def parse_verb(w):
    for s,t in TENSE_SUF.items():
        if w.endswith(s) and w[:-len(s)] in verb_map:
            return verb_map[w[:-len(s)]], t
    return None
def parse_noun(w):
    pre=w[:2]
    if pre not in ('qu','za'): return None
    role='subject' if pre=='qu' else 'object'
    body=w[2:]
    if body.endswith('il'): num='one'; stem=body[:-2]
    elif body.endswith('vor'): num='many'; stem=body[:-3]
    elif body.endswith('or'): num='many'; stem=body[:-2]
    else: return None
    if stem not in noun_map: return None
    return role, noun_map[stem], num

ORDER={'past':['O','V','S'],'present':['S','O','V'],'future':['V','S','O']}
glosses=[]
for qi,q in enumerate(qs):
    ws=q.split()
    # find the verb word
    vinfo=[(i,parse_verb(w)) for i,w in enumerate(ws)]
    vc=[(i,v) for i,v in vinfo if v is not None]
    if len(vc)!=1:
        print("QUERY",qi,"verb ambiguity:",vc,ws); break
    vi,(verb,tense)=vc[0]
    # assign roles by order
    order=ORDER[tense]
    role_of_pos={}
    for pos,role in enumerate(order): role_of_pos[pos]=role
    if role_of_pos[vi]!='V': print("ORDER MISMATCH",qi,ws,tense,role_of_pos,vi)
    g={}
    ok=True
    for pos,w in enumerate(ws):
        role=role_of_pos[pos]
        if role=='V': g['V']=verb
        else:
            r=parse_noun(w)
            if r is None: ok=False; print("NOUN PARSE FAIL",qi,w); continue
            rr,noun,num=r
            if (role=='S') != (rr=='subject'): print("ROLE MISMATCH",qi,w,role,rr)
            g[role]=noun; g[role+'#']=num
    gl=[g['S'],g['S#'],g['V'],g['O'],g['O#'],tense]
    glosses.append("-".join(gl))
    print(f"{qi:2d} {q:42s} -> {'-'.join(gl)}")
ans="|".join(glosses)
print("\nANSWER len", len(ans))
print(ans)
open('p9_grammar_ans.txt','w').write(ans)
