import random
exec(open('scratch/ch32/solve03.py').read().split('random.seed')[0])
p=65537
# test interp
random.seed(0)
trueF=[random.randrange(p) for _ in range(16)]
pts=[(x,poly_eval(trueF,x,p)) for x in random.sample(range(p),16)]
F=poly_interp([x for x,y in pts],[y for x,y in pts],p)
print('interp ok',F==trueF, len(F))
# synthetic composition
a=1234;b=5678
h=[0,b,a,1]
g=[random.randrange(p) for _ in range(6)]
# expand g(h)
powers=[[1]]
for k in range(1,6):
    prev=powers[-1]; nxt=[0]*(len(prev)+3)
    for i,c in enumerate(prev):
        for j,hc in enumerate(h): nxt[i+j]=(nxt[i+j]+c*hc)%p
    powers.append(nxt)
Fc=[0]*16
for k in range(6):
    for j,c in enumerate(powers[k]): Fc[j]=(Fc[j]+g[k]*c)%p
print('Fc len',len(Fc),[i for i,c in enumerate(Fc) if c])
res=try_decompose(Fc)
print('decomp',res, 'h',h,'g',g)
