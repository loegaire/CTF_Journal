import sys
sys.path.insert(0,'scratch/10')
from uart_decode2 import decode_all, packets

def crc16(data):
    crc=0xFFFF
    for b in data:
        crc ^= b<<8
        for _ in range(8):
            crc = ((crc<<1)^0x1021)&0xFFFF if crc&0x8000 else (crc<<1)&0xFFFF
    return crc

def load_capture(fn,ch,T0,typ):
    coef,real=decode_all(fn,ch,T0)
    pkts=packets(real)
    out=[]
    for p in pkts:
        b=p['bytes']
        if len(b)!=16 or b[0]!=0xB7 or p['tb'][0]!=1: continue
        if b[1]!=typ: continue
        if len(p['tb'])!=16: continue
        if any(tb!=0 for tb in p['tb'][1:]): continue
        c=crc16(b[1:14])
        if bytes([c&0xFF,c>>8])!=bytes(b[14:16]): continue
        out.append({'t':p['start'],'idx':b[2],'payload':b[4:12],'pkt':b})
    return out

def rl(x,n):
    n%=8
    return ((x<<n)|(x>>(8-n)))&0xFF if n else x

def parse_tables(d,base):
    T=[]
    for bi in range(8):
        terms=[]
        for t in range(3):
            off=base+bi*18+t*6
            terms.append(list(d[off:off+6]))
        T.append(terms)
    return T

def build_model(img, mode, mat):
    d=img
    base=0x2000 if mode==0 else 0x2090
    T=parse_tables(d,base)
    zero_off=0x2240 if mode==0 else 0x2246
    zeros=[d[zero_off+2*k] | (d[zero_off+2*k+1]<<8) for k in range(3)]
    pairs=[]
    for k in range(6):
        a1=d[0x2200+4*k] | (d[0x2200+4*k+1]<<8)
        a2=d[0x2200+4*k+2] | (d[0x2200+4*k+3]<<8)
        pairs.append((a1,a2))
    def term_info(idx, bi, tk):
        t0,t1,t2,t3,t4,t5=T[bi][tk]
        x=(idx*t0)&0xFF
        x=(t1+x)&0xFF
        x ^= mat[t2]
        a=mat[t3]
        sw=((a&0x0F)<<4)|((a>>4)&0x0F)
        v=(sw+x)&0x7F
        page=0x30+(v>>5)
        off=(v<<3)&0xFF
        addr=(page<<8)|((t4+off)&0xFF)
        shift=(t5+idx)&7
        if addr in zeros:
            k=zeros.index(addr); kind='zero'; r7=3-k; refs=[]
        else:
            hit=None
            for k,(a1,a2) in enumerate(pairs):
                if addr==a1 or addr==a2: hit=(k,a1,a2); break
            if hit:
                kind='pair'; r7=6-hit[0]; refs=[hit[1],hit[2]]
            else:
                kind='direct'; r7=0; refs=[addr]
        nrot = shift  # 0708: MOV R7,A then RL A; DJNZ R7 -> rotates shift times (JNZ guarantees 1..7)
        return {'addr':addr,'kind':kind,'r7':r7,'shift':shift,'nrot':nrot,'refs':refs,'t':T[bi][tk]}
    return term_info, zeros, pairs, T

if __name__=='__main__':
    from collections import Counter
    img=open('scratch/10/recon_2.bin','rb').read()
    # matrices from I2C
    m1=[0xD1,0xB9,0x4B,0x53,0x23,0x3D,0xD7,0x2C]
    m2=[0xD8,0xD4,0x6F,0xA2,0x35,0x93,0xBF,0x91]
    caps=[('scope-1',load_capture('artifacts/extracted/10/scope-1.vcd','ch0',4900,0x73),0,m1),
          ('scope-2',load_capture('artifacts/extracted/10/scope-2.vcd','ch1',2450,0xB6),1,m2)]
    ti,zeros,pairs,T=build_model(img,0,m1)
    print('zeros mode0',[hex(z) for z in zeros],'pairs',[(hex(a),hex(b)) for a,b in pairs])
    for name,cap,mode,mat in caps:
        ti,zeros,pairs,T=build_model(img,mode,mat)
        cnt=Counter(); addrs=Counter(); nrot_cnt=Counter()
        for p in cap:
            for bi in range(8):
                for tk in range(3):
                    inf=ti(p['idx'],bi,tk)
                    cnt[inf['kind']]+=1; cnt['rot'+str(inf['nrot'])]+=1
                    addrs[inf['addr']]+=1
        print(name,'packets',len(cap),'kinds',cnt,'unique addrs',len(addrs))
        print(' addr range', hex(min(addrs)),hex(max(addrs)))
        # how many direct addrs distinct
        directs=[a for a in addrs if 0x3000<=a<=0x33FF]
        print(' within 0x3000-0x33ff',len(directs))
