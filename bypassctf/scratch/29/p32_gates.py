import json
g=json.load(open('rec15_art1_0_gate-experiments.json'))
pr=g['period_range']; print("period_range",pr)
sched={}
for gg in g['gates']:
    obs=gg['observations']; faults=gg['faults']
    sols=[]
    for p in range(pr[0], pr[1]+1):
        for a in range(p):
            for s in range(1,p):
                mis=0
                for t,b in obs:
                    legal = 1 if ((t-a)%p) < s else 0
                    if legal!=b: mis+=1
                if mis==faults:
                    sols.append((p,a,s))
    print(gg['gate'],"faults",faults,"#solutions",len(sols),sols[:10])
    if len(sols)==1:
        sched[gg['gate']]=sols[0]
    else:
        sched[gg['gate']]=sols
print("SCHED:",sched)
json.dump(sched, open('p32_gate_sched.json','w'))
# format tag string
parts=[]
for tag in sorted(sched):
    p,a,s=sched[tag]
    parts.append(f"{tag}:{p},{a},{s}")
print("|".join(parts))
