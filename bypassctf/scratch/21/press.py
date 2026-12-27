import json, zlib
from fractions import Fraction
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq9_press.json'))
alpha=d['alphabet']; w=d['weights']; length=d['length']; tag=int(d['tag_hex'],16); dpow=d['denominator_power']; crc=d['crc32']
print("alpha",len(alpha),"weights",len(w),"sum",sum(w),"length",length,"tagbits",tag.bit_length(),"dpow",dpow,"crc",hex(crc))
T=Fraction(tag, 1<<dpow)
print("T in [0,1)?",0<=T<1)
cum=[0]
for x in w: cum.append(cum[-1]+x)
W=cum[-1]
lo=Fraction(0); hi=Fraction(1)
out=[]
for step in range(length):
    span=hi-lo
    # find symbol
    found=None
    for k in range(len(alpha)):
        sub_lo=lo+span*cum[k]/W; sub_hi=lo+span*cum[k+1]/W
        if sub_lo<=T<sub_hi:
            found=k; lo,hi=sub_lo,sub_hi; break
    if found is None:
        print("fail at",step,"T",float(T),"lo,hi",float(lo),float(hi)); break
    out.append(alpha[found])
msg=''.join(out)
print("msg:",msg)
print("len",len(msg),"crc",hex(zlib.crc32(msg.encode())&0xffffffff),"target",hex(crc),"match",(zlib.crc32(msg.encode())&0xffffffff)==crc)
open('/home/thinh/ctf/bypassctf/scratch/21/seq9_press_answer.txt','w').write(msg)
