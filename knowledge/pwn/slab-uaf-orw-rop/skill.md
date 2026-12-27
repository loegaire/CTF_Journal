# Skill: BSS slab allocator UAF -> stale-slab fake struct -> arbitrary R/W -> seccomp-constrained ORW ROP (BypassCTF "Reliquary")

**Category:** Pwn / heap-style UAF on a static BSS slab allocator, seccomp ORW ROP.

## Tells
- Binary imports no malloc/free/mmap: the "heap" is a fixed array in .bss with a bump counter and a singly linked freelist (`alloc()` pops `free_head` else `base + idx*0x30`). 16-slot pointer table of "relics" (slab ptrs).
- `discard` frees without clearing the slot table entry (UAF) and pushes BOTH the slab struct and the user data buffer onto the freelist (data first, then slab): `slab->next = free_head; free_head = slab; *(u64*)data = slab; free_head = data;`.
- Menu driven pwn with "create/inspect/edit/free" style operations; user data length bounded (1..48 = one slab).
- seccomp allowlist after setup permits read, write, open, openat, close, fstat, lseek, mmap, brk, exit, exit_group, but no execve. That is the hint you must ROP an ORW (open/read/write) chain.
- alarm(60): round-trip budget matters on WAN targets (~93ms RTT).

## Root cause
`discard()` does not null the relic table slot, and pushes two pool chunks per free. After one discard, the next `forge()` allocates the former data chunk as its new slab and the former slab as the new data buffer. A short read (send 1 byte to `read(0, buf, 48)`) leaves the old slab's `{len, data}` fields intact, so `inspect` on the stale relic leaks the new slab struct, including a PIE pointer (pool address).

## Method
1. Reverse the allocator prologue (`alloc`: freelist pop else BSS bump) and the 5 handlers. Note slab layout: `+0x00 next/free-link, +0x08 len, +0x10 data ptr, +0x18 zero`.
2. UAF / overlap:
   - forge relic0 len=48 -> slab S0=pool[0], data D0=pool[1]; discard(0) -> freelist D0->S0.
   - forge relic1 len=48 and send only 1 byte for "relic bytes" (single `read`, short return). Then relic1 slab=D0, data=S0; S0 still has len=48,data=D0.
   - inspect stale relic0 (S0) prints D0's 48-byte struct; read S0 pointer at offset +0x10 => PIE base = S0 - pool_off.
3. Fake-slab arbitrary R/W:
   - `reforge(relic1, p64(0)+p64(L)+p64(P)+p64(0)*3)` overwrites S0 => S0.len=L, S0.data=P.
   - inspect(relic0) = write(1, P, L) -> arbitrary read.
   - reforge(relic0, data) = read(0, P, L) -> arbitrary write.
4. Leaks: read GOT entry (e.g. write@got) -> libc base using bundled libc; read libc `environ` -> stack ptr; scan one/two stack pages around environ for `libc_base + __libc_start_call_main_ret` (the return address after `call main`, e.g. 0x29d90 in glibc 2.35) to locate main's saved return slot. Distance from environ varies with argc (local 0x118, remote 0x120), so scan rather than hardcode.
5. ROP: write chain to main's saved return slot in <=~256-byte chunks (a single server-side `read(0,P,L)` returns early if the TCP segment splits; keep chunks under MSS). Trigger with "leave".
   - Pure raw-syscall chain using `pop rax; ret`, `pop rdi; ret`, `pop rsi; ret`, `pop rdx; pop r12; ret`, `syscall; ret`, `xchg edi,eax; ret`.
   - Set rdx=0x100 once (syscalls preserve rdx; openat flags 0x100=O_NOCTTY harmless).
   - Per candidate path: `openat(AT_FDCWD, path, flags)` -> `xchg edi,eax` -> `read(fd, buf, 0x100)` -> `write(1, buf, 0x100)`. Failing opens yield a negative fd; the following read fails harmlessly and write prints zeros.
   - Try several common flag locations (flag, flag.txt, ./flag, /flag, /flag.txt, /app/flag, /home/ctf/flag, /challenge/flag, ...) in one chain; strings and 0x100 buffer live in unused BSS pages.

## Pitfalls
- Validating `setvbuf(stdout, NULL, _IONBF, 0)` isn't needed; but the menu prompt is printed with the menu string in one printf (leading `\n`), so pipelining choice+index in one send is safe.
- inspect: the `which: ` prompt precedes raw bytes; consume it before `recvn(len)`.
- Stack scan window must include the environ page itself (return slot may sit above the page boundary relative to environ-delta).
- libc build must match the bundled one for gadget/symbol offsets; sanity-check page alignment of leaked bases and that `environ` reads back a stack-like pointer.
