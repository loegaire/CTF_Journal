import os, json, collections
base='/home/thinh/ctf/bypassctf/scratch/21'
card=json.load(open(base+'/seq21_mural-card.json'))
print("card",card)
tilefiles=sorted(f for f in os.listdir(base) if f.startswith('seq21_tiles_') and f.endswith('.ppm'))
print("ntiles",len(tilefiles))
def read_ppm(path):
    data=open(path,'rb').read()
    # parse P6 header
    assert data[:2]==b'P6'
    idx=2; vals=[]
    while len(vals)<3:
        while data[idx] in b' \t\r\n': idx+=1
        if data[idx:idx+1]==b'#':
            while data[idx] not in b'\r\n': idx+=1
            continue
        start=idx
        while data[idx] not in b' \t\r\n': idx+=1
        vals.append(int(data[start:idx]))
    idx+=1
    w,h,mx=vals
    pix=data[idx:idx+w*h*3]
    return w,h,pix
tiles={}
for f in tilefiles:
    tid=f[len('seq21_tiles_'):-4]
    w,h,pix=read_ppm(os.path.join(base,f))
    tiles[tid]=(w,h,pix)
print("tile dims",set((w,h) for w,h,_ in tiles.values()))
def px(pix,w,r,c):
    i=(r*w+c)*3
    return pix[i],pix[i+1],pix[i+2]
def edges_of(pix,w,h):
    # clockwise: top L->R, right T->B, bottom R->L, left B->T (non-corner 22)
    T=[px(pix,w,0,c) for c in range(1,w-1)]
    R=[px(pix,w,r,w-1) for r in range(1,h-1)]
    B=[px(pix,w,h-1,c) for c in range(w-2,0,-1)]
    L=[px(pix,w,r,0) for r in range(h-2,0,-1)]
    return {'top':T,'right':R,'bottom':B,'left':L}
def isdark(edge):
    return all(max(p)<=6 for p in edge)
darkcount=collections.Counter()
edata={}
for tid,(w,h,pix) in tiles.items():
    e=edges_of(pix,w,h)
    edata[tid]=e
    dk=tuple(side for side in ('top','right','bottom','left') if isdark(e[side]))
    darkcount[dk]+=1
print("dark edge patterns:")
for k,v in darkcount.most_common(20): print("  ",k,v)
# anchor
anchor=card['anchor']
print("anchor",anchor,"dark edges:",[s for s in ('top','right','bottom','left') if isdark(edata[anchor][s])])
# edge length
print("edge lens",{k:len(v) for k,v in edata[anchor].items()})
# color stats of dark edges
alldark=[p for tid,e in edata.items() for s in ('top','right','bottom','left') if isdark(e[s]) for p in e[s]]
print("num dark edges total",sum(1 for tid,e in edata.items() for s in ('top','right','bottom','left') if isdark(e[s])),"pixels",len(alldark),"max channel",max(max(p) for p in alldark))
