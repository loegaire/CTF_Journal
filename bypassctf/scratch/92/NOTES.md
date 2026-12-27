# Challenge 92 — Reliquary (Pwn, 150)

## Target
- Remote: nc 20.207.193.56 9101
- Artifact: artifacts/92/reliquary.tar.gz -> scratch/92/reliquary/{reliquary,libc.so.6,ld-linux-x86-64.so.2}
- libc: Ubuntu GLIBC 2.35-0ubuntu3.19; binary PIE, Full RELRO, canary, NX.
- Seccomp allowlist (seccomp_init(0)=kill, rules ALLOW): read(0), write(1), open(2),
  close(3), fstat(5), lseek(8), mmap(9), munmap(11), brk(12), rt_sigreturn(15),
  exit(60), exit_group(231), openat(257), newfstatat(262). No execve.
- alarm(60).

## Reverse engineering (static allocator in BSS)
- relics[16] @ PIE+0x4040 (BSS). bump_count @ 0x40c0, free_head @ 0x40c8.
- pool @ PIE+0x40e0, 256 slabs x 0x30 bytes.
- alloc(): pop free_head if set else pool[bump_count++] (NULL if reached 0x100).
- slab fields: +0x00 next, +0x08 len, +0x10 data ptr, +0x18 zeroed.
- forge(1): find empty relics[i]; slab=alloc(); read len (1..48) into slab+8;
  data=alloc(); read(0,data,len); relics[i]=slab. No free on bad length (leak).
- inspect(2): write(1, slab->data, slab->len) + "\n".
- reforge(3): read(0, slab->data, slab->len) -> single read.
- discard(4): BUG: does NOT clear relics[i] (UAF). Pushes slab->data first then slab:
    slab->next = free_head; free_head = slab;
    *(u64*)data = slab; free_head = data;
- leave(5): puts "the doors close.", return 0.

## Planned exploit
1. forge relic0 len=48 -> slab S0=pool[0], data D0=pool[1].
2. discard 0 -> free list: D0 -> S0 -> 0, with *(u64*)D0 = S0.
3. forge relic1 len=48; send exactly 1 byte for "relic bytes" so single read returns 1,
   leaving S0[8]=48, S0[0x10]=D0 intact. Now relics[1]=D0 (slab), D0[0x10]=S0.
   relic0 stale = S0. inspect 0 -> reads len=S0[8]=48, ptr=S0[0x10]=D0,
   prints D0 struct -> at +0x10 leak S0 = PIE+0x40e0. => PIE base.
4. reforge relic1 (data=S0, len=48) lets us rewrite fake slab S0:
   S0+8 = length, S0+0x10 = address. => inspect 0 = arbitrary read;
   reforge 0 = arbitrary write (single read).
5. Leak libc via GOT (write@got PIE+0x3f90 or strtol@got 0x3fc0).
6. Leak stack via libc environ (bundled offset 0x222200).
7. Locate main's saved return address on stack (libc __libc_start_call_main after call main);
   overwrite with ROP chain: open(path,0) -> read(3,buf,n) -> write(1,buf,n);
   then send menu option 5 to trigger.

## Status
- [x] Static reverse complete.
- [ ] Local test harness (needs libseccomp stub since system libseccomp requires newer glibc).

## Local harness solved
- Built stub libseccomp (stub_seccomp.c -> testenv/libseccomp.so.2) because system
  libseccomp needs glibc 2.43; bundled libc is 2.35.
- Local run: ./testenv/ld-linux-x86-64.so.2 --library-path testenv ./testenv/reliquary
- Verified PIE leak, arb_read (GOT -> libc), environ leak, stack scan for
  libc+0x29d90 at environ-0x118 (argc=1), and ROP chain.
- ROP uses raw syscalls (no libc funcs): openat(257)/read(0)/write(1)/exit(60).
  Gadgets (bundled libc): pop rax 0x45e40; pop rdi 0x2a3e5; pop rsi 0x2be51;
  pop rdx;pop r12 0x11f277; syscall;ret 0x91206; xchg edi,eax;ret 0x164e3e.
- Chain trick: rdx=0x100 set once (preserved by syscalls); openat flags 0x100
  (O_NOCTTY) harmless. Per path: openat(-100,path)->xchg->read(fd,buf,0x100)
  ->write(1,buf,0x100). BSS buf at PIE+0x6000, path strings PIE+0x5000.
- arb_write chunks of 256 bytes (single read call on server; <= MSS to avoid
  partial reads). Chain 1504 bytes for 10 paths -> ~6 chunks.
- Local run got BYPASS_CTF{LOCAL_TEST_FLAG_1234} from testenv/flag.txt.
- Script: /home/thinh/ctf/bypassctf/scratch/92/exploit.py (--local / remote).
- Remote RTT ~93ms; total ROP budget ~44 RTT ~= 4s, alarm is 60s.
- Next: run exploit.py against 20.207.193.56:9101 (batch 1 paths first).

## SOLVED (remote)
- Flag: BYPASS_CTF{sl4b_uaf_d3r1v3d_l34ks_orw_345b817a}
- Verified via: python3 -I scratch/submit_flag.py 92 '<flag>' -> {"success": true, "status": "correct"}
- Remote run: python3 -I scratch/92/exploit.py --batch 1
  PIE 0x613bbd467000, libc 0x792cedbfa000, environ 0x7ffd9eda2ba8,
  main ret slot env-0x120 (note: remote argc/dist differs slightly from local 0x118),
  chain 1504 bytes / 10 paths, total exploit time ~4.3s.
- The successful path was among batch 1 (cwd flag / flag.txt or /flag etc.).
- Final exploit script: /home/thinh/ctf/bypassctf/scratch/92/exploit.py
  (supports --local and remote default; --batch 1/2/3; --env optional).
- Extra candidate path batches kept in exploit.py in case of redeploy.
