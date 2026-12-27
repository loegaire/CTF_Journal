import sys, bisect
from collections import deque
sys.path.insert(0,'scratch/10')
from vcd import parse_vcd

def load(fn,ch):
    names,ev=parse_vcd(fn)
    e=ev[ch]
    ts=[t for t,v in e]; vs=[int(v) for t,v in e]
    return ts,vs

def decode_frames(ts,vs,start_level,T0=4900):
    # transitions: index k where vs[k] != vs[k-1]
    trans=[(ts[k],vs[k],vs[k-1]) for k in range(1,len(ts)) if vs[k]!=vs[k-1]]
    def level(t):
        i=bisect.bisect_right(ts,t)-1
        return vs[i] if i>=0 else vs[0]
    # index candidate start edges: transitions to start_level
    cand=[t for t,v,p in trans if v==start_level]
    stop_level=1-start_level
    # find first candidate
    ci=0
    frames=[]
    U=T0
    # window of recent runs (dt, n) to estimate U
    hist=deque(maxlen=80)
    def update_U(dt):
        nonlocal U
        if dt<=0: return
        n=max(1,round(dt/U))
        if n<=12:
            hist.append((dt,n))
            if len(hist)>=10:
                # refit: median of dt/n
                vals=sorted(d/n for d,n in hist)
                U=vals[len(vals)//2]
    # iterate candidates
    pos=-1
    while ci < len(cand):
        s=cand[ci]
        if s < pos:
            ci+=1; continue
        # sample 11 bits
        bits=[level(int(round(s+(k+0.5)*U))) for k in range(11)]
        if bits[0]!=start_level or bits[10]!=stop_level:
            # update U from run before this transition? skip
            ci+=1; continue
        d=0
        for k in range(8):
            if bits[1+k]: d|=1<<k
        tb8=bits[9]
        frames.append((s,d,tb8,U))
        # advance position to just after stop bit midpoint
        pos=s+10.5*U
        # update U using the frame duration? Use transitions inside frame to refine U:
        # find last transition inside [s, s+11U] and compute ... skip; rely on run-based
        # update U from runs between this start and next start: handled by scanning transitions
        # update U using transitions within frame as run lengths
        # gather transitions in (s, s+11*U)
        i0=bisect.bisect_right(ts,s)
        # find first transition after this frame end - find next start candidate
        # update U: use transition spacing inside frame
        prev_t=s
        prev_v=start_level
        j=i0
        while j < len(ts) and ts[j] < s+11*U:
            dt=ts[j]-prev_t
            if dt>0 and vs[j]!=prev_v:
                update_U(dt)
            prev_t=ts[j]; prev_v=vs[j]
            j+=1
        while ci < len(cand) and cand[ci] < pos: ci+=1
    return frames

if __name__=='__main__':
    for fn,ch,T0 in [('artifacts/extracted/10/scope-1.vcd','ch0',4900),('artifacts/extracted/10/scope-2.vcd','ch1',2450)]:
        ts,vs=load(fn,ch)
        for start_level in (0,1):
            frames=decode_frames(ts,vs,start_level,T0)
            print(fn,ch,'start_level',start_level,'frames',len(frames))
            print(' first 24:',[(hex(d),tb) for s,d,tb,U in frames[:24]])
            print(' U range', round(min(U for s,d,tb,U in frames),1) if frames else None, round(max(U for s,d,tb,U in frames),1) if frames else None)
