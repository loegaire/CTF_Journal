# Challenge 56 — The Silence of Fireflies (Forensics, 150 pts) — STATE

## Artifacts
- `/home/thinh/ctf/bypassctf/artifacts/56/The_Silence_of_Fireflies.zip` (sha256 48a54189...)
  containing Transmission_01.wav (7a59d06d...), Transmission_02.wav (706d6864...), Transmission_03.wav (70c68154...)
- Each WAV: 24 kHz mono 16-bit PCM, 233520 samples (9.73 s). Concatenation 1→2→3 = 29.19 s.
- Working copies: `/home/thinh/ctf/bypassctf/scratch/56/wavs/` (same bytes).

## VERIFIED FACTS
1. Fragment order 1→2→3 is contiguous and correct (Morse timing matches exactly across boundaries;
   spectrogram text is continuous across fragment clicks).
2. Layer A (700 Hz OOK Morse, decoded in order 1,2,3) = `BYPASS_CTF(D0NT_TRUST_Y0UR_34RS)`
   where `(` = -.--. and `)` = -.--.-.  Morse symbol timing (samples @24k): dot on=1854, dash on=5214,
   intra-gap=1506, letter-gap=4866, word-gap~9992.
   Submitted `BYPASS_CTF{D0NT_TRUST_Y0UR_34RS}` and `BYPASS_CTF{d0nt_trust_y0ur_34rs}` via
   `python3 -I scratch/submit_flag.py 56 '<flag>'` → both **incorrect** (so Morse is the decoy:
   "D0NT_TRUST_Y0UR_34RS" = "don't trust your ears").
3. Layer B (spectrogram text 1, band ≈5580–8000 Hz) and Layer C (spectrogram text 2, band ≈2390–4880 Hz).
   Both lines are upright, left-to-right, same font, roughly same glyph height (~2400 Hz).
4. Text grid: top line 16 glyphs, t≈0.50→28.81 s (pitch ≈1.78 s, proportional font, glyphs mostly touch);
   bottom line 11 glyphs, t≈0.78→19.87 s (pitch ≈1.74 s). 27 glyphs total. No word gaps / underscores /
   hidden glyphs found (checked gaps 4950–5480 Hz, 8000–12000 Hz, <2300 Hz, LSBs, WAV chunks).
5. Glyph classes (re-derived 2026-12-27 by bbox-normalized similarity with shift search, see work2/cluster2.py):
   Sequence (top 1–16 then bottom 1–11):
   1 B  2 A1  3 P  4 A  5 S  6 S  7 X7  8 X8  9 X9  10 A1  11 X11  12 U  13 X7  14 A  15 X15  16 X8
   17 X9 18 U 19 S 20 X8 21 S 22 P 23 X23 24 X7 25 X8 26 X9 27 X11
   Class equalities (verified corr 0.78–0.94): {B}, {A1:2,10}, {P:3,22}, {A:4,14}, {S:5,6,19,21},
   {X7:7,13,24}, {X8:8,16,20,25}, {X9:9,17,26}, {X11:11,27}, {U:12,18}, {X15:15}, {X23:23}.
   => 12 distinct glyphs. Pattern string: `B A1 P A S S X7 X8 X9 A1 X11 U X7 A X15 X8 X9 U S X8 S P X23 X7 X8 X9 X11`
6. Visual reads of glyphs (decorative serif/Tuscan-style font, heavy bulbous terminals, wide base serifs):
   B = stem + two bowls; A1(2,10) = top bar w/ left serif block + right end curled down + stem + base bar
   ("T/Y/P-like", NOT a V-shaped Y); P(3,22) = full round bowl centred on stem + base bar;
   A = triangle + full-width crossbar + detached slanted base bar; S = S with middle spur + wide base;
   X7 = left crescent (C-shape) + short middle bar + detached upper-right backslash stroke ("G/C/6-like");
   X8 = wide top bar with raised right block + left hook + stem curving left at foot ("T/J/7-like");
   X9 = top bar with right hook + left stem + middle bar + bottom bar ("E/F/£-like");
   X11 = loop-with-top-arc + upper-right blob + bottom curve ("S/5/8/3-like");
   U = U with detached top-left serif bar; X15 = top bar + top blob + left stem + right bowl + descender
   tail down-left below baseline ("Q/9/5/g-like"); X23 = Z-like with middle-left spur ("Z/2-like").
7. CONSEQUENCE: literal `BYPASS_CTF{...}` cannot be the spectrogram string, because pos10 == pos2 ('Y')
   whereas `BYPASS_CTF{` would need pos10='F'; also pos11==pos27 (same glyph) so pos11 cannot be '{'
   with pos27 '}'.
8. Language-model/word searches on pattern with A1='Y', U='U', A='A', S='S', P='P' found no plausible
   English phrase (DFS over 555k-word dict / 14k common words, beam LM). Assuming X7='_' the only
   candidate segmentation requires a 10-letter word matching `a??us?sp?` — none in dictionary
   (=> X7 is probably not '_').

## ATTEMPTED / FAILED
- Submissions: `BYPASS_CTF{D0NT_TRUST_Y0UR_34RS}`, `BYPASS_CTF{d0nt_trust_y0ur_34rs}` → incorrect.
- Font identification: rendered 4,847 local fonts (Google Fonts 4,778, cdnfonts, dafont, propfonts
  incl. Algerian/Jokerman/Ravie/Snap ITC/Saloon/Western/Playbill/Curly... , system fonts) and scored
  bbox-normalised IoU against 6 certain glyphs (B,P,A,S,E,U) → best avg 0.52 (fat sans fonts);
  scanned all fonts for 'A' with detached bottom bar → 28 hits, none resembling the glyph shapes.
  Font is NOT in the local collection.
- TrOCR-base-printed on line images → garbage ("PRICE", "=6999", "U.MY").
- ollama qwen2.5vl:3b (CPU only, ~10.7 GB RAM, slow): said "E" for the round-bowl P tile (unreliable);
  full-line transcription attempted (work2/vlm_top.png, vlm_bot.png).
- flips/rotations/top-bottom swap/boustrophedon/column interleave/Caesar/Atbash/QWERTY-Dvorak: no.
- no hidden glyphs in frequency gaps, no underscore glyph, no extra WAV chunks, LSB random.

## KEY FILES (this session)
- work2/cluster2.py, work2/sim27b.npy  — glyph similarity matrix (27 glyphs), class equalities.
- work2/render_chunks.py, TL0-2.png, BL0-2.png, up_123.png, lo_123.png, up_part0-2.png, lo_part0-1.png — clean renders.
- work2/tile_*.png, y_G*.png, v_cmp.png, u_cmp5.png, w_T15.png, z_T1.png — per-glyph zooms.
- work2/extract2.py, masks3.npz — binary glyph masks (topdb=12).
- work2/fmatch2.py, fm3.log — font match results (best 0.483).
- work2/seg2.py, seg3.py, seg4.py, beam2.py — word/LM searches on pattern.
- work2/trocr.py, vlm_top.png, vlm_bot.png.

## NEXT STEPS / BLOCKER
Blocker: the decorative display font cannot be identified/read; glyph-to-letter mapping for the 6 unknown
classes (X7,X8,X9,X11,X15,X23) is uncertain. The spectrogram string is 27 glyphs with the class pattern
above; it is NOT the literal `BYPASS_CTF{...}`. Need a human/OCR/font-ID to read the unknown glyphs
(or an insight that maps the pattern to the real message). Then submit via submit_flag.py.
