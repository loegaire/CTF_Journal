import os, json, collections
base='/home/thinh/ctf/bypassctf/scratch/21'
card=json.load(open(base+'/seq21_mural-card.json'))
threshold=card['threshold']
def read_ppm(path):
    data=open(path,'rb').read(); idx=2; vals=[]
    while len(vals)<3:
        while data[idx] in b' \t\r\n': idx+=1
        start=idx
        while data[idx] not in b' \t\r\n': idx+=1
        vals.append(int(data[start:idx]))
    idx+=1
    w,h,mx=vals
    return w,h,data[idx:idx+w*h*3]
def px(im,w,r,c):
    i=(r*w+c)*3; return im[i],im[i+1],im[i+2]
def edges_orig(im,w,h):
    T=[px(im,w,0,c) for c in range(1,w-1)]
    R=[px(im,w,r,w-1) for r in range(1,h-1)]
    B=[px(im,w,h-1,c) for c in range(w-2,0,-1)]
    L=[px(im,w,r,0) for r in range(h-2,0,-1)]
    return [T,R,B,L]  # order: top,right,bottom,left
tilefiles=sorted(f for f in os.listdir(base) if f.startswith('seq21_tiles_') and f.endswith('.ppm'))
tiles={}; orig={}
for f in tilefiles:
    tid=f[len('seq21_tiles_'):-4]
    w,h,im=read_ppm(os.path.join(base,f)); tiles[tid]=(w,h,im)
    orig[tid]=edges_orig(im,w,h)
def dark(e): return all(max(p)<=6 for p in e)
def rot_edges(oe,k):
    # sides order [T,R,B,L]; k cw: new [T,R,B,L] = [L,T,R,B] for k=1 etc.
    T,R,B,L=oe
    if k==0: return [T,R,B,L]
    if k==1: return [L,T,R,B]
    if k==2: return [B,L,T,R]
    if k==3: return [R,B,L,T]
def dist(e1,e2):
    # sum abs channel diff after reversing second
    s=0
    for i in range(22):
        a=e1[i]; b=e2[21-i]
        s+=abs(a[0]-b[0])+abs(a[1]-b[1])+abs(a[2]-b[2])
    return s
# classify tiles by number of dark edges
by_n=collections.defaultdict(list)
for tid,oe in orig.items():
    by_n[sum(1 for e in oe if dark(e))].append(tid)
print("dark count classes:",{k:len(v) for k,v in by_n.items()})
# compatibility counts for non-dark oriented edges
# for every (tid,k) get edges; for right edge of cell A vs left edge of cell B
oriented={}
for tid in orig:
    for k in range(4):
        e=rot_edges(orig[tid],k)
        oriented[(tid,k)]=e
print("n oriented",len(oriented))
# count compat: for each (tid,k) right non-dark edge, how many (tid2,k2) left non-dark within threshold
cnts=[]
for (t,k),e in oriented.items():
    if dark(e[1]): continue
    c=0
    for (t2,k2),e2 in oriented.items():
        if t2==t: continue
        if dark(e2[3]): continue
        if dist(e[1],e2[3])<=threshold: c+=1
    cnts.append(c)
print("right->left compat count distribution (oriented, non-dark):",collections.Counter(cnts))
# also raw distance distribution: for all pairs of non-dark oriented edges, fraction within threshold
# sample stats
import random
random.seed(0)
alld=[dist(e[1],e2[3]) for (t,k),e in oriented.items() for (t2,k2),e2 in oriented.items() if t!=t2 and not dark(e[1]) and not dark(e2[3])]
print("sample distances min/median/max:",min(alld),sorted(alld)[len(alld)//2],max(alld),"frac<=thr",sum(1 for d in alld if d<=threshold)/len(alld))
