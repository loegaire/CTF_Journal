import sys, math
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import wordfreq
from collections import defaultdict

vocab={}
for w in wordfreq.top_n_list('en', 300000):
    w=w.lower()
    if w.isalpha() and w.isascii(): vocab.setdefault(w,1)
for path in ['/usr/share/dict/words','/home/thinh/.local/share/seclists/Miscellaneous/Words/Moby-Project/Moby-Words-II/SINGLE.TXT']:
    try:
        for line in open(path,errors='ignore'):
            w=line.strip().lower()
            if w.isalpha() and w.isascii(): vocab.setdefault(w,0)
    except Exception as e: print('skip',path,e)
print('vocab',len(vocab))

W6=[w for w in vocab if len(w)==6 and w[4]==w[5] and len(set(w))==5]
W5=[w for w in vocab if len(w)==5 and len(set(w))==5]
W3=set(w for w in vocab if len(w)==3 and len(set(w))==3)
W10=[w for w in vocab if len(w)==10]
print('W6',len(W6),'W5',len(W5),'W3',len(W3),'W10',len(W10))
by5=defaultdict(list)
for w in W5: by5[(w[0],w[1],w[4])].append(w)
by6=defaultdict(list)
for w in W6: by6[(w[3],w[4])].append(w)

sols=[]
for w3 in W10:
    # classes: a=w3[0], w=w3[1], x=w3[2], d=w3[3], v=w3[4], s=w3[5], x=w3[6], s=w3[7], f=w3[8], g=w3[9]
    if w3[2]!=w3[6] or w3[5]!=w3[7]: continue
    cl=[w3[0],w3[1],w3[2],w3[3],w3[4],w3[5],w3[8],w3[9]]
    if len(set(cl))!=8: continue   # 8 distinct classes a,w,x,d,v,s,f,g
    for w2 in by5.get((w3[2],w3[3],w3[4]),()):
        w4=w2[0]+w2[1]+w2[3]
        if w4 not in W3: continue
        for w1 in by6.get((w3[0],w3[5]),()):
            sols.append((w1,w2,w3,w4))
print('solutions',len(sols))
# score: known frequency words
def sc(sol):
    return sum(math.log10(wordfreq.word_frequency(w,'en')*1e6+2) for w in sol)
sols.sort(key=lambda s:-sc(s))
for s in sols[:40]:
    print(round(sc(s),2), s)
