# Skill: Custom VM unclamped inline-object size -> PIE-relative OOB R/W -> forged object ptr -> stack scan -> ORW ROP (BypassCTF "Obelisk")

**Category:** Pwn / custom fixed-width ISA, object-table type confusion, interactive arbitrary R/W, ROP under seccomp.

## Tells
- Small (~14 KB) stripped PIE binary linking libseccomp, `open("/dev/urandom")`, `malloc`,
  `free`, `read`, `write`. seccomp allows open/openat/read/write but not execve.
- Protocol: 4-byte LE length (1..0x4000), then a straight-line program.
- Fixed 4-byte instructions `[op^0x5a, b1, b2, b3]` (plus one 12-byte "load imm64" op).
- No jumps and no ALU ops. Opcodes are named by the error strings: obj, wr, rd, ref, meta,
  free, op(ldi), out, in.
- Globals in .bss: `regs[8]`, object count, 12-object table with stride 0x60; each object has
  `{type, size, ptr, ptrcheck}` and a 64-byte inline buffer; a random 8-byte `key` is read at
  startup from `/dev/urandom` and used as `ptrcheck = ptr ^ key`.

## Root cause
The inline-object creation opcode (idx 1) sets `obj.size = regs[b2]` verbatim, with no clamp
to the 64-byte inline buffer. `wr`/`rd` only check `off + 8 <= obj.size` (unsigned 64-bit).
Setting the size register to `0xffffffffffffffff` makes every offset pass, and
`addr = PIE+0x4100 + obj*0x60 + off` (off wraps) yields arbitrary PIE-relative 8-byte R/W.
Second bug: the `free` opcode does not verify `ptrcheck`; and the key is stored in .bss,
so it can be overwritten (set to 0 → `ptrcheck == ptr`, letting you forge a type-2 object).

## Method
1. Decode the dispatcher: `al = prog[ip] ^ 0x5a; if al <= 0xb: jump[al]`. Map handlers.
   Instruction lengths: 4 bytes normally, 12 for idx 9 (imm64).
2. Create inline obj0 with size `-1` (`ldi r0,-1; obj_inline[obj=0, size_reg=0]`); `wr`/`rd`
   now reach anywhere relative to PIE+0x4100 (e.g. key at +0x4060 → off -0xa0).
3. Zero the key (off -0xa0). Forge obj1's header via `wr` on obj0:
   struct base PIE+0x4140 (rel 0x40): type=2 (rel 0x40), size=-1 (0x48), ptr (0x50),
   ptrcheck=ptr (0x58, key is 0).
4. Leak libc: `rd` read@got at PIE+0x3fb8 (rel -0x148) and `out`. libc_base = leak - 0x114760.
5. Leak stack: set obj1.ptr = read@got; `ref read` at offset `environ_off - read_off`
   (0x222200-0x114760) reads libc `environ` (a stack pointer); `out`.
6. Repoint obj1.ptr/ptrcheck = environ (same register); then the VM's `in` op lets the script
   feed any 64-bit offset/value into registers, and `ref` performs arbitrary absolute R/W at
   `ptr + offset`. No VM ALU needed — Python does all arithmetic.
7. Batch stack scan: pre-send N precomputed u64 offsets (e.g. -0x2000..-8 relative to
   environ) appended to the program; VM does `in r; ref_read; out` per offset. Find the VM
   return address PIE+0x1b1a by low 12 bits (0xb1a) and verify the qword at +0x30 equals
   libc+0x29d90 (main's return into `__libc_start_call_main`).
8. Batch write: send M `(offset,value)` pairs; VM does `in off; in val; ref_write`; leave the
   canary at vm_rsp+0x18 untouched (return slot is vm_rsp+0x58). Place the path string and a
   read buffer in stack addresses already proven mapped by the scan (e.g. environ-0x1f00 /
   environ-0x1e00) via the same ref writes.
9. ROP: open(path,0) → `xchg eax,edi; ret` → read(fd,buf,0x100) → write(1,buf,0x100) → exit.
   Same alignment rule as Cuttlefish: the overwritten ret slot is 8 mod 16, so functions must
   sit at odd chain indices; insert a `ret` gadget otherwise.

## Pitfalls
- The VM has no arithmetic; do NOT look for ADD/SUB. Use `ref`'s pointer+offset and Python via
  `in`/`out`.
- obj1 is usable for `ref` even though `meta`'s count check would reject it (ref only checks
  index<=11 and type==2).
- Set the key to 0 (or leak it via `rd` at -0xa0 and compute `ptr ^ key` in Python) before
  forging a type-2 object; otherwise the `ck` check fails.
- Fixed program size matters: estimate `12*N + 12*M + setup` <= 0x4000; 1024 scan offsets
  and ~30 write pairs fit (~12.9 KB). Send scan offsets in the same TCP payload right after
  the program — the protocol read consumes exactly `len` bytes and leaves extras for `in`.
- Local host glibc differs; run with the bundled ld/libc and a no-op libseccomp stub.

## Flag
`BYPASS_CTF{0b3l1sk_c00k13_typ3_c0nfus10n_4bf63c49}`
