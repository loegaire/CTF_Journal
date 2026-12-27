# Challenge 13 — "When the Network Went Dark" (Crypto, 200, author jasuskixd)

Status: UNSOLVED (ch12 is solved and CTFd-verified; see ../12/NOTES.md).

## Artifact
- `/home/thinh/ctf/bypassctf/artifacts/13/when_the_network_went_dark.zip` (165 KB, 2 entries, no hidden
  slack; local headers checked, no comment/extra).
  - `cordyceps.py` (generator; copy at `scratch/13/extracted/cordyceps.py`)
  - `recovered_signal.json` (data; `scratch/13/extracted/recovered_signal.json`)
- Random parameters: `Q = (8191,8209,8219,8221,8231,8233,8237,8243,8263,8269,8273,8287)` (12 13-bit primes),
  `M=144`, `N=38`, `C=6`, `K=13`. All 12 moduli distinct; must NOT be treated as one field.

## Construction (from cordyceps.py)
- 144 profiles. For each t: `z_t ∈ {-2..2}^6` (uniform); `H[t] = φ(z_t)` where
  `φ(z) = [z0..z5, z0z1, z1z2, z2z3, z3z4, z4z5, z5z0, z0 z2 z4]` (13 entries, all small: |entries| ≤ 8).
- Per field i (12 fields, modulus q_i): random `S_i (38×6)`, `E_i (13×6)`; omitted set of 12 t's
  (partition of 0..143; each t is absent in exactly one field, present in 11). For each present t:
  random `a_t ∈ F_q^38`, `g_t ∈ F_q^*`, `b_t = a_t S_i + g_t (H[t] E_i) ∈ F_q^6`. Rows shuffled.
  Data row: `[t, g, a, b]` (t labels are explicit and shared across fields).
- `key = SHA256(b"CORDYCEPS/2\x00" + json.dumps([matrices, sorted(strains)], separators=(",",":")))`
  - `matrices = [S_0,...,S_11]` (38×6 each, in Q order) — REQUIRED exactly.
  - `strains` = for j=0..5: `canonical_strain([H[t][j] for t in range(144)])` = the z-column j (entries
    in {-2..2}), sign-normalised so first nonzero is positive; list sorted lexicographically.
- Transmission: nonce 16B; `ct = bytes(flag) XOR SHAKE256(b"radio\x00"+key+nonce)` (ct = 75 bytes);
  `tag = HMAC-SHA256(key, b"verify\x00"+nonce+ct)`. Nonce/ct/tag all in the JSON.
  => key = both all 12 S_i AND the 6 z-columns (canonical, sorted). No shortcut: key is a SHA-256.

## Reductions established (verified on a full-size synthetic instance, see below)
Let G_i = diag(g_t), A'_i = G_i^{-1} A_i, B'_i = G_i^{-1} B_i (row t of A' is a_t/g_t, etc.):
  B'_i = A'_i S_i + H_i E_i   over F_{q_i}.
- `V_i' := col(A'_i) + col(B'_i)` is 44-dimensional and computable (rank A'=38, rank B'=6, rank[A'|B']=44
  on all 12 real fields).
- `W := col(H)` (13-dim over each F_{q_i}); `K_i := col(H_i E_i)` (6-dim); `K_i = W ∩ V_i'`,
  `dim(W ∩ V_i') = 6`, `dim(V_i' + W) = 51`.
- **Problem is exactly: find 13-dim W spanned by the 13 tiny profile columns (norms 16–37) with
  dim(W ∩ V_i') = 6 for every field i.** Then K_i = H_i^{-1}... i.e. K_i = W ∩ V_i', S_i/E_i solved
  linearly from B'_i = A'_i S_i + H_i E_i (given H: E_i from Y_iG_iH_iE_i=Y_iB_i; then S_i; all unique).
- Equivalent dual statement: with Y_i a 94×132 basis of left-null(A'_i): U_i := Y_i B_i = M_i E_i where
  M_i := Y_i G_i H_i (94×13, rank 13). The known 6-dim Q̃_i := col(U_i) must be contained in
  M_i(F_q^13) = Y_i G_i(W), 13-dim. Equivalently with Z_i a basis of V_i'^⊥ (88-dim):
  rank(Z_i H_i) ≤ 7 (kernel C_i = col(E_i) ⊂ F_q^13, dim 6; rowspace(Z_i H_i) = C_i^⊥, dim 7).
- Per-field data determines ONLY V_i' and the 6 classes β_c = [B'_{i,c}] mod col(A'_i). Choosing S_i is
  exactly choosing the 6-dim graph K_i ⊂ V_i' over Q_6=V_i'/col(A'_i) (228 DOF per field = S_i).
  No per-field way found to pin K_i: the data is consistent with every lift, the constraint only bites
  globally (shared W / shared z).
- Dimensions (nice coincidences): K = 2C+1 = 13; N = C^2+2 = 38; rows/field = 132 = 3(N+C) = 3·dim V';
  dim V'^⊥ = 88 = 2·44; dim(V'∩W)=6; dim(V'+W)=51; 132−51=81; (88−7)=81; K−C=7 = dim W/Q; 12 fields
  and 12 omitted/field = 2C; M = 144 = (2C)^2.
- Counting: z-space = 5^{792} ≈ 2^{1840}; per field the WEAK condition (rank(Z_iH)≤12, kernel≥1) is
  satisfied by ~2^{852} z's, the strong condition (kernel 6) by ~0 (unique true z). Ignoring profile
  structure (h_t ∈ [-8,8]^13 only) leaves ~2^{678} (S,E) per field — the profile structure is essential.
  The 12-field weak condition has codimension 12·76 F_q ≈ 11856 bits > box entropy 7020 bits, so it
  also uniquely pins H in the box.
- Toric relations of the feature monomials (verified via integer nullspace): with g0..g5 = z, g6..g11 =
  cyclic products, g12 = triple: g6=g0g1, g7=g1g2, g8=g2g3, g9=g3g4, g10=g4g5, g11=g0g5, g12=g0g2g4.
  (I.e. the 7 "nonlinear" columns are Hadamard products of the 6 z-columns; no extra linear relation.)
- Gauge remark: a random 6×6 block C^L (top 6 rows of a basis of C_i) is invertible w.h.p.; after a
  change of basis one can take C_i = [I_6; A_i], i.e. K_i is spanned by 6 vector-valued cubic forms
  z_j + Σ_{l≥6} A_i[l,j] h_l ∈ V_i'. Same condition, no extra handle found.

## Experiments run (synthetic full-size instance: syn_gen2.py -> syn.json, syn_truth.json)
- `syn_gen2.py`: same parameters/Q/profile/seal/key; truth saved (zs, H, S, E, order).
- exp1/exp2: built V' correctly (columns of [A'|B']); dim V'=44, dim W=13, dim(V'∩W)=6.
  LLL on the preimage lattice of U=V'+W: norms 16.0–37.3, first 13 vectors span W (profile columns
  recovered). LLL on preimage of V' alone: ~5925 (no profile columns).
- exp3: intersection K=W∩V' (dim 6), lattice norms: K [2580.3,3042.7,3040.4,3160.5,3217.8,3374.7];
  V [5925.2,...]; W [16.0,...].
- exp4: a K-lattice short vector equals an EXACT integer combo H c (centered c≈±100, max|Hc|=654<q/2):
  no mod-q wrap. (Coefficient lattice C̃_i = {c∈Z^13 : Hc ∈ V_i'} has det q^7, rank 13, GH~356.)
- exp5: BKZ(10/20/30) on V'-preimage (132-dim): first norms 6402→5209→4371→3548 (GH of Λ_{V'} ≈ 1129;
  generic lattice points at 3500 number e^{~150} — profile combos at 2580 are hopelessly swamped).
- exp6: LLL on true K-lattice: first 6..50 vectors all lie in K (rank 6 mod q, span 13 with W); LLL on
  first 13 combos gives norms 2580–3948 (they Q-span W but are a non-saturated sublattice of index q^7).
- Checked LLL vectors of Λ_{V'} (first 30): NONE lie in W (not profile combos).
- V'^⊥ preimage lattice (det q^{44}, GH~56): LLL norms ~300–390 (real data comparable: 273–373).
  For short v (||v||≤~100), v·h_l is exact (no wrap). Image of Λ_{V'^⊥} under H^T is exactly the
  preimage lattice of L_i=C_i^⊥ (det q^6, GH~177), but we cannot compute it without H.
- Checked quotient ranks on synthetic: mod V', rank of the 6 z-classes = 6, rank all 13 = 7;
  mod col(A'), rank = 6 (z) and 7 (all) [i.e. W∩V'=K is a graph over Q6]; W's image mod V' is 7-dim.
- Real data sanity: all 12 fields rank A'=38, rank B'=6, rank[A'|B']=44; omission sets partition 144;
  no special rows (no g∈{1,q−1,2,q−2}, no zero a/b, no repeated a across fields, no repeated t per
  field); V'-/V'^⊥-lattice LLL stats match synthetic; transmission = nonce16/ct75/tag32.
- No 8×8-minor/Plücker shortcut finished: det([A'|B'][R]) = Σ_{|S'|=6} det([A'[R]|H[R,S']])·det(E_i[S',:])
  (Cauchy–Binet). The 6×6 minors of H are small integers (≤ ~6e7) and the Plücker coordinates of C_i are
  the other unknowns; sum runs over C(132,6) row subsets -> not tractable as written.

## Idea that WOULD finish it (if C_i or K_i were known)
If C_i = col(E_i) ⊂ F_q_i^13 (6-dim) were known for any ~4 fields, the equations Z_i H C_i ≡ 0 are
LINEAR in the 1716 entries of H (4·528=2112 eqs), and the true H has entries in [-8,8] (norm ~83) while
the solution q-ary lattice of det ∏q_i^{...} has Gaussian-heuristic shortest vector ~158 — a
Kannan/LLL-style hidden-small-vector recovery of H (dimension 1716) would in principle work. Then W
mod q_i ⊂ ... -> K_i = W∩V_i', E_i, S_i, and the z-columns (the 6 shortest of the 13 profile columns,
LLL on the preimage of V'+W) follow. The blocker is exactly: obtaining C_i (equivalently K_i) — the
data per field only pins V_i' (44-dim) and the 6 quotient classes, not the lift.
Equivalently stated: if C_i known, H^T(V_i'^⊥) ⊆ L_i = C_i^⊥ (88×7 linear equations on H);
blocker = computing L_i = C_i^⊥ = H^T(V_i'^⊥) from the data.

## What has been ruled out (don't redo)
- LLL/BKZ on the known V'-preimage lattice (profile combos swamped by generic short vectors; BKZ-30
  still 3548, and the lattice has e^{100+} vectors below that norm).
- LLL/BKZ on V'^⊥-preimage lattice (GN ~56, but its short vectors do not lie in W; H^T(V'^⊥) unknown).
- The weak "rank(Z_iH) ≤ 12" condition per field leaves ~2^{852} z's; not a per-field oracle.
- Any per-field linear-algebra identification of K_i from V_i' (S_i is genuinely free per field).
- Treating the 12 fields as one linear system (different moduli; only the small integer h_t/w couples
  them, so only via smallness/CRT).
- Small-integer relations c ∈ C_i: the coefficient lattice Λ_{L_i} has GH ~177 (not tiny); c ∈ C̃_i
  (strong) GH ~356; no small (e.g. |c|∞≤2) vector lies in C_i.
- z3 toy timed out on an underdetermined toy (z3 is available only under ~/.local/lib/python3.14 for
  python3.14; no ortools/pysat/pulp; scipy/numpy available; fpylll 0.6.4 in same ~/.local path).

## Possible next steps if revisited
1. Find any way to compute L_i = H^T(V_i'^⊥) (7-dim ⊂ F_q^13) or C_i from V_i' + classes — would
   immediately unlock the 1716-dim hidden-small-H lattice attack above.
2. Exploit the 12 fields jointly in the coefficient space: C_i ⊂ F_{q_i}^13 are 6-dim; the SAME
   coordinate subspace e_0..e_5 (the z-features) is distinguished (C^L gauge). Look for a cross-field
   relation via CRT on Plücker coordinates of C_i or via the small minors of H.
3. Try a CP-SAT/SMT/bitvector encoding of the bilinear system (z_t⎯∈{-2..2}^6; S_i,E_i 13-bit;
   product h·E as small×13-bit mult) — untested beyond the failed z3 toy.
4. Red team the author's other current-event challenges (ch32 Salt Lake Cipher, ch43 Cordyceps
   Transmission, solved in scratch/ch32, scratch/ch43) for a gadget that recurs here.

## Files
- `scratch/13/extracted/cordyceps.py`, `scratch/13/extracted/recovered_signal.json` (untrusted, read-only)
- `scratch/13/syn_gen2.py`, `syn.json`, `syn_truth.json` (synthetic full-size instance + truth)
- `scratch/13/exp1.py .. exp6.py` (linear-algebra/lattice experiments described above)
- `scratch/13/gen.py.bak` (copy of generator)
- `scratch/13/toy_z3.py` (failed toy)
- ch12 (solved): `scratch/12/NOTES.md`, `scratch/12/solve12.py`, verified flag
  BYPASS{the_last_ration_off_western_avenue_8d168f7023313690cb5ae2066e48d87c}
