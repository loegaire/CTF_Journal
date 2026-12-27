import sys, struct, zlib, hashlib, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from plx import load_plx, decrypt_plx_seq

def parse_plr4(raw):
    assert raw[:4]==b'PLR4', raw[:8]
    header_length,file_count=struct.unpack('>II',raw[4:12])
    hdr=raw[12:12+header_length]
    jh=json.loads(hdr)
    off=12+header_length
    files=[]
    for _ in range(file_count):
        nl,size=struct.unpack('>HI',raw[off:off+6]); off+=6
        name=raw[off:off+nl].decode(); off+=nl
        data=raw[off:off+size]; off+=size
        files.append((name,data))
    return jh,files,off,len(raw)

if __name__=='__main__':
    by=load_plx()
    dispatch='DISPATCH-84FB9CCE9CC18DAB6F7C19E1EE1869C4F111ABEA6723CC54'
    raw=decrypt_plx_seq(by,1,dispatch)
    jh,files,off,total=parse_plr4(raw)
    print("consumed",off,"of",total)
    print("JSON header:")
    print(json.dumps(jh,indent=1)[:6000])
    print("\nFILES:")
    for name,data in files:
        print(" ",name,len(data),data[:100])
