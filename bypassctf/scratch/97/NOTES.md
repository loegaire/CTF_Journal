# 97 firefly pager — ARM Cortex-M0 raw bin, 417 bytes, load 0x0 — SOLVED

Flag: BYPASS_CTF{F0LLOW_THE_C4LL_GR4PH}  (submit_flag.py: status "correct")

Structure (from capstone thumb-mclass disasm + unicorn run):
- vector: SP=0x20004000, reset=0x9
- 0x10 ror32; 0x18 4-round 32-bit Feistel (add/xor, 16,12,8,7 ror rounds); 0x6e xor-lit 0x164
- 0x78 xor_stream: seed <- seed ^ ror32(seed,20); out[i]=seed_byte ^ in[i], i<33 (the "erportota" log)
- 0x98 keystream: Feistel x4 on {seed,0x64010000,seed^0x64010000,0x2c213401}, writes 33 bytes
- decoy routine 0xf8 twin 0x160: same but lit 0x180 -> string @0x166 "BYPASS_CTF{WR0NG_D3C0Y_PATH}"
- main @0xf8: seed bytes de,1e,13,6b -> seed=0x6b1301de; xor_stream(0x20..); keystream(0x20..); xor blob@0x188 (25 bytes); write 0x21 bytes to 0x40000000; wfi

Verification: unicorn (SP 0x20004000, hooks on MMIO write) emu_start(0x9, 0x15c) -> 33 bytes:
4259504153535f4354467b46304c4c4f575f5448455f43344c4c5f47523450487d = BYPASS_CTF{F0LLOW_THE_C4LL_GR4PH}
