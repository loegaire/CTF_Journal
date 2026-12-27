import json, collections, numpy as np
s=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq16_sensor.json'))
imp=s['impulses']; target=s['final_position']; readings=s['readings']; ncorr=s['corrupt_count']
want=len(readings)-ncorr
x0b=s['initial_x_bounds']; v0b=s['initial_v_bounds']; divs=s['divisors']
ksh=s['clock_shifts']; gains=s['gain_options']; bb=s['bias_bounds']; fvb=s['final_velocity_bounds']
hits=[]
for d in range(divs[0],divs[1]+1):
    for x0 in range(x0b[0],x0b[1]+1):
        for v0 in range(v0b[0],v0b[1]+1):
            x=x0;v=v0; pos=[]
            for t in range(len(imp)):
                v=v+imp[t]-(x//d); x=x+v; pos.append(x)
            if x!=target: continue
            if not (fvb[0]<=v<=fvb[1]): continue
            hits.append((d,x0,v0,v,pos))
print("survivors:",len(hits))
cands=[]
for (d,x0,v0,fv,pos) in hits:
    for k in range(ksh[0],ksh[1]+1):
        pts=[r['tick']+k for r in readings]
        if min(pts)<0 or max(pts)>=len(imp): continue
        ps=[pos[i] for i in pts]
        for g in gains:
            vals=[r['sensor']-g*p for r,p in zip(readings,ps)]
            cnt=collections.Counter(vals)
            b,c=cnt.most_common(1)[0]
            if c==want and bb[0]<=b<=bb[1]:
                mism=[readings[i]['tick'] for i in range(len(readings)) if readings[i]['sensor']!=g*ps[i]+b]
                cands.append((d,x0,v0,fv,k,g,b,mism))
                print("CAND d",d,"x0",x0,"v0",v0,"fv",fv,"k",k,"g",g,"b",b,"mism",sorted(mism))
print("candidates:",len(cands))
for c in cands:
    d,x0,v0,fv,k,g,b,mism=c
    ans=f"{x0},{v0},{d},{fv},{k},{g},{b}|"+','.join(map(str,sorted(mism)))
    print("ANSWER:",ans)
    open('/home/thinh/ctf/bypassctf/scratch/21/seq16_pendulum_answer.txt','w').write(ans)
