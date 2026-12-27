import wave, json, numpy as np, hashlib, zlib
card=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq7_terminal-card.json'))
codebook={
'5':(525,1200),'3':(525,1725),'E':(900,2250),'N':(375,1200),'Z':(375,1275),'7':(900,1725),
'C':(375,1500),'S':(675,1275),'V':(375,2250),'Q':(675,1425),'R':(375,1125),'P':(375,1725),
'L':(675,1125),'F':(675,1200),'2':(900,1950),'Y':(675,1950),'U':(900,1500),'B':(675,2250),
'4':(900,1125),'J':(525,1275),'K':(900,1425),'8':(525,1950),'W':(900,1200),'H':(525,1500),
'M':(375,1425),'T':(525,2250),'9':(375,1950),'G':(675,1725),'6':(525,1125),'A':(900,1275),
'D':(525,1425),'X':(675,1500)}
r=624/640
cands=card['nominal_frequency_candidates']; meas=[f/r for f in cands]
alpha=card['alphabet']; sync=card['sync']; payload_n=card['payload_symbols']
def load(path):
    w=wave.open(path,'rb'); n=w.getnframes(); rate=w.getframerate(); raw=w.readframes(n); w.close()
    return rate, np.frombuffer(raw,dtype='<i2').astype(np.float64)
rate,x=load('/home/thinh/ctf/bypassctf/scratch/21/seq7_recording.wav')
def classify(seg):
    n=np.arange(len(seg))
    e=np.array([abs(np.dot(seg,np.exp(-2j*np.pi*f*n/rate))) for f in meas])
    top=np.argsort(e)[::-1][:2]
    nom=tuple(sorted(round(meas[int(i)]*r) for i in top))
    for ch,pair in codebook.items():
        if pair==nom: return ch
    return '?'
def decode(start,s,d,first_long):
    pos=start; out=[]
    for i in range(len(sync)+payload_n+7):
        dur=(s+d) if ((i%2==0) if first_long else (i%2==1)) else s
        out.append(classify(x[pos:pos+dur])); pos+=dur
    return ''.join(out),pos
sym,pos=decode(304,624,78,False)
print("symbols:",sym)
print("len",len(sym),"end pos",pos,"N",len(x))
msg=sym[len(sync):len(sync)+payload_n]; crc7=sym[-7:]
print("msg:",msg)
print("crc7:",crc7)
idx={c:i for i,c in enumerate(alpha)}
v=0
for c in crc7: v=v*32+idx[c]
print("crc7 value",hex(v))
for name,data in [('ascii',msg.encode()),('idx',bytes(idx[c] for c in msg))]:
    cv=zlib.crc32(data)&0xffffffff
    print("crc32",name,hex(cv),"match",cv==v)
# also maybe crc over full 64 symbols indices bitpack
bits=''.join(format(idx[c],'05b') for c in msg); bb=int(bits,2).to_bytes(40,'big')
print("bitpack crc",hex(zlib.crc32(bb)&0xffffffff))
# also sync+msg
print("sync+msg ascii",hex(zlib.crc32((sync+msg).encode())&0xffffffff), "idx", hex(zlib.crc32(bytes(idx[c] for c in sync+msg))&0xffffffff))
# print total durations
print("num short",39,"long",38,"sum",39*624+38*702)
