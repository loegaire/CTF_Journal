import sys, struct, zlib, hashlib, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from plx import load_plx, decrypt_plx_seq

def parse_bundle(raw):
    assert raw[:4]==b'PLR4'
    off=4; blocks=[]
    while off<len(raw):
        hl,fc=struct.unpack('>II',raw[off:off+8]); off+=8
        hdr=raw[off:off+hl]; off+=hl
        jh=json.loads(hdr)
        files=[]
        for _ in range(fc):
            nl,size=struct.unpack('>HI',raw[off:off+6]); off+=6
            name=raw[off:off+nl].decode(); off+=nl
            data=raw[off:off+size]; off+=size
            files.append((name,data))
        blocks.append((jh,files))
    return blocks

if __name__=='__main__':
    by=load_plx()
    dispatch='DISPATCH-84FB9CCE9CC18DAB6F7C19E1EE1869C4F111ABEA6723CC54'
    raw=decrypt_plx_seq(by,1,dispatch)
    blocks=parse_bundle(raw)
    print("blocks:",len(blocks))
    for i,(jh,files) in enumerate(blocks):
        print("="*80)
        print("BLOCK",i, "keys", list(jh.keys()))
        print("record:", jh.get('record'))
        print(json.dumps(jh,indent=1)[:2500])
        for n,d in files: print("  FILE",n,len(d), d[:40])
