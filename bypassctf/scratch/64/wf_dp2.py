import sys; sys.path.insert(0,"/home/thinh/.local/lib/python3.14/site-packages")
import numpy as np
from itertools import permutations
from wordfreq import top_n_list, zipf_frequency
nR=np.load('nR.npy')%4; A=np.load('A_aligned.npy')%4; D=((A-nR)%4)
M=23
def d4(nm,x,y):
    return {'id':(x,y),'r90':(M-y,x),'r180':(M-x,M-y),'r270':(y,M-x),'fh':(M-x,y),'fv':(x,M-y),'tp':(y,x),'at':(M-y,M-x)}[nm]
CORNERS=[((1,1),3),((22,1),2),((22,22),1),((1,22),0)]
def untr(t,nm,inv):
    tr=np.zeros((24,24),dtype=int)
    for y in range(24):
        for x in range(24):
            ox,oy=d4(nm,x,y); tr[y,x]=inv[int(t[oy,ox])]
    return tr
def core_rm(tr):
    out=[]
    for y in range(4,20):
        for x in range(4,20,4):
            v=[int(tr[y,x+i]) for i in range(4)]
            out.append((v[0]<<6)|(v[1]<<4)|(v[2]<<2)|v[3])
    return bytes(out)
def tile(k):
    r,c=map(int,k.split(',')); return D[72+24*r:72+24*r+24, 56+24*c:56+24*c+24]
def candsets(rec,pi,inv):
    dmap=[inv[pi[c]^2] for c in range(4)]
    out=[]
    for b in rec:
        cells=[(b>>6)&3,(b>>4)&3,(b>>2)&3,b&3]
        s=set()
        for S in range(16):
            v=[dmap[cells[i]] if (S>>i&1) else cells[i] for i in range(4)]
            s.add((v[0]<<6)|(v[1]<<4)|(v[2]<<2)|v[3])
        out.append(s)
    return out
words=top_n_list('en', 300000)
ZF={}
for w in words:
    w=w.lower()
    if w.isalpha() and len(w)>=2:
        z=zipf_frequency(w,'en')
        if z>=1.5: ZF[w]=z
for w in ['ciphertext','whitespace','ascii','compact','receipt','receipts','serial','serials','coordinates','contributions','unsigned','envelop','envelope','plaid','tepals','column','columns','brick','bricks','stone','stones','shift','minimum','total','vertical','horizontal','major','minor','concatenate','stream','material','bytes','array','wall','order','cost','costs','hex','hymn','datum','row','rows','key','keys','index','indexes','offset','offsets','coordinate','sum','values','value','width','height','grid','tile','tiles','apply','decode','encoded','read','write','left','right','top','bottom','north','south','east','west','first','second','last','next','previous','length','size','number','numbers']:
    z=zipf_frequency(w,'en')
    ZF[w]=max(z, 2.5)
PREF=set()
for w in ZF:
    for i in range(1,len(w)+1): PREF.add(w[:i])
def decode(candsets, sep_pen=0.15, word_bias=1.0):
    n=len(candsets)
    chars=[set(chr(x) for x in cs if 32<=x<127) for cs in candsets]
    dp=[-1e9]*(n+1); dp[0]=0; back=[None]*(n+1)
    for i in range(n):
        if dp[i]<-1e8: continue
        for c in chars[i]:
            if not c.isalpha():
                sc=dp[i]+sep_pen
                if sc>dp[i+1]: dp[i+1]=sc; back[i+1]=(i,c)
        stack=[(0,i,'')]  # score accumulates zipf
        # DFS over prefixes
        st=[('',i,0.0)]
        while st:
            pref,j,ws=st.pop()
            if j>=n: continue
            for c in chars[j]:
                if not c.isalpha(): continue
                w=pref+c
                if w in PREF:
                    if w in ZF and len(w)>=2:
                        sc=dp[i]+ (ZF[w]-0.5)*len(w)*word_bias
                        if sc>dp[i+len(w)]:
                            dp[i+len(w)]=sc; back[i+len(w)]=(i,w)
                    if len(w)<22: st.append((w,j+1,ws))
    if dp[n]<-1e8: return (-1e9,None)
    out=[]; k=n
    while k>0:
        i,tok=back[k]; out.append(tok); k=i
    out.reverse(); return (dp[n],''.join(out))
if __name__=='__main__':
    conf={'2,7':('fv',(1,2,3,0)),'3,9':('id',(0,1,2,3)),'3,8':('at',(1,2,3,0)),'2,0':('fh',(1,0,3,2)),'8,8':('r180',(1,0,3,2)),'9,0':('at',(1,2,0,3)),'1,5':('r90',(1,0,2,3)),'5,3':('fv',(1,0,3,2)),'2,1':('fh',(0,1,3,2)),'7,7':('r180',(1,2,0,3))}
    for k,(nm,pi) in conf.items():
        inv=[0]*4
        for v,pv in enumerate(pi): inv[pv]=v
        rec=core_rm(untr(tile(k),nm,inv))[10:64]
        cs=candsets(rec,pi,inv)
        sc,tx=decode(cs)
        print(k, round(sc,1), repr(tx))
