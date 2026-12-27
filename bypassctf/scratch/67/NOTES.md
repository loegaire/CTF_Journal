# Challenge 67 — The Shifting Transmission (Cryptography, 150 pts) — SOLVED

Flag (verified correct via submit_flag.py): `BYPASS_CTF{ashes_remember_every_footstep_through_the_snow}`

## Artifact
`artifacts/67/The_Shifting_Transmission.avi` — RIFF AVI, MJPEG 720x405, 12 fps, 780 frames (65 s), 45.7 MB.
Everything needed is in the video. 16 unique frames (25 scene runs), separated by recurring 2-frame dark
"SIGNAL INTERRUPTION" frames. Specs in `scratch/67/frames/` (f0001..f0780.jpg extracted via ffmpeg -c:v copy),
unique frames in `scratch/67/uniq/`, zoomed plate crops in `scratch/67/zoom/`.

## Video content (unique frames)
- u0 f0001 (42f): title "GREYHAVEN / RELAY ARCHIVE — THE SHIFTING TRANSMISSION", 17 SEPT 2034, CASE GH-17.
- u1 f0043 (90f): RECOVERY PROTOCOL
  - 10 EXPOSURES / 8 GENUINE STATES. TWO EXPOSURES ARE CORRUPTED.
  - ONE 5x5 MASTER / I AND J SHARE I. BLANK CELLS = ERASED LETTERS.
  - DO NOT ALTER ANY VISIBLE LETTER. AMBER NOTCH = ORIGINAL TOP-LEFT.
  - IF NOTCH LOST INFER ORIENTATION. EACH MASTER SYMBOL APPEARS ONCE.
  - SELECT ONE CONSISTENT EIGHT-STATE CYCLE.
- u2 f0133 (84f): OPERATOR LOG / ROW SEQUENCE
  - BEGIN WITH A KEYED 5x5 ALPHABET.
  - FIRST ROW WALKS DOWN FOUR TIMES. SWAP IT WITH THE ROW DIRECTLY BELOW.
  - THEN THE NEW TOP ROW WALKS DOWN THREE TIMES / SAME ADJACENT SWAPS.
  - START + SEVEN MOVES = EIGHT STATES. COLUMNS NEVER MOVE. COMPARE THE PLATES / NOT THE SERIALS.
- u9 f0397 (84f): OPERATOR LOG / TRANSMISSION
  - FIVE LETTERS PER STATE / IN ORDER. TO ENCIPHER MOVE ONE ROW DOWN AND ONE COLUMN RIGHT.
  - WRAP AROUND AT EVERY EDGE. AFTER STATE EIGHT RETURN TO FIRST. RECOVER THE ORIGINAL MESSAGE.
  - THE TRANSMISSION FOLLOWS THE FULL CYCLE
- u15 f0661 (120f): FINAL TRANSMISSION
  - RELAY OUTPUT / 40 SYMBOLS: `QYUOY XOFOF ROXOG FXPSK NFYFO IFWCN KEUFU OVAKN`
  - WORD LENGTHS: 5-8-5-8-7-3-4; LOWERCASE / JOIN WORDS WITH _; SUBMIT BYPASS_CTF{...}

## The 10 exposure plates (5x5 grids, many blank)
Plate frames and detected amber notch (original top-left corner):
| plate | unique frame | MARK | notch | grid (display orientation, rows) |
|-------|--------------|------|-------|----------------------------------|
| G9 | u4 f0219 | PRESENT | BL (220,357) | `Z..W.` / `.E...` / `G...C` / `.....` / `.B...` |
| M1 | u5 f0252 | LOST | none | `..B..` / `.R...` / `C....` / `I...H` / `.....` |
| W2 | u6 f0297 | LOST | none | `.....` / `....N` / `.....` / `....L` / `..XVK` |
| Q3 | u7 f0325 | PRESENT | BL | `...O.` / `...T.` / `.X.V.` / `.P...` / `L....` |
| H5 | u8 f0364 | LOST | none | `..B..` / `...A.` / `C..G.` / `.T..M` / `...Z.` |
| K6 | u10 f0483 | LOST | none | `...N.` / `.....` / `...C.` / `.E...` / `..ZF.` |
| F2 | u11 f0512 | PRESENT | BL | `.Z...` / `.....` / `...QP` / `...D.` / `...B.` |
| B7 | u12 f0559 | LOST | none | `.....` / `M..I.` / `.....` / `S....` / `..B.V` |
| C3 | u13 f0593 | LOST | none | `O....` / `.E...` / `Z....` / `...V.` / `...YN` |
| D8 | u14 f0619 | PRESENT | TL (220,77) | `....Z` / `....U` / `.V...` / `S....` / `....F` |

Glyph clustering: all 55 visible cells form exactly 25 distinct bitmap glyphs (the 25-letter alphabet A-Z minus J).
Clusters in `scratch/67/clusters.png`: C0 Z, C1 W, C2 E, C3 G, C4 C, C5 B, C6 R, C7 I, C8 H, C9 N, C10 L,
C11 X, C12 V, C13 K, C14 O, C15 T, C16 P, C17 A, C18 M, C19 F, C20 Q, C21 D, C22 S, C23 Y, C24 U.

## Solving steps
1. Orientation from amber notch: notch BL → rotate displayed grid 90° CW to put original top-left at TL
   (`(r,c)->(c,4-r)`). So PRESENT fixed orientations: G9 k=1, F2 k=1, Q3 k=1, D8 k=0. MARK LOST plates: k∈0..3.
2. Columns never move → a letter visible in two genuine plates must have the same column in both.
   Brute force over 4^6 orientation choices for the 6 LOST plates + 8-of-10 subsets:
   ONLY 8-plate subset with zero shared-letter column conflicts is all plates except **Q3 and B7**
   (the two corrupted exposures). Orientations uniquely fixed:
   W2 k=2, H5 k=3, K6 k=3, C3 k=2, M1 k=3 (plus G9=1,F2=1,D8=0).
3. 8-state row-walk sequence S_s (rows as base-row indices):
   S0=[0,1,2,3,4], S1=[1,0,2,3,4], S2=[1,2,0,3,4], S3=[1,2,3,0,4],
   S4=[1,2,3,4,0], S5=[2,1,3,4,0], S6=[2,3,1,4,0], S7=[2,3,4,1,0].
   Brute force all 8! plate→state bijections checking base-cell letter consistency (same base cell ⇒ same letter;
   same letter ⇒ same base cell; 25 cells covered): exactly 1 solution.
   - state 0 = C3, state 1 = K6, state 2 = F2, state 3 = W2,
     state 4 = H5, state 5 = M1, state 6 = D8, state 7 = G9.
4. Recovered base (state 0) 5x5 master:
   ```
   N Y C I F
   K V X M W
   L A G H Z
   B D Q E U
   S R P T O
   ```
5. Decipher: 40-symbol relay output split into 8 groups of 5; group g uses state g (then wraps).
   Encryption moves plaintext one row DOWN + one column RIGHT in the state square (wrap); to decrypt move
   one row UP + one column LEFT. Result:
   `ASHESREMEMBEREVERYFOOTSTEPTHROUGHTHESNOW`
   → ASHES REMEMBER EVERY FOOTSTEP THROUGH THE SNOW (word lengths 5-8-5-8-7-3-4 exactly).
6. Lowercase joined with underscores → `ashes_remember_every_footstep_through_the_snow`.

## Verification
`python3 -I scratch/submit_flag.py 67 'BYPASS_CTF{ashes_remember_every_footstep_through_the_snow}'` -> status correct.

## Notes / dead ends
- cv2 is only in ~/.local (excluded by python3 -I); used ffmpeg to extract MJPEG frames and PIL/numpy to analyze.
- Contact-sheet OCR misread headers as "EXPOSURE 03" etc.; zoomed grids show headers are plate serials
  (EXPOSURE G9/M1/W2/Q3/H5/K6/F2/B7/C3/D8). "ARCHIVE SERIAL / NOT A STATE NUMBER" confirms serials are decoys.
- Two corrupted exposures are Q3 and B7 (Q3 has an amber notch but its visible letters conflict with the genuine
  column assignments; B7 is its mirror/decoy counterpart in the conflict graph).
