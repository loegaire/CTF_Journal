import json, collections, time
s=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq16_sensor.json'))
imp=s['impulses']; final_pos=s['final_position']; fvb=s['final_velocity_bounds']
x0b=s['initial_x_bounds']; v0b=s['initial_v_bounds']; divs=s['divisors']
ksh=s['clock_shifts']; gains=s['gain_options']; bb=s['bias_bounds']; ncorr=s['corrupt_count']
readings=s['readings']; want=len(readings)-ncorr
print("imp len",len(imp),"final_pos",final_pos,"readings",len(readings),"want",want)
print("tick range",min(r['tick'] for r in readings),max(r['tick'] for r in readings))
print("x0 bounds",x0b,"v0",v0b,"divs",divs,"ksh",ksh,"gains",gains,"bias",bb)
t0=time.time()
survivors=[]
for d in divs:
    for x0 in range(x0b[0],x0b[1]+1):
        for v0 in range(v0b[0],v0b[1]+1):
            x=x0; v=v0; pos=[0]*len(imp)
            for t in range(len(imp)):
                v = v + imp[t] - (x//d)
                x = x + v
                pos[t]=x
            if x!=final_pos: continue
            if not (fvb[0]<=v<=fvb[1]): continue
            survivors.append((d,x0,v0,v,pos))
print("survivors after final pos filter:",len(survivors),"time",round(time.time()-t0,2))
cands=[]
for d,x0,v0,fv,pos in survivors:
    for k in range(ksh[0],ksh[1]+1):
        # check index bounds
        pts=[r['tick']+k for r in readings]
        if min(pts)<0 or max(pts)>=len(imp): continue
        ps=[pos[i] for i in pts]
        for g in gains:
            cnt=collections.Counter(r['sensor']-g*p for r,p in zip(readings,ps))
            b,c=cnt.most_common(1)[0]
            if c>=want and bb[0]<=b<=bb[1]:
                mism=[readings[i]['tick'] for i in range(len(readings)) if readings[i]['sensor']!=g*ps[i]+b]
                cands.append((x0,v0,d,fv,k,g,b,mism))
                print("CAND",x0,v0,d,fv,k,g,b,"mismatches",len(mism))
print("total candidates:",len(cands))
