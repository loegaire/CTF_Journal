# Challenge 11 — Firefly Archive (Cryptography, 200 pts) — SOLVED

## Status
- Verified flag: `BYPASS_CTF{second_order_descent_7497eb5d25611640406119fd7a02f154}`
- `python3 -I scratch/submit_flag.py 11 '<flag>'` -> `{"status":"correct"}`.
- File dump: `dumps/verified_flags.json["11"]` updated.
- Clean reproducible solver: `scratch/11/solve.py` (dependency-free; ~7 s).
- Artifacts (unmodified): `scratch/11/challenge.py`, `jet_spec.py`, `instance.json`
  (from `artifacts/11/firefly-archive.zip`).

## What the scheme is (from challenge.py / jet_spec.py)
- `P = 2147483647 = 2^31-1`, `K = F_p[i]`, `i^2 = -1`, `DEGREE = 25`, `LINES = 7`,
  `POINTS = C(7,2) = 21` (not 15! the task brief miscounted).
- `geometry(rng)`: 3 conjugate pairs of lines + 1 rational line in P^2(K); the 21
  pairwise intersections are the points. Conjugate structure: 3 real points
  (each line intersection with its conjugate) + 9 conjugate pairs.
- `make_jets(points, rng)`: jets `(x, y, slope, curve_a)` and `(x, y, slope, curve_b)`
  at each point — same point and slope, different curvature; conjugate symmetry.
- `encode(jets, rng)`: 351 entries `[a,b,coef]` = coefficient of `X^a Y^b Z^(25-a-b)` in
  the homogeneous degree-25 form
      F(X,Y,Z) = sum_jets [ w0*L0^25 + 25*w1*L0^24*L1
                            + w2*(300*L0^23*L1^2 + 25*L0^24*L2) ]
  with L0 = xX + yY + Z, L1 = X + sY, L2 = cY, and random per-point weights
  w0,w1,w2 (w2 != 0).  I.e. F is the moment form of 21 order-2 jet functionals
  φ(f) = sum_jets [ w0 f(p) + w1 Df(p) + (w2/2) D^2 f(p) ] with D = d/dt along
  p(t) = (x+t, y+s t+c t^2).
- `vellum = encode(a-jets)`; `glass = encode(psi(b-jets))` where
  `psi = L o C o R`: R,L are random PGL_3(F_p) matrices (rational!) and C is the
  standard Cremona involution `[X:Y:Z] -> [YZ:XZ:XY]` (transform_quadratic_jet).
  Weights are independent random between the two archives.
- `seal`: `key = sha256(b'jet-switch/v1/key/' + ordered packs of the 21 records
  (x,y,curve_b - curve_a))`; pad = SHAKE256; ct = flag XOR pad; HMAC-SHA256.
  Records are in the ORIGINAL (vellum) chart and need exact K pairs.

## Attack (intended vulnerability: "hidden in the disagreement")
The moments are far more informative than intended: the 351 coefficients of F
determine the jets completely (well overdetermined: 351 F_p equations vs 147
unknowns).  In the language of apolarity, a form g of degree d satisfies
`g(∂)F = 0` iff g vanishes to order 2 along every jet curve:
    g(p)=0,  Dg(p)=g_X + s g_Y=0,  D^2 g(p)=g_XX + 2 s g_XY + s^2 g_YY + 2 c g_Y = 0
(3 conditions per point -> 63 conditions; degree-10 forms have 66 coefficients,
so the annihilator `I_10` is 3-dimensional; `I_9 = 0`, `I_11 = 15`).

Solver pipeline (all exact finite-field arithmetic):
1. **Recover jets from one encoding** (`recover_jets_from_encoding`):
   - Build the 66x136 matrix of `g -> g(∂)F` over F_p; left kernel dim 3 ->
     three degree-10 forms g1,g2,g3 (F_p coefficients).
   - Points are the common zeros of g1,g2,g3.  Compute `Res_Y(g1,g2)(X)` by
     evaluating the Sylvester determinant at D+1 points and finite-difference
     interpolation (D <= d1*degX2 + d2*degX1 <= 200); gcd with X^{p^2}-X gives
     the candidate x in K (linear roots in F_p + irreducible quadratics split by
     EDF, roots in K via sqrt(disc)=i*b, b^2=-disc).  For each x, gcd over K[Y]
     of g1(x,·),g2(x,·),g3(x,·); roots give y; verify all forms vanish.
     Result: exactly the 21 points.
   - Slopes/curvatures at each point from any form with dg/dY != 0:
       s = -g_X/g_Y,  c = -(g_XX + 2 s g_XY + s^2 g_YY)/(2 g_Y).
   - Validated on synthetic instances: 0 mismatches vs generator ground truth.
2. **Recover the chart psi = L o C o R** (needed to pull glass curvatures back):
   - The 21 glass points lie 6-at-a-time on 7 conics (images under psi of the 7
     vellum lines), all passing through the 3 base points q_i = L e_i, which are
     RATIONAL (L is in PGL_3(F_p)).
   - Find conics by enumerating C(21,5) 5-subsets, fitting the unique conic over
     K and keeping those through >=6 points -> exactly 7 conics, each point on
     exactly 2, all 21 covered.
   - Take one conjugate pair of conics (C, Cbar); their unique shared glass point
     h is rational.  Translate h to the origin; other intersections solve
     L1*Q2 - L2*Q1 = 0, a binary cubic whose 3 roots are the rational directions
     to q_1,q_2,q_3 (found by Cantor-Zassenhaus over F_p).  Verified on all 7
     conics -> q_1,q_2,q_3.
   - L0 = [q_1 q_2 q_3] (columns, Z=1).  Q = C(L0^{-1}(glass points)) is a
     7-line arrangement.  Fit the projectivity R0: P -> Q by matching 4 lines
     (DLT in the dual plane, D = R0^{-T}, enumerated 7*6*5*4 and verified on all
     7 lines and 21 points).  Then psi = L0 o C o R0 projectively (diagonal
     ambiguities cancel by C's scaling law).
   - Invert glass b-jets: apply L0^{-1}, then Cremona, then R0^{-1} using
     challenge.transform_jet / transform_quadratic_jet.
3. **Records and decrypt**: for each vellum point, record = (x, y, c_b - c_a).
   Sanity check: every recovered b-slope equals the vellum a-slope (0 mismatches).
   `key = key_for(records)`; HMAC verified; XOR with SHAKE256 pad -> flag.

## Verification
- MAC verified (`hmac.compare_digest` true).
- Slope check: 0/21 mismatches after undoing the chart.
- Synthetic end-to-end test (random seed 12345): recovered points/jets/key match
  the generator ground truth exactly (`scratch/11/work/pipeline_test.py`).
- Clean solver run: 7.0 s (`scratch/11/solve.py instance.json`).
- CTFd submission: correct.

## Files
- `scratch/11/solve.py` — clean dependency-free solver (imports artifact
  `jet_spec.py` + `challenge.py` only).  Usage:
  `python3 -I scratch/11/solve.py scratch/11/instance.json`.
- `scratch/11/work/pipeline_test.py` — synthetic ground-truth pipeline validation
  (uses sympy for the resultant).
- `scratch/11/work/real_run.py` — first solver run on the real instance (sympy),
  same result.
- Knowledge writeup: `knowledge/crypto/jet-switch-moment-recovery/skill.md`.

## Wrong/obsolete hypotheses (recorded)
- Brief said 15 points; actual POINTS = 21 (7*6/2).
- Tried "directly subtract the two moment forms" — impossible because the
  per-point weights are independent randoms in the two encodings; must recover
  each jet set separately and undo the chart.
- Initially expected the 3 base points q_i to be arbitrary K-points; they are
  rational (L in PGL_3(F_p)) which makes the direction cubic split over F_p.
