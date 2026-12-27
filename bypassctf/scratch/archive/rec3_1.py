import json, z3
d=json.load(open('scratch/archive/folio03.json'))
c=d['cryptograms'][1]; o=c['observations'][0]['json']
n=o['size']; cages=o['cages']; givens=o['givens']
x=[z3.Int(f'x{i}') for i in range(n*n)]
s=z3.Solver()
for v in x: s.add(v>=1, v<=8)
for r in range(n):
    s.add(z3.Distinct([x[r*n+cc] for cc in range(n)]))
for cc in range(n):
    s.add(z3.Distinct([x[r*n+cc] for r in range(n)]))
for ca in cages:
    s.add(z3.Sum([x[i] for i in ca['cells']])==ca['sum'])
for cell,val in givens:
    s.add(x[cell]==val)
print('solving...')
r=s.check(); print('result',r)
if r==z3.sat:
    m=s.model(); vals=[m.eval(v).as_long() for v in x]
    ans=''.join(str(v) for v in vals)
    print('answer',ans)
    # uniqueness check
    s.add(z3.Or([x[i]!=vals[i] for i in range(n*n)]))
    print('second solution?',s.check())
    open('scratch/archive/rec3_1_answer.txt','w').write(ans)
