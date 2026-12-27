import sys, bisect, numpy as np
sys.path.insert(0,'scratch/10')
from vcd import parse_vcd
from uart_fit import runs_of, fit_U

def poly_eval(coef, t_ns):
    x=t_ns/1e9
    v=0.0
    for c in reversed(coef): v=v*x+c
    return v

def decode_all(fn,ch,T0):
    runs=runs_of(fn,ch)
    coef,_,_,_,_=fit_U(runs,T0)
    names,ev=parse_vcd(fn); e=ev[ch]
    ts=[t for t,v in e]; vs=[int(v) for t,v in e]
    def level(t):
        i=bisect.bisect_right(ts,t)-1
        return vs[i] if i>=0 else vs[0]
    starts=[ts[k] for k in range(1,len(ts)) if vs[k]==1 and vs[k-1]==0]
    frames=[]; ci=0; pos=-1
    while ci < len(starts):
        s=starts[ci]
        if s<pos: ci+=1; continue
        bits=[]
        for k in range(11):
            t=s+(k+0.5)*poly_eval(coef,s)
            bits.append(level(int(round(t))))
        if bits[0]!=1 or bits[10]!=0:
            ci+=1; continue
        d=sum(bits[1+k]<<k for k in range(8))
        tb8=bits[9]
        frames.append((s,d,tb8))
        pos=s+10.5*poly_eval(coef,s)
        while ci<len(starts) and starts[ci]<pos: ci+=1
    # invert to real
    real=[(s,(~d)&0xFF,1-tb8) for s,d,tb8 in frames]
    return coef,real

def packets(real):
    pkts=[]; cur=None
    for s,d,tb in real:
        if tb==1:
            if cur is not None: pkts.append(cur)
            cur={'start':s,'bytes':[d],'tb':[tb]}
        else:
            if cur is None: pkts.append({'start':s,'bytes':[d],'tb':[tb],'orphan':True})
            else: cur['bytes'].append(d); cur['tb'].append(tb)
    if cur: pkts.append(cur)
    return pkts

if __name__=='__main__':
    from collections import Counter
    for fn,ch,T0 in [('artifacts/extracted/10/scope-1.vcd','ch0',4900),('artifacts/extracted/10/scope-2.vcd','ch1',2450)]:
        coef,real=decode_all(fn,ch,T0)
        pkts=packets(real)
        print('====',fn,'frames',len(real),'pkts',len(pkts),'sizes',Counter(len(p['bytes']) for p in pkts))
        good=[p for p in pkts if len(p['bytes'])==16 and p['bytes'][0]==0xB7]
        print('good16',len(good))
        byt={}
        for p in good: byt.setdefault(p['bytes'][1],[]).append(p['bytes'][2])
        for typ,idxs in byt.items():
            print(f' type {typ:02X} n={len(idxs)} idx={idxs}')
