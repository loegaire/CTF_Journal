import sys
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import wordfreq

N=200000
wl=wordfreq.top_n_list('en', N)
freq={}
for i,w in enumerate(wl):
    w=w.lower()
    if w.isalpha() and w.isascii():
        if w not in freq: freq[w]=i
print('vocab',len(freq))
words=set(freq)

W3=[w for w in words if len(w)==10 and w[2]==w[6] and w[5]==w[7] and w[0]!=w[5] and len(set(w))>=7]
print('w3 candidates',len(W3))
# index 5-letter words by (w[0],w[1],w[4])
from collections import defaultdict
by3=defaultdict(list)   # lookup for w2 given (w[0],w[1],w[4])
W5=[w for w in words if len(w)==5]
for w in W5: by3[(w[0],w[1],w[4])].append(w)
W3L=[w for w in words if len(w)==3]
W3Lset=set(W3L)
# 6-letter words pattern: w[4]==w[5], others distinct
W6=[w for w in words if len(w)==6 and w[4]==w[5] and len(set(w[:4]))==4 and w[3] not in w[:3] and w[4] not in w[:4]]
print('w6 pattern candidates', len(W6), W6[:30])
by6=defaultdict(list)
for w in W6: by6[(w[3],w[4])].append(w)

sols=[]
for w3 in W3:
    a=w3[0]; s=w3[5]
    for w2 in by3.get((w3[2],w3[3],w3[4]),()):
        if len(set(w2))!=5: continue
        w4=w2[0]+w2[1]+w2[3]
        if w4 not in W3Lset: continue
        for w1 in by6.get((a,s),()):
            sols.append((w1,w2,w3,w4))
print('solutions (plain structure):',len(sols))
# score by sum of log freq rank
import math
scored=sorted((sum(math.log10(freq.get(x,1e9)+10) for x in sol), sol) for sol in sols)
for sc,sol in scored[:60]:
    print(round(sc,1), sol)
