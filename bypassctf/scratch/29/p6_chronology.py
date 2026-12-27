import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, itertools, zlib
from chainlib import parse_record
plain=open('chunk4_plain.bin','rb').read()
title,arts=parse_record(4,plain)
obs=arts[0]['obs'][0]['json']
events=obs['events']; prec=[tuple(p) for p in obs['precedence']]; groups=obs['groups']; crc=obs['order_crc32']
print("events",len(events),"prec",len(prec),"groups",len(groups),"crc",crc)
# verify blocks
for gi,g in enumerate(groups):
    mem=sorted(g['members'])
    base=4*gi
    need=g['weighted']-base*10
    cands=[]
    for perm in itertools.permutations(range(4)):
        # perm[i] = p for member i (sorted order), ranks 1..4
        s=sum((i+1)*perm[i] for i in range(4))
        if s==need: cands.append(perm)
    print(gi,"members",mem,"need Σrank*p",need,"cands",len(cands), cands[:6])
# build group candidates as ordered lists (positions base..base+3 -> member)
groups_cands=[]
for gi,g in enumerate(groups):
    mem=sorted(g['members']); base=4*gi; need=g['weighted']-base*10
    cands=[]
    for perm in itertools.permutations(range(4)):
        if sum((i+1)*perm[i] for i in range(4))==need:
            order=[None]*4
            for i,p in enumerate(perm): order[p]=mem[i]
            cands.append(order)
    groups_cands.append(cands)
idx={e:i for i,e in enumerate(events)}
# precedence check helper
prec_set=set(prec)
def consistent(order_so_far):
    pos={e:i for i,e in enumerate(order_so_far)}
    for a,b in prec:
        if a in pos and b in pos and not (pos[a]<pos[b]):
            return False
    return True
sols=[]
def dfs(gi, cur):
    if gi==6:
        s=",".join(cur)
        if zlib.crc32(s.encode())&0xffffffff == crc:
            sols.append(list(cur))
        return
    for cand in groups_cands[gi]:
        nxt=cur+cand
        if consistent(nxt):
            dfs(gi+1, nxt)
dfs(0, [])
print("solutions:", len(sols))
for s in sols[:5]:
    print(",".join(s))
    h=zlib.crc32(",".join(s).encode())&0xffffffff
    print("crc", h, h==crc)
if sols:
    ans=",".join(sols[0]); open('p6_chronology_ans.txt','w').write(ans)
