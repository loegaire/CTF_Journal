import sys, json, hashlib
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq22_prism_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq22_carrier_answer.txt').read().strip()
blocks=chain.get_seq(23,prev)
rec,files=blocks[0]; fd={n:d for n,d in files}
j=json.loads(fd['observations.json'])
p=j['p']; probes=j['probes']; target=j['target']; want=j['answer_sha256']
N=17
def solve_mod(M, y, p):
    n=len(M); m=len(M[0])
    A=[row[:]+[y[i]%p] for i,row in enumerate(M)]
    r=0; piv=[]
    for c in range(m):
        pr=None
        for i in range(r,n):
            if A[i][c]%p: pr=i; break
        if pr is None: continue
        A[r],A[pr]=A[pr],A[r]
        iv=pow(A[r][c],-1,p)
        A[r]=[(v*iv)%p for v in A[r]]
        for i in range(n):
            if i!=r and A[i][c]%p:
                f=A[i][c]; A[i]=[(A[i][jj]-f*A[r][jj])%p for jj in range(m+1)]
        piv.append(c); r+=1
        if r==n: break
    for i in range(r,n):
        if all(A[i][jj]==0 for jj in range(m)) and A[i][m]%p: return None
    if len(piv)<m: return None
    x=[0]*m
    for i,c in enumerate(piv): x[c]=A[i][m]%p
    return x
def build_conv(inp):
    # equations rows: for each output index i: row[j]=inp[(i-j)%N]
    return [[inp[(i-jj)%N] for jj in range(N)] for i in range(N)]
def conv(k, x, p):
    return [sum(k[jj]*x[(i-jj)%N] for jj in range(N))%p for i in range(N)]
# try to fit k from all 25 probes
M=[]; y=[]
for inp,out in probes:
    M+=build_conv(inp); y+=out
k=solve_mod(M,y,p)
print("kernel solved:",k)
if k is None:
    # try other convolution convention out[i]=sum k[j]*in[(i+j)%N]
    M=[]; y=[]
    for inp,out in probes:
        M+=[[inp[(i+jj)%N] for jj in range(N)] for i in range(N)]; y+=out
    k=solve_mod(M,y,p)
    print("alt kernel:",k)
    convf=lambda k,x:[sum(k[jj]*x[(i+jj)%N] for jj in range(N))%p for i in range(N)]
else:
    convf=lambda k,x: conv(k,x,p)
# verify all probes
bad=0
for idx,(inp,out) in enumerate(probes):
    if convf(k,inp)!=out:
        bad+=1; print("probe mismatch",idx)
print("probe mismatches:",bad,"of",len(probes))
# invert convolution on target: solve for x from convf(k,x)=t
def solve_conv_target(t):
    # linear system rows: sum_j k[j]*x[(i-j)%N]=t[i]
    M=[]; y=[]
    for i in range(N):
        M.append([k[(i-q)%N] for q in range(N)])  # coefficient of x[q] in sum_j k[j]*x[(i-j)%N]: j=(i-q)%N
        y.append(t[i])
    return solve_mod(M,y,p)
data=[]
for t in target:
    x=solve_conv_target(t)
    print("decoded cell:",x)
    data+=x
print("bytes:",data)
# strip trailing zeros
while data and data[-1]==0: data.pop()
msg=bytes(data)
print("msg bytes:",msg)
try:
    s=msg.decode('ascii'); print("ASCII:",repr(s))
    print("sha256:",hashlib.sha256(msg).hexdigest(), "want:",want)
    print("sha256(msg) match:",hashlib.sha256(msg).hexdigest()==want)
except Exception as e:
    print("decode fail",e)
