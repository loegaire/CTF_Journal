txt = open('/home/thinh/ctf/bypassctf/scratch/ASSIST_BRIEF.md').read()
add = """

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
"""
open('/home/thinh/ctf/bypassctf/scratch/ASSIST_BRIEF.md', 'w').write(txt + add)
print("updated", len(txt + add))
