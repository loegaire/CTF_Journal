import json, zlib
from fractions import Fraction
d=json.load(open('scratch/archive/folio10.json'))
c=d['cryptograms'][1]; o=c['observations'][0]['json']
alphabet=o['alphabet']; weights=o['weights']; length=o['length']; tag_hex=o['tag_hex']; dpow=o['denominator_power']; want_crc=o['crc32']
print('alphabet',alphabet,len(alphabet),'weights',weights,'len',length,'tag_hex len',len(tag_hex),'dpow',dpow,'crc',want_crc)
total=sum(weights)
print('total weight',total,'tag starts',tag_hex[:32])
tag=int(tag_hex,16); T=Fraction(tag, 1<<dpow)
print('T approx',float(T))
cum=[0]
for w in weights: cum.append(cum[-1]+w)
lo=Fraction(0); hi=Fraction(1)
out=[]
for step in range(length):
    width=hi-lo
    chosen=None
    # binary search via cumulative boundaries
    # compute all bounds lazily; 32 small
    for i in range(len(alphabet)):
        a=lo+width*Fraction(cum[i],total)
        b=lo+width*Fraction(cum[i+1],total)
        if a<=T<b:
            chosen=i; lo,hi=a,b; break
    if chosen is None:
        print('failed at step',step,'T',T,'lo',lo,'hi',hi); break
    out.append(alphabet[chosen])
msg=''.join(out)
print('length',len(msg),'msg',msg)
crc=zlib.crc32(msg.encode())&0xffffffff
print('crc',crc,'want',want_crc,'match',crc==want_crc)
if len(msg)==length and crc==want_crc:
    open('scratch/archive/rec10_1_answer.txt','w').write(msg)
