import sys; sys.path.insert(0,"/home/thinh/.local/lib/python3.14/site-packages")
import numpy as np, json, math, pickle, os
from itertools import permutations
from collections import defaultdict, Counter
from wordfreq import top_n_list, zipf_frequency

MODEL='lm_trigram.pkl'
if os.path.exists(MODEL):
    tri, bi = pickle.load(open(MODEL,'rb'))
else:
    tri=defaultdict(Counter); bi=defaultdict(Counter)
    words=top_n_list('en', 100000)
    for w in words:
        z=zipf_frequency(w,'en')
        if z<1.0: continue
        wt=10**(z-5)  # weight
        s=' '+w+' '
        for i in range(len(s)-2):
            tri[(s[i],s[i+1])][s[i+2]]+=wt
            bi[s[i]][s[i+1]]+=wt
    tri={k:dict(v) for k,v in tri.items()}; bi={k:dict(v) for k,v in bi.items()}
    pickle.dump((tri,bi), open(MODEL,'wb'))
# add some technical words
for w in ['ciphertext','whitespace','ascii','compact','receipt','receipts','serial','serials','coordinates','contributions','unsigned','envelope','unsigned','plaid','tepals','column','columns','row','rows','brick','bricks','stone','stones','shift','minimum','total','vertical','horizontal','major','minor','concatenate','stream','material','bytes','array','wall','order','cost','costs']:
    z=zipf_frequency(w,'en')
    wt=10**(max(z,2)-5)
    s=' '+w+' '
    for i in range(len(s)-2):
        tri.setdefault((s[i],s[i+1]),Counter())[s[i+2]]+=wt
        bi.setdefault(s[i],Counter())[s[i+1]]+=wt
# normalize logs
def logp3(a,b,c):
    d=tri.get((a,b))
    if not d: return -12.0
    tot=sum(d.values())
    p=d.get(c,0)/tot
    if p<=0: return -12.0
    return math.log2(p)
def logp2(a,b):
    d=bi.get(a)
    if not d: return -12.0
    tot=sum(d.values()); p=d.get(b,0)/tot
    if p<=0: return -12.0
    return math.log2(p)
PUNCT_PEN={'#':-2.0,'"':-1.5,'$':-2.0,'%':-2.0,'&':-2.5,'\'':-2.0,'(':-1.5,')':-1.5,',':-0.5,'.':-0.3,';':-0.8,':':-0.5,'!':-1.0,'?':-1.0,'-':-0.5,'/':-1.5,'\\':-2.5,'|':-2.5,'~':-2.5,'_':-1.5,'=':-2.0,'+':-2.0,'<':-2.5,'>':-2.5,'[':-2.0,']':-2.0,'{':-2.5,'}':-2.5,'@':-1.0,'^':-2.5,'`':-2.0,'*':-2.0}
DIGIT_PEN=-0.3
LETTER_BONUS=0.0

def viterbi(candsets, start_ctx='  '):
    n=len(candsets)
    chars=[]
    for cs in candsets:
        arr=[]
        for v in cs:
            if 32<=v<127:
                ch=chr(v)
                if ch.isalpha(): pen=0.0
                elif ch.isdigit(): pen=DIGIT_PEN
                elif ch==' ': pen=-0.2
                else: pen=PUNCT_PEN.get(ch,-2.5)
                arr.append((ch,pen))
        if not arr:
            arr=[(chr(v),-10.0) for v in cs if 32<=v<127]
        chars.append(arr)
    # beam search over context (last two chars)
    beam={start_ctx: (0.0, [])}
    for i in range(n):
        nb={}
        for ctx,(sc,path) in beam.items():
            a,b=ctx[0],ctx[1]
            for ch,pen in chars[i]:
                lp=logp3(a,b,ch)+pen
                ns=sc+lp
                nctx=(b,ch)
                if nctx not in nb or ns>nb[nctx][0]:
                    nb[nctx]=(ns,path+[ch])
        # prune
        items=sorted(nb.items(), key=lambda kv:-kv[1][0])[:400]
        beam=dict(items)
    best=max(beam.values(), key=lambda v:v[0])
    return best[0], ''.join(best[1])
