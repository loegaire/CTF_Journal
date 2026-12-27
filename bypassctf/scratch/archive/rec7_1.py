import json
d=json.load(open('scratch/archive/folio07.json'))
c=d['cryptograms'][1]; o=c['observations'][0]['json']
syms=o['symbols']; terms=o['terminals']; leaf=o['leaf_costs']; rules=o['rules']; root=o['root']
n=len(terms)
# dedupe rules by (P,L,R) keep min cost
rmap={}
for P,L,R,cost in rules:
    k=(P,L,R)
    if k not in rmap or cost<rmap[k]: rmap[k]=cost
rules2=[(P,L,R,cost) for (P,L,R),cost in rmap.items()]
# group by (P)
# dp[i][j] dict nt -> (cost, tree)
dp={}
for i in range(n):
    dp[(i,i+1)]={}
    for nt in syms:
        dp[(i,i+1)][nt]=(leaf[nt][terms[i]], f"{nt}({terms[i]})")
for length in range(2,n+1):
    for i in range(0,n-length+1):
        j=i+length
        best={}
        for k in range(i+1,j):
            Lmap=dp.get((i,k)); Rmap=dp.get((k,j))
            if not Lmap or not Rmap: continue
            for P,L,R,cost in rules2:
                if L in Lmap and R in Rmap:
                    cc=cost+Lmap[L][0]+Rmap[R][0]
                    tree=f"{P}({Lmap[L][1]},{Rmap[R][1]})"
                    cur=best.get(P)
                    if cur is None or cc<cur[0] or (cc==cur[0] and tree<cur[1]):
                        best[P]=(cc,tree)
        dp[(i,j)]=best
res=dp.get((0,n),{}).get(root)
print('result',res[0] if res else None)
if res:
    cost,tree=res
    ans=f"{cost}|{tree}"
    print('ANSWER',ans)
    open('scratch/archive/rec7_1_answer.txt','w').write(ans)
    # verify tree parses
    def parse_check(s):
        # recursive descent: NT '(' (terminal digits or tree ',' tree) ')'
        pos=0
        def parse():
            nonlocal pos
            nt=s[pos]; pos+=1
            assert s[pos]=='('; pos+=1
            start=pos
            while pos<len(s) and s[pos].isdigit(): pos+=1
            if pos>start:
                term=int(s[start:pos])
                assert s[pos]==')'; pos+=1
                return (nt,term)
            l=parse(); assert s[pos]==','; pos+=1; r=parse(); assert s[pos]==')'; pos+=1
            return (nt,l,r)
        t=parse(); assert pos==len(s); return t
    try:
        t=parse_check(tree); print('tree syntax OK, root',t[0])
    except Exception as e:
        print('tree syntax error',e)
    # compute cost of parsed tree to confirm
    def calc(t):
        if len(t)==2:
            nt,term=t; return leaf[nt][term]
        nt,l,r=t; return rmap[(nt,l[0],r[0])]+calc(l)+calc(r)
    print('tree recomputed cost',calc(t))
    # verify covers terminals in order
    leaves=[]
    def getleaves(t):
        if len(t)==2: leaves.append(t[1])
        else: getleaves(t[1]); getleaves(t[2])
    getleaves(t); print('leaves match',leaves==terms)
