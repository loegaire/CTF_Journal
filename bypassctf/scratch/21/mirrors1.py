import json, itertools, collections
bench=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq10_bench.json'))
mir=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq10_mirrors.json'))
tests=bench['register_tests']; rf=bench['register_faults']; cal=bench['tag_calibration']; tf=bench['tag_faults']; lo,hi=bench['prime_interval']
print("tests",len(tests),"faults",rf,"cal",len(cal),"tagfaults",tf,"interval",lo,hi)
def isprime(n):
    if n<2: return False
    for q in (2,3,5,7,11,13,17,19,23,29,31,37):
        if n%q==0: return n==q
    d=n-1; r=0
    while d%2==0: d//=2; r+=1
    for a in (2,3,5,7,11,13,17,19,23,29,31,37):
        x=pow(a,d,n)
        if x in (1,n-1): continue
        for _ in range(r-1):
            x=x*x%n
            if x==n-1: break
        else: return False
    return True
primes=[p for p in range(lo,hi+1) if isprime(p)]
print("num primes in interval",len(primes))
good=[]
for p in primes:
    cnt=sum(1 for a,b,c,r in tests if (a*b+c)%p==r%p)
    if cnt>=len(tests)-rf-1:
        good.append((p,cnt))
print("prime candidates (count>=15):",good)
p=[x for x in good if x[1]==len(tests)-rf]
print("exact count",len(tests)-rf,"candidates:",p)
if not p:
    good.sort(key=lambda x:-x[1]); print("top",good[:5])
