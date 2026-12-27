# Skill: 2-bit ink permutation + Hamming seam jigsaw -> domino tiling DP -> HMAC envelope (BypassCTF "The Brick Tax")

**Category:** Steganography / image channel stego + reconstruction chain. Target: AI-meme PNG (2118x2118),
6x6-px cells = 353x353 grid, custom 2-bit "ink" encoding, 10x10 stone wall, then two answer-chained puzzles.

## Pattern / tells
- Smooth AI base image with a channel-difference payload: `nR=(G-R)//2`, `nB=(G-B)//2` constant per 6x6
  block, values 0..3 near-uniform. Two registration marks per channel pin an affine map (over Z_353) that
  aligns one channel onto the other.
- Payload hides as **ink permutations**: per stone `pi` ∈ S4 plus a dihedral rotation and optional XOR2
  "damage" per cell. Instruction sheet and 100 24x24 stones live in the difference layer.
- 24x24 tile layout: corners at inset 1 (canonical TL=3, TR=2, BR=1, BL=0); 15-dot edges (4..18) carrying
  Hamming(15,11) codewords (even parity, data at 0-based [2,4,5,6,8,9,10,11,12,13,14], LSB first);
  codebook `[0,3,5,6,8,11,13,14,17]`; core 16x16 at (4,4) = 2-bit quads -> serial u16be, 4 costs u16be,
  54-byte receipt.
- Receipts are 54-byte chunks of a length-prefixed (first u16be) stream cut in **wall order**; concatenated
  they form a JSON contract ("inventory", "wall_sha256", "sealed"{ciphertext,sha256}, ...).

## Decisive steps
1. **XOR, not add.** The payload relation is `Y = (A ^ nR) & 3`; the per-stone frame (filler) is
   `Y = pi(0) = k` constant. The additive model `(A-nR)%4` only looks right because for odd nR the XOR/ADD
   difference is exactly XOR2 — it masquerades as "damage" and hides the pattern. Frame Y constant per
   stone is the tell.
2. **Readings.** (nm dihedral, pi with pi[0]=k). Corner validity + edge Hamming decode (nearest codebook
   value at distance ≤2; keep ties as candidate sets) leaves a handful of readings per stone. The true
   reading is the unique one with **zero damaged corners** (cbad=0) — its `tr=inv(Y)` bytes read as clean
   text / hex; the others are garbage. Ambiguous pi (`pi[1]=pi[0]^2`) needs naive bit `(tr==1)`;
   otherwise bit = unique b with `tr∈{b,f(b)}`, `f(x)=inv(pi(x)^2)`.
3. **Receipt text = undamaged hypothesis.** Do NOT word-DP over the 16-candidate byte sets (confabulates
   rare dictionary words); print `tr` bytes directly — the text is clean except rare XOR2 cells.
4. **Wall = seam jigsaw + text chain.** Seam-only DFS is underdetermined (9 seam values). Fix the first
   stones from the JSON text chain (row-major continues the document), then DFS with seam constraints and
   accept only the tiling whose 5400-byte stream parses as the length-prefixed JSON. Verify
   `sha256(compact JSON of serials in wall order) == wall_sha256`.
5. **Domino tiling DP.** 10x10 wall, 24 vertical dominoes, pair cost = facing-cost sum
   (costs order top,left,bottom,right), seam contribution `(seam_id*(r+1)+3*(c+1)+(7 if D else 1))%11`
   with `seam_id = CB.index(seam_value)` (index, not value!), stamp `((s1^s2)+seam_id*(c+1)+7r)%7`;
   constraints sum%11=7, sum%7=3. Profile DP over (10-bit mask, vertical count, seam mod 11, stamp mod 7)
   → min cost 340037 (matches the JSON; unique). Material = compact JSON array of
   `[row,col,"R"/"D",s1,s2,seam_id]` in row-major top/left endpoints.
6. **Envelope.** key=SHA256(material); keystream = concat HMAC-SHA256(key, u32be(counter)) from 0;
   plaintext = ciphertext XOR keystream; check sha256; zlib.
7. **Stage 2.** zlib JSON = weighted Max-2-XOR over 50 supports (25 ones, sum((i+1)bit_i)%17=7, 136
   observations [i,j,p,w], minimize disagreement). Solve as MILP (scipy HiGHS): xor linearization
   `y<=xi+xj, y<=2-xi-xj, y>=xi-xj, y>=xj-xi`, residue via integer slack `sum((i+1)x)-17k=res`.
   Optimum 125 (≤ printed upper bound 131); material2 = compact JSON bit array; same envelope; final
   plaintext is the flag.

## Pitfalls
- Hamming(15,11) parity: 1-based position P covers 1-based q with (q & P)≠0; off-by-one in 0-based loops
  gives weight-5/6 codewords.
- Do not re-apply the dihedral inside the canonical tile: `tr[cy,cx]` is already canonical.
- Distance-2 Hamming words can tie between several codebook values — carry sets through the wall match.
- The "0 OUTSIDE / INTERNAL SEAMS EQUAL" rule is a matching constraint, not a layout hint; the survey grid
  is NOT the wall.
- `seam_id` in formulas is the codebook index; using the value shifts the optimum (338319 ≠ 340037).
- Compressed stage-2 ciphertext is only 43 bytes: it is raw ASCII, not zlib (the "same envelope standard"
  means the envelope, not the compression).

## Reference artifact
`/home/thinh/ctf/bypassctf/scratch/64/solve_final.py` (from aligned layers), `NOTES.md` (full log).
