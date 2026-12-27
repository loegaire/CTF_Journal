import sys, bisect
sys.path.insert(0,'scratch/10')
from vcd import parse_vcd

def make_level(events):
    # events: list of (t, val '0'/'1')
    ts=[t for t,v in events]; vs=[int(v) for t,v in events]
    def level(t):
        i=bisect.bisect_right(ts,t)-1
        if i<0: return vs[0]
        return vs[i]
    def edges_after(t):
        i=bisect.bisect_left(ts,t)
        return [(ts[j],vs[j]) for j in range(i,len(ts))]
    return level, edges_after, ts, vs

def decode(events, T, idle, maxframes=100000, tlimit=None):
    level, edges_after, ts, vs = make_level(events)
    frames=[]
    # start searching from first edge that changes away from idle
    # find first edge where new val != idle
    starts=[]
    # collect candidate start edges: transitions to != idle
    prev = vs[0]
    for k in range(1,len(ts)):
        if vs[k]!=idle and vs[k-1]==idle:
            starts.append(ts[k])
    pos=0
    si=0
    # iterate: pick next start edge >= pos
    while si < len(starts):
        s=starts[si]
        # if s < pos, skip
        if s < pos:
            si+=1; continue
        # sample
        bits=[level(int(round(s+(0.5+k)*T))) for k in range(11)]
        # bits[0] should be start = 1-idle; bits[10] should be idle
        if bits[10]!=idle:
            si+=1; continue
        data=0
        for k in range(8):
            if bits[1+k]: data |= 1<<k
        tb8=bits[9]
        frames.append((s,data,tb8,bits))
        pos=s+11*T*0.9
        # advance si to first start >= pos
        while si < len(starts) and starts[si] < pos: si+=1
        if tlimit and s>tlimit: break
        if len(frames)>=maxframes: break
    return frames

def summarize(fn,ch,T,idle):
    names,ev=parse_vcd(fn)
    frames=decode(ev[ch],T,idle)
    print(f'{fn} {ch} T={T} idle={idle}: frames={len(frames)}')
    print(' first 40:', [(hex(d),tb) for s,d,tb,b in frames[:40]])
    # packets
    pk=[]; cur=[]
    for s,d,tb,b in frames:
        if tb==1:
            if cur: pk.append(cur)
            cur=[(d,tb)]
        else:
            cur.append((d,tb))
    if cur: pk.append(cur)
    print(' packet count',len(pk),'sizes',[len(p) for p in pk[:20]], '...')
    for i,p in enumerate(pk[:6]):
        print('  pkt',i,' '.join(f'{d:02X}' for d,tb in p))
    return frames,pk

if __name__=='__main__':
    for T in [4.8,4.9,5.0,5.1,5.2,5.33,5.4,5.5]:
        try:
            summarize('artifacts/extracted/10/scope-1.vcd','ch0',T,0)
        except Exception as e:
            print('err',e)
        print('---')
