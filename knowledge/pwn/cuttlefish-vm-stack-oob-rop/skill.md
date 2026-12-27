# Skill: Custom register VM unchecked stack cursor -> stack OOB -> leaked PIE/libc -> ORW ROP (BypassCTF "Cuttlefish")

**Category:** Pwn / custom bytecode VM, stack OOB via unchecked indirect index, ROP under seccomp.

## Tells
- Tiny (~14 KB) stripped PIE binary that imports libseccomp, `alarm`, `malloc`, `read`, `write`,
  `puts` — but no `open`. seccomp allowlist contains `open`/`openat` but not `execve`, so the
  goal is an ORW chain, not a shell.
- Protocol: 4-byte LE length (1..0x800), then the program bytes; prints "ink loaded. running.".
- Bytecode dispatcher is a jump table on `op - 0x10`, instructions of variable length.
- VM state is a stack frame: `regs[8]` at `rsp`, `mem[32]` at `rsp+0x40`.
- Most memory ops mask the index (`& 0x1f` / `& 7`), but one or two indirect ops use a full
  64-bit register as the index: `[rsp + 0x40 + reg*8]` with no bounds check.

## Root cause
Indirect load/store opcode (`0x30`/`0x31` here) computes the slot address from the full
register value. That turns the VM's "memory" into the entire stack frame: canary slot, saved
callee-saved registers, the VM's return address and the caller's frame are all readable and
writable. The VM also exposes stdin/stdout 8-byte primitives (`READ reg`, `WRITE reg`), so the
exploit can stay fully in-VM (no need to return early) after overwriting the return slot.

## Method
1. Reverse the dispatcher: table index `op-0x10`, jump table in `.rodata`, decode each handler.
   Map: MOVI(0x10,10B), MOV(0x11), ADD(0x12), SUB(0x13), XOR(0x14), LOAD(0x20),
   STORE(0x21), LOAD_IND(0x30), STORE_IND(0x31), WRITE(0x40), READ(0x41), invalid = halt.
2. Compute frame slot numbers: slot n = `(target_offset - 0x40)/8`.
   Canary at 0x148 (slot 33), saved regs slots 35..38, return address at 0x178 (slot 39).
3. Leak inside the VM: `LOAD_IND` slot 39 → PIE+ret_off; slot 45 (main frame) → libc return
   address into `__libc_start_call_main` (offset 0x29d90 in glibc 2.35). Subtracting those
   offsets with VM `SUB` gives PIE and libc bases at runtime (no ASLR issue).
4. Build a ROP chain in VM code: for each qword, `MOVI r5, off; ADD r5, base` (libc or PIE),
   `MOVI r4, slot; STORE_IND r4, r5`. Start at the return slot (39), leaving the canary and
   saved registers untouched. Emit a marker with `WRITE`, then an invalid opcode to halt/ret.
5. Chain: `read(0, bss_scratch, 0x40)` (receive path string) → `open(path,0)` →
   `xchg eax,edi; ret` (move fd) → `read(fd, buf, 0x100)` → `write(1, buf, 0x100)` → `exit(0)`.
   The page containing `.data`/`.bss` is mapped RW at page granularity, so offsets beyond
   section `.bss` (e.g. PIE+0x4100) are usable as scratch.
6. Alignment: the overwritten ret slot is 8 mod 16, so a `func` must sit at an odd chain index
   (its return-address qword then lands at rsp%16==8). Insert a bare `ret` gadget before a
   call block whenever the function index would be even.

## Pitfalls
- glibc 2.35 has **no** `pop rdx; ret`; use `pop rdx; pop rbx; ret` (offset 0x90399 in this
  libc) and append a junk rbx value. `xchg eax, edi; ret` exists (0x164e3e).
- Local test with the bundled libc fails against a newer host `libseccomp.so.2`
  (`GLIBC_ABI_DT_RELR not found`): build a no-op libseccomp stub `.so` and put it first in
  `--library-path`.
- If the scratch page is not zeroed, only trust the bytes you write; the leftover content can
  look like a "failed exploit" output.
- Send the path only after a marker/out write so the ROP `read(0,...)` gets the whole path in
  one read and is not split across TCP segments.

## Flag
`BYPASS_CTF{ink_vm_r4w_curs0r_oob_st4ck_r0p_f93cff54}`
