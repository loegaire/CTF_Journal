import sys
bs=open('scratch/10/bbsram_0x3000.bin','rb').read()
img=open('scratch/10/recon_2.bin','rb').read()
# a1 solved bytes at the six pair-first addresses
addrs1=[0x3368,0x336F,0x31EC,0x31EB,0x3068,0x306B]
addrs2=[0x3361,0x3363,0x31E4,0x31E9,0x3061,0x3069]
a1=[bs[a-0x3000] for a in addrs1]
print('a1_solved',[f'{x:02X}' for x in a1])
def rotl(x): return ((x<<1)|(x>>7))&0xFF
def W(i,x):  # Wi: low=a1[i]^rotl(x), high=x  -> hi:lo
    lo=a1[i]^rotl(x)
    return (x<<8)|lo
def f(S):
    lo=S&0xFF; hi=(S>>8)&0xFF; C=1 if S>0xFFFF else 0
    return ((rotl(hi)^lo)&0xFF, C)
def g(S,Cprev):
    lo=S&0xFF; hi=(S>>8)&0xFF; C=1 if S>0xFFFF else 0
    return ((((lo^hi)&0x0F) + 0x20*C + 0x10*Cprev)&0xFF, C)
# targets from packet: 34..39 = F6 14 A8 2B E0 3D
T34,T35,T36,T37,T38,T39=0xF6,0x14,0xA8,0x2B,0xE0,0x3D
# stage: x0,x3 -> f(W0+W3)=T34
import collections
sols=[]
pairs03=[]
for x0 in range(256):
    w0=W(0,x0)
    for x3 in range(256):
        S=w0+W(3,x3)
        val,C03=f(S)
        if val==T34:
            pairs03.append((x0,x3,C03))
print('pairs03',len(pairs03))
# extend with x4: S=W3+W4+C03, g with Cprev=C03 -> T37
pairs034=[]
for x0,x3,C03 in pairs03:
    w3=W(3,x3)
    for x4 in range(256):
        S=w3+W(4,x4)+C03
        val,C34=g(S,C03)
        if val==T37:
            pairs034.append((x0,x3,x4,C03,C34))
print('pairs034',len(pairs034))
# extend x1: f(W4+W1)=T38
p4=[]
for x0,x3,x4,C03,C34 in pairs034:
    w4=W(4,x4)
    for x1 in range(256):
        S=w4+W(1,x1)
        val,C41=f(S)
        if val==T38:
            p4.append((x0,x3,x4,x1,C03,C34,C41))
print('p4',len(p4))
# extend x2: g(W1+W2+C41, Cprev=C41)=T35
p5=[]
for x0,x3,x4,x1,C03,C34,C41 in p4:
    w1=W(1,x1)
    for x2 in range(256):
        S=w1+W(2,x2)+C41
        val,C12=g(S,C41)
        if val==T35:
            p5.append((x0,x3,x4,x1,x2,C03,C34,C41,C12))
print('p5',len(p5))
# extend x5: f(W2+W5)=T36, then g(W5+W0+C41? wait 39h uses R7=carry from 38h sum, i.e., C41) -> T39
sols=[]
for x0,x3,x4,x1,x2,C03,C34,C41,C12 in p5:
    w2=W(2,x2); w5base=None
    for x5 in range(256):
        S=w2+W(5,x5)
        val,C25=f(S)
        if val==T36:
            # 39h: W5+W0+carry(R7). R7 after 38h = carry of W4+W1 = C41
            S50=W(5,x5)+W(0,x0)+C41
            v39,C50=g(S50,C41)
            if v39==T39:
                sols.append((x0,x3,x4,x1,x2,x5))
print('solutions',len(sols))
for s in sols[:50]:
    print(' x=',[f'{v:02X}' for v in s])
