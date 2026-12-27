txt = open('/home/thinh/ctf/bypassctf/scratch/ASSIST_BRIEF.md').read()
add = """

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
"""
open('/home/thinh/ctf/bypassctf/scratch/ASSIST_BRIEF.md', 'w').write(txt + add)
print("updated", len(txt + add))
