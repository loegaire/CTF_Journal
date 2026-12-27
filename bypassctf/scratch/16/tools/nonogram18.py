import sys,json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

FULL=(1<<24)-1

def patterns(line,N=24):
    runs=line['runs']; total=line['total']; k=len(runs)
    nones=[i for i,x in enumerate(runs) if x is None]
    nk=sum(x for x in runs if x is not None); rem=total-nk
    res=set()
    if len(nones)==0: assigns=[()]
    elif len(nones)==2: assigns=[(a,rem-a) for a in range(1,rem)]
    else: raise ValueError(len(nones))
    for asg in assigns:
        rr=[]; j=0
        for x in runs:
            if x is None: rr.append(asg[j]); j+=1
            else: rr.append(x)
        if any(x<=0 for x in rr): continue
        s=sum(rr)+(k-1)
        if s>N: continue
        extra=N-s
        # distribute extra among k+1 gaps recursively
        def rec(idx,left,gaps):
            if idx==k:
                gaps2=gaps+[left]
                pos=0; mask=0
                for gi,gv in enumerate(gaps2):
                    pos+=gv
                    if 0<gi<k: pos+=1
                    if gi<k:
                        mask|=((1<<rr[gi])-1)<<pos
                        pos+=rr[gi]
                res.add(mask); return
            for gv in range(left+1): rec(idx+1,left-gv,gaps+[gv])
        rec(0,extra,[])
    return res

def make_state(d):
    rows=[patterns(l) for l in d['rows']]
    cols=[patterns(l) for l in d['columns']]
    return rows,cols

def forced_vals(dom):
    # returns (forced1, forced0) masks
    a=FULL; o=0
    for m in dom:
        a&=m; o|=m
    return a, FULL^o

def propagate(rows,cols):
    # returns False on contradiction
    changed=True
    while changed:
        changed=False
        for i in range(24):
            f1,f0=forced_vals(rows[i])
            if not rows[i]: return False
            # for each forced bit j, filter col j
            m=f1
            while m:
                lb=m&-m; j=lb.bit_length()-1; m^=lb
                nc=[x for x in cols[j] if (x>>i)&1]
                if len(nc)!=len(cols[j]):
                    if not nc: return False
                    cols[j]=set(nc); changed=True
            m=f0
            while m:
                lb=m&-m; j=lb.bit_length()-1; m^=lb
                nc=[x for x in cols[j] if not ((x>>i)&1)]
                if len(nc)!=len(cols[j]):
                    if not nc: return False
                    cols[j]=set(nc); changed=True
        for j in range(24):
            f1,f0=forced_vals(cols[j])
            if not cols[j]: return False
            m=f1
            while m:
                lb=m&-m; i=lb.bit_length()-1; m^=lb
                nr=[x for x in rows[i] if (x>>j)&1]
                if len(nr)!=len(rows[i]):
                    if not nr: return False
                    rows[i]=set(nr); changed=True
            m=f0
            while m:
                lb=m&-m; i=lb.bit_length()-1; m^=lb
                nr=[x for x in rows[i] if not ((x>>j)&1)]
                if len(nr)!=len(rows[i]):
                    if not nr: return False
                    rows[i]=set(nr); changed=True
    return True

if __name__=='__main__':
    byseq=lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
    state=json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
    cs=lib.parse(lib.decrypt(byseq,18,'\n'.join(state['17']).encode(),b'PI'))
    d=json.loads(cs[0][1]['damaged-clues.json'])
    rows,cols=make_state(d)
    ok=propagate(rows,cols)
    print("propagate ok",ok,"row sizes",sorted(len(r) for r in rows),"col sizes",sorted(len(c) for c in cols))
    # how many cells determined?
    det=0; board=[]
    for i in range(24):
        f1,f0=forced_vals(rows[i])
        print(i,"forced1 bits",bin(f1).count('1'),"forced0",bin(f0).count('1'),"undet",24-bin(f1).count('1')-bin(f0).count('1'))
