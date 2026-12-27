import sys, struct
from pathlib import Path
p = Path(sys.argv[1]); data = p.read_bytes()
# parse ELF program headers to find executable segment(s)
e_phoff = struct.unpack_from('<Q', data, 0x20)[0]
e_phentsize = struct.unpack_from('<H', data, 0x36)[0]
e_phnum = struct.unpack_from('<H', data, 0x38)[0]
segs=[]
for i in range(e_phnum):
    off=e_phoff+i*e_phentsize
    p_type,p_flags,p_offset,p_vaddr,p_paddr,p_filesz,p_memsz,p_align=struct.unpack_from('<IIQQQQQQ', data, off)
    if p_type==1 and (p_flags & 1):
        segs.append((p_offset,p_vaddr,p_filesz))
print("exec segs", [(hex(a),hex(b),hex(c)) for a,b,c in segs])
def find(pat):
    out=[]
    for p_offset,p_vaddr,p_filesz in segs:
        blob=data[p_offset:p_offset+p_filesz]
        st=0
        while True:
            i=blob.find(pat, st)
            if i<0: break
            out.append(p_vaddr+i); st=i+1
    return out
for name,pat in [("pop rdi; ret", b'\x5f\xc3'), ("pop rsi; ret", b'\x5e\xc3'), ("pop rdx; ret", b'\x5a\xc3'),
                 ("syscall; ret", b'\x0f\x05\xc3'), ("ret", b'\xc3'), ("pop rax; ret", b'\x58\xc3'),
                 ("xchg eax,edi; ret", b'\x97\xc3'), ("mov edi,eax; ret", b'\x89\xc7\xc3'),
                 ("mov rdi,rax; ret", b'\x48\x89\xc7\xc3')]:
    res=find(pat)
    print(f"{name}: count={len(res)} first={[hex(x) for x in res[:8]]}")
