# Challenge 95 — Obelisk (Pwn, 100)

**Status: SOLVED and VERIFIED via CTFd (`status: correct`).**
**Flag:** `BYPASS_CTF{0b3l1sk_c00k13_typ3_c0nfus10n_4bf63c49}`

## Files
- Handout: `/home/thinh/ctf/bypassctf/artifacts/95/obelisk-handout.tar.gz`
  (obelisk, libc.so.6 / ld-linux-x86-64.so.2 — Ubuntu GLIBC 2.35-0ubuntu3.19, README.txt)
- Extracted (untouched): `/home/thinh/ctf/bypassctf/scratch/95/extract/`
- Disassembly: `/home/thinh/ctf/bypassctf/scratch/95/obelisk.dis`
- Exploit: `/home/thinh/ctf/bypassctf/scratch/95/exploit_obelisk.py`
- No-op libseccomp stub: `/home/thinh/ctf/bypassctf/scratch/stub/libseccomp.so.2`

Remote: `nc 20.207.193.56 9104`. Local with shipped glibc:
`./ld-linux-x86-64.so.2 --library-path ../stub:extract ./extract/obelisk`.

## Binary
x86-64 PIE, Full RELRO, NX, canary, stripped. Imports libseccomp plus free, _exit, write,
strlen, alarm, close, read, malloc, setvbuf, open.

`main` (0x1808):
1. setvbuf stdin/stdout/stderr.
2. `open("/dev/urandom",0)`, read 8 bytes into **key** at PIE+0x4060, close.
3. alarm(60); install seccomp allowlist: read 0, write 1, open 2, openat 0x101, close 3,
   lseek 8, fstat 5, newfstatat 0x106, mmap 9, munmap 0xb, brk 0xc, exit 0x3c, exit_group 0xe7,
   rt_sigreturn 0xf (default KILL). No execve.
4. read 4-byte LE length; require 1 <= len <= 0x4000.
5. malloc(0x4000); read_full the program; write(1, "obelisk online.\n", 16); `vm(prog,len)`;
   write(1, "halt.\n", 6).

## VM protocol / ISA (`vm` at 0x12c7)
Straight-line; **no control-flow and no ALU**. Every instruction is 4 bytes
`[op ^ 0x5a, b1, b2, b3]`, except `ldi` which is 12 bytes (4-byte header + 8-byte imm).

Globals (PIE .bss):
- `regs[8]` at PIE+0x4080
- object count at PIE+0x40c0
- objects at PIE+0x40e0, stride 0x60, max index 11:
  `+0x00 type (1=inline, 2=heap)`, `+0x08 size`, `+0x10 ptr`, `+0x18 ptrcheck (= ptr ^ key)`,
  `+0x20..+0x5f` 64-byte inline buffer. Inline buffer of obj i is at PIE+0x4100+i*0x60.
- `key` at PIE+0x4060.

| idx | op | semantics |
|-----|----|-----------|
| 0 | halt | return from vm (epilogue: pop rbx,rbp,r12,r13,r14,r15; ret) |
| 1 | obj inline | obj[b1].type=1; **obj[b1].size = regs[b2&7]**; ptr=ptrcheck=0; zero 64-byte inline buf; objc=max(objc,b1+1) |
| 2 | obj heap | malloc(regs[b2&7] if 1..0x2000 else 0x80); type=2; size; ptr; ptrcheck=ptr^key |
| 3 | wr inline | off=regs[b2&7]; require off+8<=obj[b1].size; *(u64*)(0x4100+b1*96+off)=regs[b3&7] |
| 4 | rd inline | off=regs[b3&7]; require off+8<=obj[b2].size; regs[b1&7]=*(u64*)(0x4100+b2*96+off) |
| 5 | ref write | require obj[b1].type==2 and ptrcheck==(ptr^key); off=regs[b2&7]; off+8<=size; *(ptr+off)=regs[b3&7] |
| 6 | ref read | require obj[b2].type==2 and ptrcheck==(ptr^key); off=regs[b3&7]; regs[b1&7]=*(ptr+off) |
| 7 | meta | require b2<objc and b3<=3; regs[b1&7]=obj[b2].field[b3] (0 type,1 size,2 ptr,3 ptrcheck) |
| 8 | free | require obj[b1].type==2; free(ptr); type=0 (**no ptrcheck check**) |
| 9 | ldi | regs[b1&7] = imm64 at +4 (12-byte insn; advances ip by 12) |
| 10 | out | write(1, &regs[b1&7], 8) |
| 11 | in | read_full(0, &regs[b1&7], 8) |

Errors print a name to stderr ("obj\n","wr\n","rd\n","ref\n","ck\n","meta\n","free\n","op\n")
and `_exit(1)`.

## Root cause
The inline-object opcode (idx 1) copies the size from a VM register verbatim (no clamp to
the 64-byte inline buffer). With `size = 0xffffffffffffffff`, the `off + 8 <= size` check in
`wr`/`rd` always passes, and the address is `PIE+0x4100 + obj*0x60 + off` with unsigned
64-bit `off`, giving arbitrary PIE-relative 8-byte read/write (negative offsets wrap).

## Exploit chain
The VM has no add/sub/xor, but `in`/`out` make it an interactive oracle: the script can
leak 64-bit values, compute in Python, and feed values back through `in`. Address
arithmetic without ALU is done by keeping a base pointer in a forged object's `ptr` and
using the constant-offset field of `ref`.

1. `ldi r0, -1`; `obj inline` obj0 with size=r0 → unbounded `wr`/`rd` relative to PIE+0x4100.
2. Zero the key at PIE+0x4060 (off -0xa0) with `wr`. Now `ptrcheck == ptr`.
3. `rd` at off -0x148 (read@got, PIE+0x3fb8) → r3 = libc `read`; `out r3` → script gets libc leak.
4. Forge obj1 (struct base PIE+0x4140, relative 0x40) by `wr` to obj0 at rel 0x40/0x48/0x50/0x58:
   type=2, size=-1, ptr=read@got, ptrcheck=read@got.
5. `ref read` obj1 at off `0x222200-0x114760` = `*(libc+0x222200)` = libc `environ`
   (a stack pointer); `out`. Script learns stack_addr.
6. Repoint obj1.ptr/ptrcheck to stack_addr (via `wr`, both = same reg since key=0).
7. Stack scan: script pre-sends 1024 u64 offsets `-0x2000 + 8k` (k=0..1023) right after the
   program; VM executes `in r5; ref read r6,obj1,r5; out r6` ×1024.
8. Script finds the vm return address into main: low 12 bits `0xb1a` (PIE+0x1b1a; `call vm`
   at 0x1b15) and verifies the qword 6 slots later (ret_slot+0x30 = main's return address)
   equals `libc+0x29d90`. Also asserts ret_slot address %16 == 8.
9. ROP chain (same layout/alignment logic as Cuttlefish; libc 2.35-0ubuntu3.19 offsets):
   - open(stack_addr-0x1f00, 0, 0)
   - xchg eax, edi; ret (libc+0x164e3e) → fd
   - read(fd, stack_addr-0x1e00, 0x100)
   - write(1, stack_addr-0x1e00, 0x100)
   - exit(0)
   The path bytes "/flag.txt\0" are placed at stack_addr-0x1f00 (2 qwords) using the same
   `ref write` loop; both scratch addresses are inside the scanned range so are proven mapped.
10. Script sends M pairs `(offset_from_environ, value)`; VM does `in r5; in r6; ref write
    obj1,r5,r6` ×M; then `halt`; epilogue checks the untouched canary and rets into chain.

### Layout / offsets
- VM frame: after 6 pushes + `sub rsp,0x28`, return address to main is at vm_rsp+0x58;
  main_rsp = vm_rsp+0x60. Canary at vm_rsp+0x18 (untouched). ret_slot = vm_rsp+0x58
  (address %16 == 8).
- Chain length 28 qwords, path 2 qwords → M = 30; program length 12856 bytes (<0x4000).
- libc offsets: pop rdi 0x2a3e5, pop rsi 0x2be51, pop rdx;pop rbx 0x90399,
  xchg eax,edi 0x164e3e, ret 0x29cd6, open 0x114470, read 0x114760, write 0x114800,
  exit 0x45580, environ 0x222200, main-return 0x29d90. read@got = PIE+0x3fb8, key PIE+0x4060.
- `__libc_start_call_main` returns into libc at 0x29d90 (instruction after `call rax` at 0x29d8e).

## Commands
```
cd /home/thinh/ctf/bypassctf/scratch/95
python3 -I exploit_obelisk.py local /etc/hostname   # local end-to-end with shipped libc
python3 -I exploit_obelisk.py remote 20.207.193.56 9104
python3 -I /home/thinh/ctf/bypassctf/scratch/submit_flag.py 95 'BYPASS_CTF{...}'
```

## Verification
`submit_flag.py 95 'BYPASS_CTF{0b3l1sk_c00k13_typ3_c0nfus10n_4bf63c49}'`
→ `{"success": true, "data": {"status": "correct", "message": "Correct"}}`

## Gotchas
- `read()` from the length-prefixed protocol and later VM `in` calls share stdin; buffering
  leftover bytes works in practice (extra offset bytes appended after the program are
  consumed by the VM's `in` instructions).
- The VM blocks on `in`; if the program is malformed, `_exit`/error output may appear and
  the output size mismatch reveals it. Banner is exactly "obelisk online.\n" (16 bytes).
- The obelisk `.bss` extends to PIE+0x4560 (LOAD memsz 0x828); objects occupy up to 0x4560.
- Unlike Cuttlefish there is no VM arithmetic, so all address arithmetic is done via the
  forged object's `ptr + offset` in `ref` and via Python computing values fed through `in`.
- The local host glibc is 2.43; use the shipped 2.35 loader + stub libseccomp for exact
  offset tests (see scratch/stub).
