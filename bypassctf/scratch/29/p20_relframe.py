import json, itertools
from collections import Counter, defaultdict

j=json.load(open('rec11_art0_obs1.json'))
ties=j['ties']
by_pair=defaultdict(list)
for t in ties: by_pair[(t['a'],t['b'])].append(t)

perms=list(itertools.permutations(range(3)))
signed=[(p,sg) for p in perms for sg in itertools.product([1,-1],repeat=3)]

def applyP(p,sg,v):
    return [sg[i]*v[p[i]] for i in range(3)]

def try_frame(known_frame, transform, pair_ties, other_frame):
    # pair_ties have a,b; we need know which side is known
    results=[]
    for S in j['scales']:
        for p,sg in signed:
            Ts=[]
            for t in pair_ties:
                if t['a']==known_frame:
                    ga=[transform['S']*x+y for x,y in zip(applyP(transform['p'],transform['sg'],t['a_local']),transform['T'])]
                    base=t['b_local']
                elif t['b']==known_frame:
                    ga=[transform['S']*x+y for x,y in zip(applyP(transform['p'],transform['sg'],t['b_local']),transform['T'])]
                    base=t['a_local']
                else:
                    raise Exception
                sbp=[S*x for x in applyP(p,sg,base)]
                T=tuple(g-x for g,x in zip(ga,sbp))
                Ts.append(T)
            c=Counter(Ts)
            best,cnt=c.most_common(1)[0]
            if cnt>=10:
                results.append((cnt,S,p,sg,best,c))
    results.sort(key=lambda r:-r[0])
    return results

# F0 identity
tr={'F0':{'S':1,'p':(0,1,2),'sg':(1,1,1),'T':(0,0,0)}}
order=[('F0','F1'),('F1','F2'),('F2','F3'),('F0','F3'),('F3','F4'),('F1','F4')]
import sys
for kf,of in order:
    if of in tr: continue
    key=(kf,of) if (kf,of) in by_pair else (of,kf)
    res=try_frame(kf,tr[kf],by_pair[key],of)
    print("derive",of,"from",kf,key,"nresults",len(res))
    for r in res[:5]:
        print("  cnt",r[0],"S",r[1],"p",r[2],"sg",r[3],"T",r[4])
    if res:
        r=res[0]
        tr[of]={'S':r[1],'p':r[2],'sg':r[3],'T':r[4]}

print("\nFINAL transforms:")
for f in j['frames']:
    print(f, tr[f])
json.dump({f:{'S':tr[f]['S'],'p':list(tr[f]['p']),'sg':list(tr[f]['sg']),'T':list(tr[f]['T'])} for f in j['frames']}, open('p20_transforms.json','w'), indent=1)

def to_global(f,v):
    t=tr[f]
    return tuple(t['S']*x+y for x,y in zip(applyP(t['p'],t['sg'],v),t['T']))

# classify ties: consistent or corrupted
bad=[]
for t in ties:
    ga=to_global(t['a'],t['a_local']); gb=to_global(t['b'],t['b_local'])
    if list(ga)!=list(gb):
        bad.append((t['id'],t['a'],t['b'],ga,gb))
print("\ntotal ties",len(ties),"bad ties",len(bad))
for b in bad: print("BAD",b[0],b[1],b[2])
# per pair counts
print("bad per pair",Counter(b[1]+b[2] for b in bad))
# consistency of genuine count
by_pair_bad=defaultdict(list)
for b in bad: by_pair_bad[b[1]+b[2]].append(b[0])
for k,v in by_pair_bad.items(): print(k,sorted(v))
