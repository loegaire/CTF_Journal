import os, json, collections
base='/home/thinh/ctf/bypassctf/scratch/21'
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
    return [T,R,B,L]
tilefiles=sorted(f for f in os.listdir(base) if f.startswith('seq21_tiles_') and f.endswith('.ppm'))
pat=collections.Counter(); darkdefs=collections.Counter()
for f in tilefiles:
    tid=f[len('seq21_tiles_'):-4]
    w,h,im=read_ppm(os.path.join(base,f)); oe=edges_orig(im,w,h)
    def darkstats(e):
        mx=max(max(p) for p in e)
        mn=min(max(p) for p in e)
        avg=sum(max(p) for p in e)/len(e)
        return mx,mn,avg
    d=tuple(1 if all(max(p)<=6 for p in e) else 0 for e in oe)
    # alternative: mean <= 6
    d2=tuple(1 if sum(max(p) for p in e)/len(e)<=6 else 0 for e in oe)
    pat[d]+=1
    if d!=d2: print(tid,"dark-def differs",d,d2,[darkstats(e) for e in oe])
    # print edge max stats summary for edges near boundary
    for k,e in enumerate(oe):
        mx=max(max(p) for p in e); avg=sum(max(p) for p in e)/len(e)
        darkdefs[(mx<=6, avg<=6, mx<=10, avg<=10)]+=1
print("dark patterns (T,R,B,L):")
for k,v in pat.items(): print(k,v)
print(darkdefs)
# print tiles with any dark edge and their stats
for f in tilefiles:
    tid=f[len('seq21_tiles_'):-4]
    w,h,im=read_ppm(os.path.join(base,f)); oe=edges_orig(im,w,h)
    st=[]
    for e in oe:
        st.append((max(max(p) for p in e), round(sum(max(p) for p in e)/len(e),1)))
    if any(s[0]<=40 for s in st): print(tid, st)
