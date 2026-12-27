import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, hashlib
from chainlib import parse_record
plain=open('chunk7_plain.bin','rb').read()
title,arts=parse_record(7,plain)
obs=arts[1]['obs'][0]['json']
base=obs['base']; moves=obs['moves']; readings=obs['observations']
H=len(base); W=len(base[0]); target=obs['answer_sha256']
print("grid",H,W,"moves",len(moves),"readings",len(readings))
DIRS={0:(-1,0),1:(0,1),2:(1,0),3:(0,-1)}  # N,E,S,W  (dy,dx)
cands=[]
for rot in range(4):
    for s in (1,-1):
        mp={i:(rot+s*i)%4 for i in range(4)}
        for sy in range(H):
            for sx in range(W):
                y,x=sy,sx
                bad=0
                ok=True
                if base[y][x]!=readings[0]: bad+=1
                for k,m in enumerate(moves):
                    dy,dx=DIRS[mp[m]]
                    y+=dy; x+=dx
                    if not (0<=y<H and 0<=x<W): ok=False; break
                    if base[y][x]!=readings[k+1]: bad+=1
                    if bad>7: ok=False; break
                if ok and bad==7:
                    cands.append((rot,s,(sx,sy),(x,y)))
print("candidates:", len(cands))
for c in cands[:20]: print("  ",c)
# try sha formats
for rot,s,st,en in cands:
    for fmt in [f"{st[0]},{st[1]}|{en[0]},{en[1]}", f"{st[0]}.{st[1]}|{en[0]}.{en[1]}", f"{st[0]} {st[1]}|{en[0]} {en[1]}"]:
        if hashlib.sha256(fmt.encode()).hexdigest()==target:
            print("SHA MATCH:", fmt); open('p13_walking_ans.txt','w').write(fmt)
