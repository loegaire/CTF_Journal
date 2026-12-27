# Challenge 64 — "The Brick Tax" (BypassCTF 2026-27, Steganography, 150)

**Status: SOLVED — flag verified "correct" via submit_flag.py.**

Flag: `BYPASS_CTF{0n3_p3bbl3_07h3r_w4y_70_v1c70ry}`

## Artifact
- `/home/thinh/ctf/bypassctf/artifacts/extracted/64/The_Brick_Tax.png` (2118x2118 RGB, md5 8286dfe91db43fe3f478593ef5fba60f), unmodified.

## Pipeline (what actually worked)

1. **Image → 353x353 grid (6x6 px cells).**
   nR = (G−R)//2, nB = (G−B)//2 per 6x6 block (2-bit arrays; values 0..3).
   Two registration marks in each of R-space and B-space give an affine alignment of the B layer
   into R-space over Z_353 (see `A_aligned.npy`; derivation in prior agent log: qx=(238(x−5)+19(y−68)+73)%353,
   qy=(266(x−5)+303(y−68)+301)%353).

2. **XOR ink model (the key correction this session).**
   `Y = (A ^ nR) & 3` (NOT `(A − nR) % 4`; the additive model only "worked" because XOR2 damage on odd nR
   masqueraded as damage). Under Y:
   - frame (background) Y = k = pi(0), constant per stone: k∈{0,1,2,3};
   - payload cells Y = pi(P) with ink-XOR2 damage (`Y = pi(P)^2`) — verified 159/160 undamaged text cells on stone 9,0;
   - `pi` is a per-stone permutation, payload stored under a dihedral rotation.
   Reading = (nm∈8 dihedral, pi∈24 perms with pi[0]=k). Candidate canonical value at a cell = {tr, f(tr)},
   tr=inv[Y], f(x)=inv[pi(x)^2].

3. **Tile layout (24x24).** Corners at inset 1: canonical TL=3, TR=2, BR=1, BL=0 (ink pi(v) or pi(v)^2).
   Edges N=(4..18,0), E=(23,4..18), S=(4..18,23), W=(0,4..18): 15-bit Hamming(15,11) code, even parity,
   data at 0-based positions [2,4,5,6,8,9,10,11,12,13,14] (LSB first), parity at [0,1,3,7].
   Codebook (seam values) = [0,3,5,6,8,11,13,14,17]; the 11-bit data value IS the seam value directly
   (not the index); `seam_id` used later in formulas is the INDEX in this codebook.
   Edge bit recovery: non-ambiguous pi (pi[1]≠pi[0]^2): bit = unique b with tr∈{b,f(b)};
   ambiguous pi (pi[1]=pi[0]^2): naive bit=(tr==1). Hamming decode accepts nearest codebook codeword
   at distance ≤2 (damage); distance-2 words can tie between several codewords (keep all as candidates).
   Core 16x16 at (4,4), 2-bit quads → 64 bytes: serial U16 BE (0..1), 4 costs U16 BE (2..9),
   54-byte receipt (10..63).

4. **Reading disambiguation.** Every stone has exactly ONE reading with zero damaged corners (cbad=0).
   That reading gives clean text (or clean hex) for the receipt; the other readings are garbage.
   (This resolved the remaining 31 two-option stones; decoy all-zero-seam readings come from
   non-ambiguous pi decodes and are discarded.)

5. **Wall assembly.** The 100 receipts are 54-byte chunks of a 5400-byte stream; concatenated in **wall
   order** (row-major of the assembled 10x10 wall) it starts with U16 BE length = 3435 and a JSON document.
   Seam constraints alone are underdetermined (9 seam values, DFS found a valid-but-wrong tiling).
   Text continuity fixes rows 0–1: 9,9 2,8? → see `wall_solution.json`; concretely
   row0: 9,9 2,1 4,4 9,0 3,7 0,4 3,8 0,2 7,1 5,3
   row1: 9,6 7,2 2,0 1,5 2,2 7,7 3,9 8,8 4,7 2,7
   row2 starts 3,0 0,8 (~"…text SHA256.","sealed_payload":"zlib-compressed load-t" + "est record","sealed":{"ciphertext":"…").
   DFS over the remaining cells with seam constraints + "stream parses as length-3435 JSON" gives the
   unique wall: `wall_solution.json` (rows listed in `receipt_stream.json.bin` order).
   Verified: `sha256(compact JSON of serials in wall order) == 840feb2a6af94f47c2e1bcda6377076ee481ea5faf593ebea76935498427f587` (wall_sha256).

6. **Receipt JSON (3435 bytes) + sealed payload.**
   Fields: inventory (domino-tiling rules), minimum_cost=340037, wall_sha256, wall_check, material
   (format of the domino material), envelope_spec, sealed_payload, sealed{ciphertext(hex,1094 B), sha256}.
   - Tiling: 50 dominoes cover the 10x10 wall, 24 vertical ("D", right/down), each domino cost = sum of
     the two facing costs (brick costs order top,left,bottom,right); seam contribution
     `(seam_id*(r+1)+3*(c+1)+(7 if D else 1)) mod 11` at the top/left brick; stamp contribution
     `((serial1 XOR serial2)+seam_id*(c+1)+7*r) mod 7`; constraints: sum seam ≡ 7 (mod 11),
     sum stamp ≡ 3 (mod 7); minimize total cost.
   - Profile DP (10-bit mask, vertical count, seam mod 11, stamp mod 7) → min cost 340037 (unique),
     matching minimum_cost. seam_id = codebook INDEX (value-based gives 338319 ≠ 340037).
   - Material = compact JSON array, row-major top/left endpoints: `[[r,c,"R"/"D",s1,s2,seam_id],…]`
     (50 entries). Key = SHA256(material).digest(); keystream = concat HMAC-SHA256(key, u32be(counter))
     for counter=0,1,2,…; XOR ciphertext → zlib → plaintext (sha256 verified == sealed.sha256).
   - First plaintext (2432 B): a second puzzle ("register") over the 50 dominoes as supports:
     50 bits, exactly 25 ones, sum((i+1)*bit_i) ≡ 7 (mod 17), 136 weighted XOR observations
     [i,j,p,w] (disagree if bit_i XOR bit_j != p), minimize total disagreement (upper bound 131),
     "material": array of all 50 facing bits in matching order, same envelope standard.
   - Solved with MILP (scipy.optimize.milp, HiGHS): optimum disagreement = 125, bits
     `00010110001010111010011000111101001111010011000101`. Material2 = compact JSON array
     `[0,0,0,1,…]`; same envelope → plaintext sha256 matched sealed.sha256
     (060df01bbf22d85b2c6b1a75d218962f3044f70533dee06d4bc7200ec3cae27c).
   - Second plaintext (43 B, raw ASCII): `BYPASS_CTF{0n3_p3bbl3_07h3r_w4y_70_v1c70ry}`.

7. **Verification:** `python3 -I scratch/submit_flag.py 64 'BYPASS_CTF{0n3_p3bbl3_07h3r_w4y_70_v1c70ry}'` → `{"success": true, "data": {"status": "correct"}}`.

## Key pitfalls / bugs fixed
- ADD (A−nR) vs XOR (A^nR): the frame filler is Y = nR ^ k; the additive model makes the frame look
  half-damaged for odd k. XOR is the true model.
- Hamming(15,11) encoder parity rule: parity bit at 1-based position P covers 1-based indices q with (q & P)≠0
  (must use q+1 when looping 0-based) — an early reimplementation had weight-5/6 codewords.
- Canonical read: after building tr[y,x]=inv[Y[d4(nm,x,y)]], read canonical cells at tr[cy,cx]; do NOT
  apply d4 again.
- Word-DP over 16-candidate byte sets confabulates rare dictionary words; the correct text is the
  **undamaged hypothesis** (tr bytes) with rare ink-XOR2 damage — read that first.
- Seam-only wall DFS finds valid but wrong tilings (9 seam colors) — the receipt stream (JSON) is the
  disambiguator; fix the text-chain prefix and require the length-prefixed JSON to parse.
- Seam tie at Hamming distance 2 → carry candidate sets; wall matching resolves them.
- `seam_id` in the tiling formulas is the codebook INDEX (CB.index(seam_value)), not the value.

## Files (scratch/64)
- `xor_true.json` — per stone: true (cbad=0) reading, seams (sets), serial, costs, core bytes.
- `xor_readings.json`, `xor_cands.json`, `xor_opts.json` — intermediate reading/candidate enumerations.
- `wall_solution.json`, `wall_seams.pkl` — assembled 10x10 wall and confirmed seam values.
- `receipt_stream.json.bin` — 5400-byte stream in wall order (length 3435 + JSON + binary tail).
- `dp_layers_fixed.npz`, `tiling_moves.pkl` — tiling DP layers and optimal moves (R/D/skip).
- `plaintext.bin` — first envelope plaintext (second puzzle JSON).
- `support_bits.json` — optimal 50 support bits; `final_plaintext.bin` — flag bytes.
- `solve_final.py` — reproduction from the scratch intermediates.
- Older prior-session files (decode_all.py, decoded_all.json, seams_table.json, best_reading.json, cand_all.json, solution.json, …) kept untouched.
