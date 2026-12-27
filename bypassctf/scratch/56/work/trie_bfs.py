import sys
pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
N=len(pat)
words=set()
for line in open('/usr/share/dict/words',errors='ignore'):
    w=line.strip().lower()
    if w.isascii() and w.isalpha(): words.add(w)
for line in open('/home/thinh/.local/share/seclists/Miscellaneous/Words/Moby-Project/Moby-Words-II/SINGLE.TXT',errors='ignore'):
    w=line.strip().lower()
    if w.isascii() and w.isalpha() and len(w)<=14: words.add(w)
print('vocab',len(words), flush=True)
# trie
trie={}  # node -> dict letter->node ; node 0 root
nodes=[{}]
end=set()
for w in words:
    cur=0
    for ch in w:
        nxt=nodes[cur].get(ch)
        if nxt is None:
            nxt=len(nodes); nodes.append({}); nodes[cur][ch]=nxt
        cur=nxt
    end.add(cur)
print('nodes',len(nodes), flush=True)

def expand(i, asg):
    # returns list of (word, new_asg)
    out=[]
    used=set(x for x in asg if x)
    stack=[(0, '', list(asg), set(used))]
    # iterative DFS on trie
    def rec(node, s, na, nu):
        k=len(s)
        if node in end and k>=2 and i+k<=N:
            out.append((s, tuple(na)))
        if i+k>=N or k>=14: return
        c=pat[i+k]
        for ch,child in nodes[node].items():
            if na[c] is not None:
                if na[c]!=ch: continue
                rec(child, s+ch, na, nu)
            else:
                if ch in nu: continue
                na2=list(na); na2[c]=ch
                rec(child, s+ch, na2, nu|{ch})
    rec(0,'',list(asg),set(used))
    return out

def run(prefix):
    asg=[None]*14
    for c,ch in enumerate(prefix): asg[c]=ch
    front={(len(prefix), tuple(asg)): (prefix,)}
    sols=[]
    for step in range(12):
        nxt={}
        for (i,a),path in front.items():
            for w,na in expand(i,a):
                key=(i+len(w), na)
                if key not in nxt: nxt[key]=path+(w,)
            # underscore token
            c=pat[i]
            if a[c] is None and '_' not in a:
                na=list(a); na[c]='_'; key=(i+1, tuple(na))
                if key not in nxt: nxt[key]=path+('_',)
            elif a[c]=='_':
                key=(i+1, a)
                if key not in nxt: nxt[key]=path+('_',)
        front=nxt
        done={k:v for k,v in front.items() if k[0]==N}
        print(prefix,'step',step,'states',len(front),'done',len(done), flush=True)
        for k,v in list(done.items())[:15]: print('  SOL:',' '.join(v))
        sols+=list(done.values())
        if len(front)>400000: print('too many'); break
        if not front: break
    return sols
print('=== no prefix'); run('')
print('=== bypass'); run('bypass')
print('=== bypassed'); run('bypassed')
