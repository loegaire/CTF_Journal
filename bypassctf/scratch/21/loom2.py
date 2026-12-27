import json
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq5_loom.json'))
w=d['width']; main_steps=d['main_steps']; term=d['exported_terminal']
lsb=True
rule=76
def f_rule(B, rule):
    out=0
    for i in range(w):
        l=(B>>((i-1)%w))&1; c=(B>>i)&1; r=(B>>((i+1)%w))&1
        bit=(rule>>(4*l+2*c+r))&1
        if bit: out|=1<<i
    return out
def step(A,B):
    return B, A ^ f_rule(B,rule)
def rotL(row,k):
    out=0
    for i in range(w):
        if (row>>((i+k)%w))&1: out|=1<<i
    return out
def rotR(row,k):
    return rotL(row,(w-k)%w)

def rewind(rotval):
    # exported cell i = canonical cell (i+rotval)%w => canonical = rotR(exported, rotval)
    A=rotR(term[0],rotval); B=rotR(term[1],rotval)
    for _ in range(main_steps):
        # inverse of (A,B)->(B, A xor F(B)): given (A',B') -> (B' xor F(A'), A')
        A,B = B ^ f_rule(A,rule), A
    return A,B

for rotval in [39,8]:
    A0,B0=rewind(rotval)
    print("rot",rotval,"A0",A0,"B0",B0)
    # forward verify
    A,B=A0,B0
    for _ in range(main_steps): A,B=step(A,B)
    print(" forward canonical terminal:",A,B)
    print(" rotL by",rotval,":",rotL(A,rotval),rotL(B,rotval),"== exported?",[rotL(A,rotval),rotL(B,rotval)]==term)
    ans=f"{rule},{rotval},{A0},{B0}"
    open(f'/home/thinh/ctf/bypassctf/scratch/21/seq5_loom_answer_rot{rotval}.txt','w').write(ans)
    print(" answer candidate:",ans)
