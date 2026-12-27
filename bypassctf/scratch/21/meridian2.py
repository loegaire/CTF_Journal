import json, collections, math
cp=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq4_control-points.json'))
sv=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq4_surveys.json'))
ties=cp['ties']; stations=sv['stations']; limit=sv['limit']; valid_ranges=sv['valid_ranges']
# transforms found
T={'A':((0,-1,1,0),2,(310,-411)), 'B':((1,0,0,-1),3,(-172,733)), 'C':((0,1,-1,0),1,(540,216))}
def to_global(frame,loc):
    M,k,tr=T[frame]; a,b,c,d=M; x,y=loc
    return (k*(a*x+b*y)+tr[0], k*(c*x+d*y)+tr[1])
# corrupted control points
good_cp=set()
for t in ties:
    gx,gy=to_global(t['frame'],t['local'])
    if [gx,gy]==t['global']: good_cp.add(t['id'])
bad_cp=sorted(t['id'] for t in ties if t['id'] not in good_cp)
print("good cp",len(good_cp),"bad cp",len(bad_cp),bad_cp)
# global stations
gst=[]
for s in stations:
    gx,gy=to_global(s['frame'],s['local'])
    gst.append((s['id'],gx,gy,s['square_range']))
# enumerate integer points per circle
count=collections.Counter()
for sid,gx,gy,r in gst:
    maxu=math.isqrt(r)
    for u in range(-maxu,maxu+1):
        v2=r-u*u
        v=math.isqrt(v2)
        if v*v!=v2: continue
        if v==0:
            count[(gx+u,gy)]+=1
        else:
            count[(gx+u,gy+v)]+=1
            count[(gx+u,gy-v)]+=1
print("distinct candidate points",len(count))
# top points with counts
top=count.most_common(15)
for (pt,c) in top:
    inside=(abs(pt[0])<=limit and abs(pt[1])<=limit)
    print("point",pt,"count",c,"inside limit",inside)
# find points with count==valid_ranges and inside limit
cands=[(pt,c) for pt,c in count.items() if c==valid_ranges and abs(pt[0])<=limit and abs(pt[1])<=limit]
print("candidates with exactly",valid_ranges,"and inside limit:",cands)
# if none, widen
if not cands:
    cands=[(pt,c) for pt,c in count.items() if c>=19]
    print("wider:",sorted(cands,key=lambda x:-x[1])[:10])
