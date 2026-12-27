import sys
sys.path.insert(0,'scratch/10')
from uart_pll import load,decode_frames

def get_packets(fn,ch,T0):
    ts,vs=load(fn,ch)
    frames=decode_frames(ts,vs,1,T0)  # captured start_level=1 (inverted line)
    # convert to real values
    real=[]
    for s,d,tb,U in frames:
        real.append((s,(~d)&0xFF,1-tb,U))
    # group packets: header tb8=1 (real)
    pkts=[]; cur=None
    for i,(s,d,tb,U) in enumerate(real):
        if tb==1:
            if cur is not None: pkts.append(cur)
            cur={'start':s,'bytes':[d],'tb':[tb]}
        else:
            if cur is None:
                pkts.append({'start':s,'bytes':[d],'tb':[tb],'orphan':True})
            else:
                cur['bytes'].append(d); cur['tb'].append(tb)
    if cur: pkts.append(cur)
    return real,pkts

if __name__=='__main__':
    for fn,ch,T0 in [('artifacts/extracted/10/scope-1.vcd','ch0',4900),('artifacts/extracted/10/scope-2.vcd','ch1',2450)]:
        real,pkts=get_packets(fn,ch,T0)
        print('=====',fn,'frames',len(real),'pkts',len(pkts))
        from collections import Counter
        print('packet sizes',Counter(len(p['bytes']) for p in pkts))
        for i,p in enumerate(pkts[:8]):
            print(i, f"t={p['start']/1e6:.2f}ms", ' '.join(f'{b:02X}' for b in p['bytes']))
        print('headers', Counter(p['bytes'][0] for p in pkts))
