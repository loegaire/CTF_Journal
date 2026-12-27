import sys
sys.path.insert(0,'scratch/10')
from vcd import parse_vcd

def decode_i2c(fn, scl_ch, sda_ch):
    names,ev=parse_vcd(fn)
    # merge events into chronological sequence of (t, scl, sda) changes
    evs=[]
    for t,v in ev[scl_ch]: evs.append((t,'scl',int(v)))
    for t,v in ev[sda_ch]: evs.append((t,'sda',int(v)))
    evs.sort(key=lambda x:(x[0], 0 if x[1]=='sda' else 1))
    scl=ev[scl_ch][0][1]=='1'; sda=ev[sda_ch][0][1]=='1'
    scl=int(scl); sda=int(sda)
    trans=[]; bitbuf=[]
    state='idle'; cur_bits=[]; bytes_out=[]
    # process events, track START/STOP and bits on SCL rising
    last_t=-1
    for t,which,val in evs:
        if which=='sda':
            if scl==1 and sda==1 and val==0: # START
                if cur_bits:
                    bytes_out.append(('partial',list(cur_bits)))
                    cur_bits=[]
                state='data'
                bytes_out.append(('START',t))
            elif scl==1 and sda==0 and val==1: # STOP
                if cur_bits:
                    bytes_out.append(('partial',list(cur_bits)))
                    cur_bits=[]
                state='idle'
                bytes_out.append(('STOP',t))
            sda=val
        else: # scl
            if scl==0 and val==1: # rising edge: sample sda
                if state=='data':
                    cur_bits.append(sda)
                    if len(cur_bits)==9:
                        b=cur_bits
                        valbyte=0
                        for x in b[:8]: valbyte=(valbyte<<1)|x
                        ack=b[8]
                        bytes_out.append(('BYTE',t,valbyte,ack))
                        cur_bits=[]
            scl=val
    return bytes_out

if __name__=='__main__':
    for fn,scl,sda in [('artifacts/extracted/10/scope-1.vcd','ch1','ch2'),('artifacts/extracted/10/scope-2.vcd','ch2','ch0')]:
        out=decode_i2c(fn,scl,sda)
        print('=====',fn,'events',len(out))
        for x in out[:80]:
            if x[0]=='BYTE': print(f' BYTE {x[2]:02X} ack={x[3]} at {x[1]/1000:.1f}us')
            elif x[0] in ('START','STOP'): print(f' {x[0]} at {x[1]/1000:.1f}us')
            else: print(' ',x)
