import sys, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch')
from notebook48 import load, page_decrypt

def solve_note16(note, verbose=False):
    sj=[e for e in note['evidence'] if e['name']=='sensor.json'][0]['json']
    imp=sj['impulses']; T=len(imp); final_pos=sj['final_position']
    readings=sj['readings']; g_opts=sj['gain_options']
    d_opts=sj['divisors']; k_opts=sj['clock_shifts']
    ticks=[r['tick'] for r in readings]; sens=[r['sensor'] for r in readings]
    from collections import Counter
    g=max(g_opts, key=lambda gg: Counter(s%gg for s in sens).most_common(1)[0][1])
    if verbose: print('gain:', g)
    def simulate(x,v,d,t,n):
        for u in range(t,t+n):
            v = v + imp[u] - (x//d)
            x = x + v
        return x,v
    def back_step(x1,v1,d,t):
        # undo tick t: v1 = v_t+1, x1 = x_t+1
        x0 = x1 - v1
        v0 = v1 - imp[t] + (x0//d)
        return x0,v0
    def back_extend(x,v,d,t_start,n):
        # from state after tick t_start-1 ... walk back n ticks: state after tick (t_start - 1 - i)
        x0,v0=x,v
        for t in range(t_start-1, t_start-1-n, -1):
            x0,v0=back_step(x0,v0,d,t)
        return x0,v0
    for d in d_opts:
        for k in k_opts:
            for b in range(-600,601,2):
                anchors=[]
                for t,s in zip(ticks,sens):
                    num=s-b
                    anchors.append((t+k, num//g) if num%g==0 else None)
                good=[i for i,a in enumerate(anchors) if a]
                if len(good)<25: continue
                # seed on consecutive good pairs
                for si in range(len(good)-1):
                    i0,i1=good[si],good[si+1]
                    p,xp=anchors[i0]; q,xq=anchors[i1]
                    n=q-p
                    if n<1 or n>6: continue
                    seed=None
                    for vp in range(-700,701):
                        xh,vh=simulate(xp,vp,d,p,n)
                        if xh==xq:
                            seed=(vp,vh); break
                        if xh>xq: break
                    if seed is None: continue
                    # extend greedily forward
                    chain=[(i0,p,xp,seed[0]),(i1,q,xq,seed[1])]
                    cx,cq,cv=xq,q,seed[1]
                    matches=2; skips=0
                    gi=si+1
                    ok=True
                    while gi+1<len(good):
                        i2=good[gi+1]
                        t2,x2=anchors[i2]
                        n2=t2-cq
                        if n2<1 or n2>12: ok=False; break
                        xh,vh=simulate(cx,cv,d,cq,n2)
                        if xh==x2:
                            chain.append((i2,t2,x2,vh)); matches+=1
                            cx,cq,cv=x2,t2,vh
                            skips=0
                        else:
                            skips+=1
                            if skips>3: ok=False; break
                            # treat anchor i2 as corrupt: adopt simulated state, mark skip
                            chain.append((None,t2,xh,vh))
                            cx,cq,cv=xh,t2,vh
                        gi+=1
                    if not ok or matches<25: continue
                    # forward to terminal tick T-1
                    xf,vf=simulate(cx,cv,d,cq,(T-1)-cq)
                    if xf!=final_pos: continue
                    # backward to tick 0 (state after tick -1 = initial)
                    x_init,v_init=back_extend(chain[0][2],chain[0][3],d,chain[0][1], chain[0][1]+1)
                    # chain[0] state is AFTER tick p => back to before tick 0: n = p+1 steps
                    if not (-150<=x_init<=150 and -50<=v_init<=50): continue
                    if verbose: print(f'SOLVED d={d} k={k} b={b} matches={matches} x0={x_init} v0={v_init} vf={vf}')
                    corrupt=sorted(ticks[i] for i in range(len(ticks)) if i not in {c[0] for c in chain if c[0] is not None})
                    return dict(d=d,k=k,g=g,bias=b,x0=x_init,v0=v_init,vf=vf,corrupt=corrupt,matches=matches)
    return None
