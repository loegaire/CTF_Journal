import os, numpy as np
from PIL import Image
D='scratch/54/page4/tiles'
def load(path):
    with open(path,'rb') as f:
        assert f.readline().strip()==b'P6'
        w,h=map(int,f.readline().split()); mx=int(f.readline())
        data=np.frombuffer(f.read(),dtype=np.uint8)
    return data.reshape(h,w,3)
names=sorted(os.listdir(D))
tiles={nm[:-4]: load(os.path.join(D,nm)) for nm in names}
def edges_of(img):
    return [img[0,1:23,:], img[1:23,23,:], img[23,1:23,:][::-1], img[1:23,0,:][::-1]]
def rot_cw(img,k): return np.rot90(img, -k)
# precompute oriented edge arrays
orient={}  # (tid,k) -> [top,right,bottom,left]
for tid,img in tiles.items():
    for k in range(4):
        orient[(tid,k)]=edges_of(rot_cw(img,k))
def is_dark(e): return e.max()<=6
TH=228
def dist(e1,e2):
    return int(np.abs(e1.astype(int)-e2[::-1].astype(int)).sum())
if __name__=='__main__':
    TH=228
    # For each oriented tile and side, list candidate neighbor orientations with dist<=TH and both non-dark
    # side directions: right neighbor uses edge index1 vs neighbor edge3; bottom neighbor uses edge2 vs neighbor edge0
    # left neighbor: neighbor edge1 vs self edge3 (i.e. candidate to left c has c.right vs self.left)
    # top neighbor: candidate edge2 vs self.edge0
    cand_right={}; cand_down={}; cand_left={}; cand_up={}
    keys=list(orient.keys())
    for key,es in orient.items():
        if any(is_dark(e) for e in es): 
            pass
        cand_right[key]=[]; cand_down[key]=[]; cand_left[key]=[]; cand_up[key]=[]
        for k2 in keys:
            if k2[0]==key[0]: continue
            es2=orient[k2]
            # right neighbor: es[1] vs es2[3]
            if not is_dark(es[1]) and not is_dark(es2[3]) and dist(es[1],es2[3])<=TH: cand_right[key].append(k2)
            if not is_dark(es[2]) and not is_dark(es2[0]) and dist(es[2],es2[0])<=TH: cand_down[key].append(k2)
            if not is_dark(es[3]) and not is_dark(es2[1]) and dist(es2[1],es[3])<=TH: cand_left[key].append(k2)
            if not is_dark(es[0]) and not is_dark(es2[2]) and dist(es2[2],es[0])<=TH: cand_up[key].append(k2)
    print("candidate degree stats:")
    for nm,dd in [('right',cand_right),('down',cand_down),('left',cand_left),('up',cand_up)]:
        degs=[len(v) for v in dd.values()]
        print(nm,"min",min(degs),"max",max(degs),"avg",sum(degs)/len(degs),"hist", {d:degs.count(d) for d in sorted(set(degs))})
    # anchor orientation options at UL: top dark and left dark
    anc=[k for k in range(4) if is_dark(orient[('LV93HWJS',k)][0]) and is_dark(orient[('LV93HWJS',k)][3])]
    print("anchor UL orientations:",anc)
    # corner/edge tile constraints: find candidate tiles for each boundary cell
    # print sample candidate counts for anchor at (0,0,k)
    k=anc[0]
    print("anchor right cands:",len(cand_right[('LV93HWJS',k)]), cand_right[('LV93HWJS',k)][:10])
    print("anchor down cands:",len(cand_down[('LV93HWJS',k)]), cand_down[('LV93HWJS',k)][:10])
