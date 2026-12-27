# REV/HARDWARE ASSIST BRIEF - bypassctf (updated 2026-12-26 ~15:00)

## STATUS (from live CTFd API)

| ID | Challenge | Cat | Status |
|----|-----------|-----|--------|
| 48 | Jackson Gatekeeper | Rev | SOLVED: BYPASS_CTF{7h3_l47ch_k3p7_175_pr0m153} (CTFD-VERIFIED: "Correct but you already solved this") |
| 85 | tweaked | Rev | SOLVED: BYPASS_CTF{tw34k3d_sb0x_n0t_4es_tr4c3_m3_1f_u_c4n} (verified: binary prints Correct; CTFd correct) |
| 10 | The Last Witness | HW | SOLVED by team |

REV/HARDWARE IS NOW 100% SOLVED (48, 85, 10, 51, 36, 23, 26).
| 51/36/23/26 | Interlock/StMary/Hollow/Feral | Rev/HW | SOLVED (see dumps/verified_flags.json, now 28 flags) |

## CHALLENGE 48 - Jackson Gatekeeper (THE remaining one)

Format: JGATE4 .bin = magic "JGATE4\x00" + len(4B LE) + JSON + program_bytes(7200B).
The JSON has: word spec (opcode u8 + arg u16 LE, PC in words), 15 ops + JNZ,
5 modules x {80 calibrations, 4 programs}, program_bytes, notebook (21 chained pages).

### SOLVED SO FAR (all verified by forward-simulation or CRC)
- VM token (stage 1): sha256 of compact JSON of the 20 terminal triples
  = 36a03859e1ba77603d20912c10459768954a942d8751f89c2588959d49616e21
  Solver: scratch/solve48_jgate.py  (infers per-module opcode permutation from
  calibration by trying all 16 ops on before/after states; all 5 modules map
  16/16 cleanly; programs run to pc=120 each)
- Notebook chain (HMAC-SHA256 keystream XOR + zlib, salt 392618473b3b71b7...):
  framework scratch/notebook48.py (page_decrypt(nb,n,prev) = ground truth oracle)
  - note 1: `3f264dffedee4e0acbd8c6cac1c7a939638b7e7b|8,7,17,15,2,13,19,0,16,14,6,1,3,12,18,4,10,5,9,11|16:XORMIX,78:MUL,133:ROL,139:MIX,157:XOR,175:SWAP,233:ADD`
  - note 2: n2_answer.json (Mealy machine; input 220 chars, sha 8913a094...)
  - note 3: n3_answer.json (packed-VM: fields [0,1,2] masks [148,152,39], 16 regs)
  - note 4: n4_answer.json (grid 310122033321220123222133001300133030|H11,H16,H21,H29,H46,H48,H55)
  - note 5: n5_answer.json (25-node graph, 68 edges, export perm)
  - note 6: n6_answer.json (ANF degree-2 bit permutation + message)
  - note 7: n7_answer.json (RPN calc: KS448E5XDNQD2ADN9WRH836BPYMVURP497V8S2B9F5QCDQ5FYL734WFK46NV|ez:MUL,ko:MIX,mi:SUB,ra:XOR,su:ADD,ve:ROL)
  - note 8: n8_answer.json (918|301222221011033301221)
  - note 9: n9_answer.json (Mealy decode, sha-verified)
  - note 10: n10_answer.json (48620, F65537 affine)
  - note 11: n11_answer.json (16,4,4,-13,-7,18,-10,-11)
  - note 12: n12_answer.json (SL397BVFG2TMG2F9BFKLF8DMWK6W78RV)
  - note 13: n13_answer.json (42847)
  - note 14: n14_answer.json (12 regs, opcodes {68:ROT,88:ADD,110:SWAP,144:ANDXOR,178:XOR,204:MIX,229:MUL})
  - note 15: n15_answer.json (5dc593ec981d0f8d, modmap {120:3,125:11,155:7,177:5})
- note 16: SOLVED by subagent: `-139,-42,17,123,-1,2,64|16,52,72,88,108,116`
  KEY INSIGHT: 'divisors: [12, 48]' and 'clock_shifts: [-3, 3]' are INCLUSIVE
  RANGES (12..48, -3..3), not sets! True d=17 (inside the range). My exhaustive
  sweep over {12,48} was doomed; the second-difference slope (-0.47) and the
  2*pi*sqrt(17)=25.9 oscillation period I measured both pointed at d=17.
- note 17: SOLVED: dual affine models (genuine = 23/48 MINORITY of A), B perm
  direction canonical[i]=B.features[sigmainv[i]], gain=3 bias=-36 quant q=11;
  gain-calibration is floor((gain*level+bias)/11)*11 (no model coefficients).
- note 18: SOLVED: CA rule 80, export rotation 2 (generator convention:
  exported[i]=canonical[(i-r)%W]; my rotl(.,45) convention = same physical op),
  initial rows 38001934046985, 104447893547368 (rewound 3612 steps).
- note 19: SOLVED: CYK cost 181 (my first DP said 527 due to loop-var leak:
  `for s in syms: dp[...]=...` then using leaked s outside the loop).
- note 20: SOLVED: packing perm (0,3,1,2) masks [255,92,217,99], opcodes
  {29:SWAP,87:ADDSUB,184:ROL,193:XOR3}, initial regs 32c34bab76f620f51ce1a8ba7446ba80
- note 21: LITERAL FLAG (not JSON): BYPASS_CTF{7h3_l47ch_k3p7_175_pr0m153}

### GOTCHAS THAT COST TIME (do not repeat)
1. Backtracking matching: `if i not in sigma` checks KEYS not used values ->
   phantom "no solution". Use a `used` set.
2. Tuple-assignment SWAP via r.__setitem__(a,r[b]), r.__setitem__(b,r[a]) is
   BROKEN (r[a] overwritten first). Use temp var or r[a],r[b]=r[b],r[a].
3. execute_code kernel state persists across cells: stale `inter`/`sigma`
   variables poisoned later cells. Reset kernel or use unique names.
4. Note 2 corruption: "second emitted bytes may be wrong" includes bytes that
   COLLIDE with other transitions' outputs - strict first-emission checks show
   6 "violations" that are actually corrupt colliding bytes. End-state
   consistency (704/704) + recording CRC32 is the real validator.
5. Note 4: row/col totals are ROW/COL indicator sums, not unit vectors.
6. Page chain: page_decrypt(nb, n, prev) in notebook48.py raises on bad
   prev-answer - it IS the ground-truth oracle for each note's answer string.

## CHALLENGE 85 - tweaked (solved, for the record)
PIE x86-64, tables in .data are ZERO at rest; entry.init1 (0x1140) fills them:
  K1(0x4120)=eK1^M, K2(0x40e0)=eK2^M, R(0x40a0)=eR^M, TGT(0x4060)=eTGT^M,
  SBOX(0x4160,256B)=eSBOX^M, where M = 0x3c if ptrace(TRACEME) succeeds else 0xC3
  (anti-debug: debugger => wrong keys => "tweaked").
e* tables at .rodata: eTGT 0x20e0, eR 0x2120, eK2 0x2160, eK1 0x21a0,
eSBOX 0x21e0 (50B each, SBOX 256B). Check (len==50 input):
  rol8(K1[i] + SBOX[input[i]], R[i]&7) ^ K2[i] == TGT[i]  per byte.
Invert: SBOX[c] = ror8(TGT[i]^K2[i], R[i]&7) - K1[i]; c = SBOX^-1[...].
Flag: BYPASS_CTF{tw34k3d_sb0x_n0t_4es_tr4c3_m3_1f_u_c4n}
Gotchas: r2 symbol labels were shifted (trust rip-relative comment addresses);
verify_license/44-byte path is a decoy that just prints "Access granted.".

## LOCAL TOOLING
- radare2 + MCP r2 tools (open_file/analyze/decompile_function/disassemble/hexdump)
- python: z3-solver 5.4.1, capstone 5.0.6, unicorn 2.1.4 (NO numpy, NO ghidra)
- r2 decompiler (pdc) works OK for small x86-64; read rip-relative comments for
  real addresses.

## WEB RESOURCES (researched)
VM/bytecode RE:
- https://hanh.me/posts/custom-vms-in-ctf - opcode taxonomy, data-flow tracing
- https://github.com/yaklang/hack-skills/blob/main/skills/vm-and-bytecode-reverse/SKILL.md
- https://ctftime.org/writeup/29268 (redpwn 2k: translate VM to python + z3 BitVecs)
- https://ctfbase.com/writeup/20260611_hackthebox_vvm (recovered opcode sets)
- https://happycppd.github.io/NxTWebsite/writeups/bone-machine.html (stack-VM + anti-debug salt)
8051/hardware/VCD:
- https://github.com/debugthings/ghidra_8051tools (Keil 8051 Ghidra lang)
- https://datanoisetv.github.io/practical-reverse-engineering/part3/16-8051 (r2 8051)
- https://xesxor.com/writeups/custom-other-hardware-grandfather-s-postcard (VCD+UART decode py)
- https://tinhatinh.github.io/CTFWU/en/posts/h7ctf-2026-quals-ghost-on-the-bus (multi-channel VCD, baud from gap histogram)
- https://feyrer.de/CTF/HTB-CyberApocalypseCTF2026-SaltCrown/Hardware-CadenceInTheCord/writeup-Hardware-CadenceInTheCord.html (baud from narrowest pulse; covert timing channel)
- https://lephuduc.github.io/posts/midnightsun-2024 (sigrok-cli -P uart:tx=D0)
- sigrok-cli manual: https://sigrok.org/wiki/Sigrok-cli  (-i file.vcd -P uart:baudrate=... -A uart=rx_data)
- PCF8574/I2C layer-stack: https://cornfield.sh/htb-mission-pimpossible , https://d3vn0mi.com/blog/htb-challenge-mission-pinpossible
Crypto-constants ID:
- https://reverseengineering.wiki/index.php/Technique:Identifying_cryptographic_constants (AES S-box/T-table bytes)
- https://goggleheadedhacker.com/blog/post/reversing-crypto-functions-aes (T-table identification)
r2/rizin cheat: https://picoctfsolutions.com/posts/radare2-rizin-ctf
Mealy/DFA inference idea bank: majority-vote BFS over transition observations
(used in note 2/9 - robust to <50% corruption per transition).

## SUBMISSION RECIPE (works)
cookie = dumps/cookie_header_auth.txt; GET /challenges -> regex csrfNonce'"([a-f0-9]+)"';
POST /api/v1/challenges/attempt {challenge_id, submission} with CSRF-Token header.


## SOLVED THIS SESSION (2026-12-27)
- ch52 The Reservoir Crossing: SOLVED, flag submitted OK:
  BYPASS_CTF{c4rry_7h3_w319h7_70937h3r}
  Method: artifacts/reservoir.txt = 3 opt tasks -> token = sha256(compact json
  [[17,5,0],[250,30,3821],[72,[3,0,4,6,7,2,5,1]]]) =
  118b96c7e5f9b1decd189f4e6955a19baffb89e48e04ab35275c3614cf02c3ab
  then 21-page sealed chain (key=sha256(prev_answer|salt), HMAC-SHA256(key,
  u16be(n)|u32be(ctr)) stream XOR base64 body, zlib) - solvers in
  scratch/ch52_n*_solve.py, answers ch52_n*_answer.txt, unsealer ch52_unseal.py.
- ch29 Jackson's Lost Patrol: affine mod31 grid puzzle SOLVED
  (token 84c2d823c04c88f5cbf98cb6421a44bf1d0746111117c3571cb3968be404380b
  decrypts the caPT chunk archive -> Jackson's Lost Patrol.png 1910x1280 with
  field-record + 17-chunk SHAKE256 chain "BT" domain; chain needs the
  "recovered dispatch" initial string = atlas/plates/range2/faults/dispatch(B32)
  puzzle; NOT yet solved. Scripts scratch/ch29_*.py, scratch/ch52_unseal.py.
  NOTE: flag is NOT the token hash (attempted, incorrect).
- ch3 Sanity: browser driver scratch/s3w2.py (patched captcha case-variants,
  VLM parsing fixed) running in background; rule 10 captcha is case-sensitive.


## UPDATE 02:40 (ch3 + ch31)
- ch3 Sanity Check: SOLVED. Watcher (s3w2.py bulk-captcha variant) won the game:
  "Slow as a Sloth | Sanity check passed" -> Reveal flag ->
  BYPASS_CTF{sanity_a6ef1f3fd95e5aab695b0ad5cada8fe5489b323c28fa9ad2}
  (CTFd says already_solved/correct - game auto-credits). Reveal script:
  scratch/s3reveal.py (boot -> click "Reveal flag").
- ch31 FEDRA Blackout Logs: PARTIAL. Recovered + VERIFIED archive (sha
  e112673d77a2b61c21d073b6b7a22013b4f11441e722356f6b087df7a8518fc9):
  BLKCAP7 drive -> tag wiring (bit perm + XOR 8420) -> 1383 BSEC records ->
  root kind5 (logical 7095 gen 19) -> kind4 -> 41 kind3 -> 205 extents
  (lanes + XOR parity, all digests OK) -> concat -> trunc 1045182 -> zlib ->
  scratch/ch31_archive.bin (BLKT2). Scripts: ch31_parse.py / ch31_recover.py.
  BLOCKED at BLKT2 inner layer: sectors PLX4 (435, 35 bad CRC) / PLF2 (288) /
  HIX2 (120) / CLK2 (30); 17 PLX4 sequences = SHAKE256 chain domain "BA",
  initial "recovered dispatch" (again unknown). Archive JSON says PLX4 parts
  (part0 first) -> inflate -> PLR4 container (files). Doc lines:
  CLK2 medium:u8 reference:u32 local:u32 / HIX2 seq:u16 tick:u32 id:8 prev:32
  sha256:32 / PLF2 medium:u8 local:u32 fragment:16 /
  digest=SHA256(seq|tick|id|prev|payload); payload=(A|B) XOR prev /
  "D,index:u8,size:u8,data; N=notation; stream=zlib".
  NOTE: literal prev "recovered dispatch"/"B32" tried - fail.
- ch29: unchanged (token ok; chain prev "recovered dispatch" unknown).
