import sys, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch')
from notebook48 import load, page_decrypt

def solve_note16_wide(note, mech='A', vlim=5000, verbose=False):
    sj=[e for e in note['evidence'] if e['name']=='sensor.json'][0]['json']
    imp=sj['impulses']; T=len(imp); final_pos=sj['final_position']
    readings=sorted(sj['readings'],key=lambda r:r['tick'])
    ticks=[r['tick'] for r in readings]; sens=[r['sensor'] for r in readings]
    d_opts=sj['divisors']; k_opts=sj['clock_shifts']
    def stepA(x,v,d,t):
        v = v + imp[t] - (x//d); x = x + v
        return x,v
    def stepB(x,v,d,t):
        x = x + v; v = v + imp[t] - (x//d)
        return x,v
    step = stepA if mech=='A' else stepB
    def sim(x,v,d,t,n):
        for u in range(t,t+n): x,v=step(x,v,d,u)
        return x,v
    def back1(x1,v1,d,t):  # undo tick t (state after t -> state after t-1)
        if mech=='A':
            x0 = x1 - v1
            v0 = v1 - imp[t] + (x0//d)
        else:
            # B: x1 = x0+v0; v1 = v0 + imp[t] - (x1//d) -> v0 = v1 - imp[t] + (x1//d); x0 = x1 - v0
            v0 = v1 - imp[t] + (x1//d)
            x0 = x1 - v0
        return x0,v0
    def find_v(xp, vp_lo, t, n, xq, d):
        # all vp in [lo,hi] with sim(xp,vp,d,t,n)==xq; monotone nondecreasing in vp
        sols=[]
        lo,hi=vp_lo,vlim
        # check monotone bracket
        xl,_=sim(xp,lo,d,t,n); xh,_=sim(xp,hi,d,t,n)
        if xl>xq or xh<xq: return sols
        a,b=lo,hi
        while a<b:
            m=(a+b)//2
            xm,_=sim(xp,m,d,t,n)
            if xm<xq: a=m+1
            else: b=m
        # a is first vp with sim>=xq; collect while ==xq
        vp=a
        while vp<=vlim:
            xh,vh=sim(xp,vp,d,t,n)
            if xh==xq: sols.append((vp,vh)); vp+=1
            else: break
        return sols
    g=2
    for d in d_opts:
        for k in k_opts:
            for b in range(-600,601,2):
                anchors=[(t+k,(s-b)//g) if (s-b)%g==0 else None for t,s in zip(ticks,sens)]
                good=[i for i,a in enumerate(anchors) if a]
                if len(good)<25: continue
                for si in range(len(good)-1):
                    i0,i1=good[si],good[si+1]
                    p,xp=anchors[i0]; q,xq=anchors[i1]
                    n=q-p
                    if n<1 or n>6: continue
                    for vp,vh in find_v(xp,-vlim,p,n,xq,d):
                        # greedy forward
                        chain={i0:(p,xp,vp),i1:(q,xq,vh)}
                        cx,cq,cv=xq,q,vh; matches=2; gi=si; ok=True
                        while gi+1<len(good):
                            i2=good[gi+1]; t2,x2=anchors[i2]
                            n2=t2-cq
                            if n2<1 or n2>12: ok=False; break
                            sols=find_v(cx,-vlim,cq,n2,x2,d)
                            if sols:
                                v2=sols[0][1]
                                chain[i2]=(t2,x2,v2); matches+=1; cx,cq,cv=x2,t2,v2
                            else:
                                xh,vh=sim(cx,cv,d,cq,n2)
                                chain[None]=(t2,xh,vh); cx,cq,cv=xh,t2,vh
                            gi+=1
                        if matches<25: continue
                        # backward extension to tick 0
                        first=chain[i0]
                        bx,bt,bv=first[1],first[0],first[2]
                        x_init,v_init=bx,bv
                        for t in range(bt-1,-1,-1):
                            x_init,v_init=back1(x_init,v_init,d,t)
                        xf,vf=sim(cx,cv,d,cq,(T-1)-cq)
                        if verbose: print(f'cand d={d} k={k} b={b} matches={matches} x0={x_init} v0={v_init} final={xf} (want {final_pos})')
                        if xf==final_pos:
                            corrupt=sorted(t for t,s2 in zip(ticks,sens) if (s2-b)%g or True and False)
                            corrupt=[t for t,s2 in zip(ticks,sens) if (s2-b)%g]
                            return dict(mech=mech,d=d,k=k,g=g,bias=b,x0=x_init,v0=v_init,vf=vf,matches=matches)
    return None
