# MJPEG Exposure Plates -> Keyed Polybius Square -> Shifting Row Cycle (BypassCTF The Shifting Transmission)

## Category / root cause
Crypto/forensics challenge in a 780-frame MJPEG AVI (720x405, 12 fps), mostly duplicate frames
separated by 2-frame dark "SIGNAL INTERRUPTION" cards. The video embeds instructions and 10 damaged
"exposure" plates of a 5x5 keyed alphabet (I/J merged) that undergoes a fixed 7-move row-shift cycle
(8 genuine states). Two plates are corrupted. The final card gives a 40-symbol ciphertext.
Root mechanics: (1) recover the 25-letter master square from sparse, rotated plate observations
via column invariance; (2) order the 8 genuine plates into the row-walk cycle; (3) invert a
Polybius-square (row+1,col+1) encryption across the 8 states, 5 letters per state.

## Diagnostic methodology
1. **Deduplicate frames first.** Extract MJPEG with `ffmpeg -c:v copy` (fast, lossless), then hash
   downscaled grayscale frames. 780 frames -> 16 unique frames, 26 runs. Read the run-order to find
   title, protocol, operator logs, 10 plate frames, and the final transmission card.
2. **Extract the spec from the video text** (recovery protocol, row sequence, transmission log).
   Key facts: 10 exposures / 8 genuine states, 2 corrupted; one 5x5 master; I/J share I; blank =
   erased; amber notch = original top-left; if notch lost infer orientation; each symbol appears
   once; columns never move; compare plates, not serials.
3. **Detect grid + notch programmatically.** Grid borders are long bright vertical/horizontal lines
   (fixed 5x5 boxes). Amber notch is a high-R/G, low-B square just outside a grid corner:
   `TL` => orientation 0; `BL` => rotate displayed grid 90° CW (`(r,c)->(c,4-r)`) to put the
   original top-left at top-left. Plates with "MARK LOST" have no amber pixels.
4. **Cluster glyph bitmaps, don't eyeball.** Threshold each cell (>180), crop the 42x30 glyph mask,
   normalize and cluster by Hamming distance. 55 visible cells collapse to exactly 25 clean clusters
   (min inter-cluster distance 72) = alphabet A-Z minus J. Assign letters once per cluster.
   Watch the blocky V vs U distinction (V = verticals then diagonals to center; U = full verticals + flat bottom).
5. **Use column invariance to identify the corrupted plates and orientations.** Since columns never
   move, any letter visible in two genuine plates must be in the same column in both. Brute force
   4^k orientation combos for MARK LOST plates x C(10,8) subsets; keep subsets with zero shared-letter
   column conflicts. Here this uniquely excluded the 2 corrupted plates (Q3, B7; Q3 has a notch but
   its letters conflict) and fixed every remaining orientation (W2 k=2, H5 k=3, K6 k=3, C3 k=2, M1 k=3,
   G9/F2 k=1, D8 k=0).
6. **Order the states with the row-walk rule.** State row permutations (base-row index per display row):
   S0=[0,1,2,3,4], S1=[1,0,2,3,4], S2=[1,2,0,3,4], S3=[1,2,3,0,4],
   S4=[1,2,3,4,0], S5=[2,1,3,4,0], S6=[2,3,1,4,0], S7=[2,3,4,1,0].
   Try all 8! plate->state bijections; require that every visible letter maps to one base cell, that
   one base cell never receives two letters, that each letter maps to exactly one base cell, and that
   all 25 base cells are covered. Exactly one bijection survives (C3=0,K6=1,F2=2,W2=3,H5=4,M1=5,D8=6,G9=7)
   and yields the master square (state 0), e.g. `NYCIF/KVXMW/LAGHZ/BDQEU/SRPTO`.
7. **Decrypt with the stated direction.** 40 ciphertext symbols split into 8 groups of 5; group g
   uses state g (wrap to state 0 after state 7). "To encipher move one row down and one column right"
   => to decrypt locate the ciphertext symbol and move one row UP and one column LEFT (wrap both axes).
   The result is plaintext: `ASHES REMEMBER EVERY FOOTSTEP THROUGH THE SNOW` (word lengths 5-8-5-8-7-3-4
   confirm). Lowercase + underscores -> `BYPASS_CTF{ashes_remember_every_footstep_through_the_snow}`.

## Pitfalls
- Contact-sheet OCR misreads plate serials as "EXPOSURE 03" etc.; read zoomed grids. Serials
  (G9,M1,W2,...) are explicitly "NOT A STATE NUMBER" — do not order states by them.
- Reflection is NOT needed here: only rotations from the amber notch / lost-mark inference.
- The two corrupted plates include one with a valid-looking notch (Q3); only letter/column consistency
  exposes it.
- Row-walk sequence is not a simple cyclic rotation: after 4 down-moves of row 0, the new top row
  makes 3 down-moves; use the exact S0..S7 permutations.
- Decrypt direction is the inverse of encryption (up-left, not down-right).
