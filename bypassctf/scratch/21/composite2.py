import json, random, collections, hashlib
o=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq20_observations.json'))
p=o['p']; probes=o['probes']; target=o['target']; tsha=o['answer_sha256']
print("p",p,"nprobes",len(probes),"target",len(target))
def solve_mod(A,b,p):
    n=len(A); m=len(A[0])
    M=[[v%p for v in row]+[bv%p] for row,bv in zip(A,b)]
    r=0; piv=[]
    for col in range(m):
        sel=None
        for i in range(r,n):
            if M[i][col]: sel=i; break
        if sel is None: continue
        M[r],M[sel]=M[sel],M[r]
        inv=pow(M[r][col],-1,p)
        M[r]=[v*inv%p for v in M[r]]
        for i in range(n):
            if i!=r and M[i][col]:
                f=M[i][col]
                M[i]=[(M[i][j]-f*M[r][j])%p for j in range(m+1)]
        piv.append(col); r+=1
    for i in range(r,n):
        if M[i][m]: return None
    x=[0]*m
    for i,col in enumerate(piv): x[col]=M[i][m]
    return x
# 6x6 affine map: y_j = sum_i A[j][i] x_i + b_j ; 42 unknowns
def build_eq(probe):
    inp,exp=probe
    rows=[];rhs=[]
    for j in range(6):
        row=[0]*42
        for i in range(6): row[j*7+i]=inp[i]
        row[j*7+6]=1
        rows.append(row); rhs.append(exp[j])
    return rows,rhs
random.seed(1)
found=None
for trial in range(200):
    idx=random.sample(range(len(probes)),7)
    A=[];b=[]
    for i in idx:
        rows,rhs=build_eq(probes[i]); A+=rows; b+=rhs
    sol=solve_mod(A,b,p)
    if sol is None: continue
    # count matches
    matches=0
    for inp,exp in probes:
        for j in range(6):
            v=(sum(sol[j*7+i]*inp[i] for i in range(6))+sol[j*7+6])%p
            if v==exp[j]: matches+=1
    if matches>=170:
        print("trial",trial,"matches",matches,"of 180")
        if matches==175:
            found=sol; break
print("found:",found is not None)
if found:
    sol=found
    A=[
      [sol[j*7+i] for i in range(6)] for j in range(6)]
    bv=[sol[j*7+6] for j in range(6)]
    print("A",A); print("b",bv)
    # verify 175 matches
    mism=[]
    for pi,(inp,exp) in enumerate(probes):
        for j in range(6):
            v=(sum(A[j][i]*inp[i] for i in range(6))+bv[j])%p
            if v!=exp[j]: mism.append((pi,j))
    print("mismatches",len(mism),mism)
    # decode target: target list of 6 rows of 6 = exported vectors? or one long stream?
    # Maybe target is a list of vectors length 6 => apply inverse map.
    # Invert 6x6 matrix A mod p
    # gaussian eliminate to inverse
    def inv_matrix(M,p):
        n=len(M)
        aug=[row[:]+[1 if i==j else 0 for j in range(n)] for i,row in enumerate(M)]
        for col in range(n):
            sel=None
            for i in range(col,n):
                if aug[i][col]%p: sel=i; break
            if sel is None: return None
            aug[col],aug[sel]=aug[sel],aug[col]
            inv=pow(aug[col][col],-1,p)
            aug[col]=[v*inv%p for v in aug[col]]
            for i in range(n):
                if i!=col and aug[i][col]:
                    f=aug[i][col]
                    aug[i]=[(aug[i][j]-f*aug[col][j])%p for j in range(2*n)]
        return [row[n:] for row in aug]
    Ainv=inv_matrix(A,p)
    print("Ainv",Ainv)
    if Ainv:
        out=[]
        for vec in target:
            y=[(vec[j]-bv[j])%p for j in range(6)]
            x=[sum(Ainv[i][j]*y[j] for j in range(6))%p for i in range(6)]
            out+=x
        print("decoded ints",out)
        print("bytes",bytes(out))
        s=bytes(out).rstrip(b'\x00')
        print("stripped",repr(s))
        print("sha",hashlib.sha256(s).hexdigest(),"target",tsha,hashlib.sha256(s).hexdigest()==tsha)
        print("sha full",hashlib.sha256(bytes(out)).hexdigest(),hashlib.sha256(bytes(out)).hexdigest()==tsha)
