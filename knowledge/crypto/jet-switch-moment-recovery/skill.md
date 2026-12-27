# Jet-Switch Moment Inversion (BypassCTF Firefly Archive)

## Category / root cause
A "moment encoding" of 21 planar 2-jets leaks far more than intended. The 351
stored coefficients are exactly a homogeneous degree-25 ternary form
    F(X,Y,Z) = sum_jets [ w0*L0^25 + 25*w1*L0^24*L1 + w2*(300*L0^23*L1^2 + 25*L0^24*L2) ]
with L0 = xX+yY+Z, L1 = X+sY, L2 = cY and random per-point weights (w2 != 0).
That is the moment form of order-2 jet functionals φ(f)=Σ[w0 f(p)+w1 Df(p)+(w2/2)D²f(p)]
along p(t)=(x+t, y+s t+c t²).  Because 351 F_p moments overdetermine the 21 points
and their (s,c) (147 F_p unknowns), the secret jets are fully recoverable.

The challenge pairs two encodings of the SAME points/slopes with different
curvatures: vellum = a-jets in the original chart, glass = b-jets pushed through
ψ = L ∘ C ∘ R (L,R ∈ PGL_3(F_p), C the standard Cremona involution [X:Y:Z]→[YZ:XZ:XY]).
The seal key needs the 21 records (x, y, c_b − c_a) in the original chart, so the
chart change must be undone.  Weights differ between the two archives, so
subtracting forms does not work.

## Diagnostic methodology
1. **Recognize the functional.**  Check whether encoded coefficients are
   homogeneous-form coefficients (binomial/multinomial factors) and whether
   moments are real (Galois descent: conjugate pairs + real line arrangement).
2. **Annihilator ideal = 2-jet contact conditions.**  For degree-d forms g,
   `g(∂)F = 0` iff g(p)=0, Dg(p)=0, D²g(p)=0 along every jet curve, i.e.
   g_X + s g_Y = 0 and g_XX + 2s g_XY + s² g_YY + 2c g_Y = 0.
   3 conditions per point → with N points, the kernel of `g ↦ g(∂)F` appears at
   degree d where C(d+2,2) ≳ 3N (here N=21 → d=10, kernel dim 3; d=9 is zero).
3. **Points from small-degree forms.**  Compute the F_p left kernel of the
   derivative map.  Common zeros of the 3 degree-10 forms are the points.
   Resultant Res_Y(g1,g2)(X) can be computed without CAS by Sylvester
   determinant evaluation at D+1 points + finite-difference interpolation
   (D ≤ d1·degX2 + d2·degX1).  Keep only roots in the field K=F_{p²}:
   gcd(Res, X^{p²}−X), split linear roots with gcd(X^p−X) + Cantor-Zassenhaus,
   split irreducible quadratics with EDF exponent (p²−1)/2; roots of
   X²+q1X+q0 in K = F_p[i] via sqrt(disc)=i·b with b²=−disc (p ≡ 3 mod 4).
   For each x, gcd over K[Y] of all kernel forms; extract y and verify.
4. **Jet slope/curvature for free.**  At each point pick a kernel form with
   g_Y ≠ 0:  s = −g_X/g_Y,  c = −(g_XX + 2 s g_XY + s² g_YY)/(2 g_Y).
   Validate on a synthetic instance from the generator whenever possible:
   exact match = your derivation of the functional is right.
5. **Undo a Cremona+projective chart from point sets alone.**
   - The 7 source lines of the arrangement map to 7 conics, each containing 6
     target points, all through 3 base points q_i = L e_i.  Because L,R are
     defined over F_p, the q_i are RATIONAL points (and conjugate conics pair up).
   - Find conics by enumerating 5-point subsets (C(21,5)=20349 fits; ~3 s),
     keep conics through ≥6 points; verify each point on exactly 2 conics.
   - Take a conjugate conic pair; their shared architecture point h is rational.
     Translate h to origin; the other intersections satisfy L1·Q2 − L2·Q1 = 0, a
     binary cubic whose 3 roots are the rational directions to the q_i
     (Cantor-Zassenhaus over F_p).  Verify candidates on all 7 conics.
   - L0 = [q1 q2 q3]; Q = C(L0^{-1}(target points)) is again a 7-line
     arrangement; fit the projectivity R0: source → Q by dual DLT on 4 line
     correspondences (7·6·5·4 candidates) and verify on all lines/points.
     ψ = L0 ∘ C ∘ R0 projectively (diagonal scalings cancel via C(Dv)=E(D)C(v)).
   - Pull target jets back with L0^{-1}, C, R0^{-1} using the same jet-transform
     routines as the generator (linear: transform_jet, quadratic: Cremona).
6. **Free consistency oracles.**  Recovered b-slopes must equal the vellum
   a-slopes at all points (0/21 mismatches); the HMAC over the decrypted
   ciphertext must verify; synthetic ground-truth runs must match.  Never
   report a flag without an authenticated oracle.

## Transferable lessons
- "Moment" or "truncated power series" encodings of point sets are apolarity
  problems: the annihilator ideal's low-degree kernel gives the support points
  and the local jet data by differentiation.
- Random weights are nuisance parameters, not a mask, when equations are
  overdetermined; they only preclude naive subtraction between archives.
- Birational chart changes (Cremona) composed with F_p-rational matrices leave
  rational fingerprints (base points, conic nets) that can be recovered from
  the point configuration alone.
- When a resultant root lies in F_{p²}=F_p[i] with p≡3 mod 4, square roots of
  non-squares d∈F_p are i·b with b²=−d, computable as b=(−d)^((p+1)/4).
