import re, sys, itertools
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/3')
from grapheme_util import graphemes

T0="999-1996-Rc1##bbcc4d1https://www.youtube.com/watch?v=xvFZjo5PgG0&t=4s₾JunePreacherVeVIIhbZWjc react🌖 Greece🐛"+"🏋️‍♂️"*3+"jasuskixd is great"
T1=T0.replace("999-1996-","14895-1996-",1)
LEAPS=[str(y) for y in range(1904,2100,4) if not (y%100==0 and y%400!=0)]
def m_graph(t): return len(graphemes(t))
def m_cp(t): return len(t)
def m_u16(t): return sum(2 if ord(ch)>0xFFFF else 1 for ch in t)
METRICS={'graph':m_graph,'cp':m_cp,'u16':m_u16}
def roman_product(text):
    runs=re.findall(r'[IVXLCDM]+', text)
    val={'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000}
    def rv(s):
        tot=0; prev=0
        for ch in reversed(s):
            v=val[ch]
            if v<prev: tot-=v
            else: tot+=v; prev=v
        return tot
    p=1
    for r in runs: p*=rv(r)
    return p
def leap_ok(text):
    for m in re.finditer(r'(?<!\w)((?:19|20)\d{2})(?!\w)', text):
        y=int(m.group(1))
        if (y%4==0 and y%100!=0) or y%400==0: return True
    return False
def valid(T2, mname):
    L=METRICS[mname](T2)
    if L>131: return False
    if sum(int(c) for c in T2 if c.isdigit())!=67: return False
    if not re.search(r'(?<!\w)'+str(L)+r'(?!\w)', T2): return False
    for s in ["June","Preacher","hbZWjc","react","🌖","Greece","Rc1#","https://www.youtube.com/watch?v=xvFZjo5PgG0&t=4s","🐛","jasuskixd is great","#bbcc4d","₾"]:
        if s not in T2: return False
    if T2.count("🏋️‍♂️")<3: return False
    if roman_product(T2)!=35: return False
    if not leap_ok(T2): return False
    if any(c.lower() in ('q','l') for c in T2): return False
    return True
def digit_combos(k, target):
    if k==0:
        if target==0: yield ''
        return
    for d in range(0,10):
        if 0<=target-d<=9*(k-1):
            for rest in digit_combos(k-1,target-d): yield str(d)+rest
hits=[]
for sname,S in [('T0',T0),('T1',T1)]:
    G=graphemes(S); n=len(G)
    for mname in METRICS:
        for r in range(1,9):
            for i in range(0,n-r+1):
                R="".join(G[i:i+r])
                if not all(ord(c)<128 for c in R): continue
                oldsum=sum(int(c) for c in R if c.isdigit())
                for nn in range(1,9):
                    # quick compute L for this metric depends on content; we'll try Ltry range
                    for Ltry in range(100,150):
                        sL=str(Ltry)
                        for leap in [None]+LEAPS:
                            core=(sL + (leap or '')) if leap else sL
                            if len(core)>nn: continue
                            # all placements: choose sL position, leap position if any, remaining fill digits or '-'
                            # positions grid
                            rem_count=nn-len(core)
                            # order: try sequences: [prefix][sL][mid][leap][suffix]
                            # enumerate arrangements of sL (+leap) as blocks and fillers of digits/'-'
                            blocks=[sL] + ([leap] if leap else [])
                            def rec(blocks_left, start):
                                if not blocks_left:
                                    # fill start..nn
                                    rem=nn-start
                                    pos=list(range(start,nn))
                                    return
                            # simpler: iterate over insertion positions for sL and leap
                            pos_opts=range(0, nn-len(sL)+1) if not leap else range(0, nn-len(sL)+1)
                            for p1 in pos_opts:
                                if leap:
                                    for p2 in range(0, nn-4+1):
                                        if not (p2+4<=p1 or p2>=p1+3): continue
                                        base=[None]*nn
                                        for k,ch in enumerate(sL): base[p1+k]=ch
                                        for k,ch in enumerate(leap): base[p2+k]=ch
                                        rem=[k for k in range(nn) if base[k] is None]
                                        for sep_mask in range(1<<len(rem)):
                                            b2=base[:]; rest=[]
                                            for idx,k in enumerate(rem):
                                                if sep_mask>>idx & 1: b2[k]='-'
                                                else: rest.append(k)
                                            need=oldsum-sum(int(c) for c in b2 if c is not None and c.isdigit())
                                            if need<0 or need>9*len(rest): continue
                                            for digs in digit_combos(len(rest), need):
                                                N=list(b2)
                                                for k,d in zip(rest,digs): N[k]=d
                                                T2="".join(G[:i])+"".join(N)+"".join(G[i+r:])
                                                if valid(T2,mname):
                                                    hits.append((sname,mname,i,R,"".join(N),Ltry,T2))
                                                    print("HIT", sname, mname, i, repr(R), "->", repr("".join(N)), "L", Ltry)
                                else:
                                    base=[None]*nn
                                    for k,ch in enumerate(sL): base[p1+k]=ch
                                    rem=[k for k in range(nn) if base[k] is None]
                                    for sep_mask in range(1<<len(rem)):
                                        b2=base[:]; rest=[]
                                        for idx,k in enumerate(rem):
                                            if sep_mask>>idx & 1: b2[k]='-'
                                            else: rest.append(k)
                                        need=oldsum-sum(int(c) for c in b2 if c is not None and c.isdigit())
                                        if need<0 or need>9*len(rest): continue
                                        for digs in digit_combos(len(rest), need):
                                            N=list(b2)
                                            for k,d in zip(rest,digs): N[k]=d
                                            T2="".join(G[:i])+"".join(N)+"".join(G[i+r:])
                                            if valid(T2,mname):
                                                hits.append((sname,mname,i,R,"".join(N),Ltry,T2))
                                                print("HIT", sname, mname, i, repr(R), "->", repr("".join(N)), "L", Ltry)
print("TOTAL", len(hits))
