import sys, json, struct, zlib, hashlib
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from plx import load_plx, decrypt_plx_seq
from plr2 import parse_bundle

BY=load_plx()

def get_seq(seq, prev):
    raw=decrypt_plx_seq(BY,seq,prev)
    return parse_bundle(raw)

def show(seq, prev):
    blocks=get_seq(seq,prev)
    print(f"### SEQ {seq}: {len(blocks)} blocks")
    for i,(jh,files) in enumerate(blocks):
        print("="*70)
        print("BLOCK",i,"record:",jh.get('record'))
        for k,v in jh.items():
            if k!='record': print(f"  {k}: {v if isinstance(v,str) and len(v)<3000 else str(v)[:3000]}")
        names=[(n,len(d)) for n,d in files]
        print("  files: %d"%len(files), names[:20] if len(files)<=20 else names[:10]+['...',names[-1]])
    return blocks

if __name__=='__main__':
    prev=sys.argv[1] if len(sys.argv)>1 else None
    seq=int(sys.argv[2]) if len(sys.argv)>2 else 2
    if prev is None:
        ans0='VR6BXLVEF5XUYHQL7SL39XB3ABJSC6DF9WHVFSTZN5XS82TH'
        ans1=open('/home/thinh/ctf/bypassctf/scratch/21/archive_echoes_answer.txt','rb').read().decode()
        prev=ans0+'\n'+ans1
    show(seq,prev)
