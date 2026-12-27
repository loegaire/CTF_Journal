import json, hashlib, itertools
d=json.load(open('scratch/archive/folio07.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
p=o['p']; probes=o['probes']; terminal=o['terminal']; want=o['answer_sha256']
print('p',p,'probes',len(probes),'len',len(probes[0]),'terminal',len(terminal),'sha',want)
def solvefl(A,b,p):
    N=len(A); M=[A[i][:]+[b[i]%p] for i in range(N)]
    for col in range(N):
        pv=next((i for i in range(col,N) if M[i][col]%p),None)
        if pv is None: return None
        M[col],M[pv]=M[pv],M[col]
        inv=pow(M[col][col],-1,p); M[col]=[(v*inv)%p for v in M[col]]
        for i in range(N):
            if i!=col and M[i][col]%p:
                f=M[i][col]; M[i]=[(M[i][j]-f*M[col][j])%p for j in range(N+1)]
    return [M[i][N] for i in range(N)]
order=9
def fits(stream,c):
    # s[n] = sum_{k=1..order} c[k-1]*s[n-k]
    for n in range(order,len(stream)):
        if sum(c[k-1]*stream[n-k] for k in range(1,order+1))%p != stream[n]%p: return False
    return True
sols=[]
for si,st in enumerate(probes):
    A=[[st[n-k]%p for k in range(1,order+1)] for n in range(order,order+order)]
    b=[st[n]%p for n in range(order,order+order)]
    c=solvefl(A,b,p)
    if c is None: continue
    good=[j for j,s in enumerate(probes) if fits(s,c)]
    if len(good)==11:
        key=(tuple(c),tuple(good))
        if key not in [x[0] for x in sols]: sols.append((key,c,good))
print('recurrences found',len(sols))
for _key,c,good in sols[:3]: print('c',c,'good idx',good,'c9',c[-1])
# backward from terminal
if sols:
    _key,c,good=sols[0]
    c9inv=pow(c[-1],-1,p)
    seq=terminal[:]  # positions 96..119
    # prepend until length 120
    while len(seq)<120:
        # compute value before current seq[0], say s[t-1], using recurrence at n=t+order-1? Let's index carefully:
        # current seq currently represents s[L-24 .. L-1]? Simpler: know recurrence applies to full sequence.
        # Build backward: if we have s[t..t+?], use s[n] = sum c_k s[n-k] to solve s[n-9].
        # We know s[T0..T0+23] where T0 = 120-len(seq)-? Actually terminal are final 24: positions 120-24=96..119.
        # To compute earlier value s[i] from known s[i+1..i+9]: use recurrence at n=i+9:
        # s[i+9] = c1*s[i+8]+...+c8*s[i+1]+c9*s[i]
        # => s[i] = (s[i+9] - sum_{k=1..8} c_k*s[i+9-k]) / c9
        pass
        break
    # construct full array indexed by absolute position 0..119 initialized None
    full=[None]*120
    for j,v in enumerate(terminal): full[96+j]=v%p
    for n in range(119,8,-1):
        # want full[n-9] using full[n], full[n-1..n-8]
        if full[n-9] is None:
            rhs=(full[n]-sum(c[k-1]*full[n-k] for k in range(1,9)))%p
            full[n-9]=rhs*c9inv%p
    print('full all set',all(v is not None for v in full))
    first9=full[:9]
    ans=','.join(map(str,first9))
    print('first9',first9,'sha',hashlib.sha256(ans.encode()).hexdigest(),'want',want,'match',hashlib.sha256(ans.encode()).hexdigest()==want)
    # also alternative: first nine of terminal
    ans2=','.join(map(str,terminal[:9]))
    print('terminal first9 sha match?',hashlib.sha256(ans2.encode()).hexdigest()==want)
    if hashlib.sha256(ans.encode()).hexdigest()==want:
        open('scratch/archive/rec7_0_answer.txt','w').write(ans)
    elif hashlib.sha256(ans2.encode()).hexdigest()==want:
        open('scratch/archive/rec7_0_answer.txt','w').write(ans2)
