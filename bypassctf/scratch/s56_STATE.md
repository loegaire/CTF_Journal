# 56 The Silence of Fireflies — state

Artifacts: artifacts/56/Transmission_01..03.wav (extracted from 56_The_Silence_of_Fireflies.zip)

SOLVED PART:
- 700.00 Hz tone, Morse keying, dot=70ms, dash=210ms, intra gap=70ms, letter gap=210ms.
- Files are consecutive Morse fragments:
  - f1: "BYPASS_CTF("  (RAW: -... -.-- .--. .- ... ... ..--.- -.-. - ..-. -.--.)
  - f2: "D0NT_TRUST_Y"  (ends mid-dash; Y = -.--)
  - f3: "E0UR_34RS)"  (starts with dot E)
- Joined text: BYPASS_CTF(D0NT_TRUST_YE0UR_34RS)
- Tried flags (all incorrect): D0NT_TRUST_Y0UR_34RS, D0NT_TRUST_YE0UR_34RS, plus leet/case variants.
=> The Morse message is a DECOY ("They knew we were listening").

REAL LAYER FOUND (unread): broadband noise in two bands:
- top band 5450-8150 Hz, bottom band 2300-5050 Hz (notch at ~5.0-5.25kHz)
- noise mask (thresholded spectrogram) shows DRAWN GLYPH SHAPES — looks like 2 LINES of script/cursive text per file (varies between the 3 files).
- scripts: scratch/s56_lines.py (render(mask)), s56_fontmatch.py, s56_ocrprep.py, s56_textpng.py, scratch/56_text_{1,2,3}.png, 56_clean_{top,bot}.png
- RapidOCR (installed) fails to read them. Font template match inconclusive.
- Next: read the glyph shapes manually (maybe cursive font), or other fidings.

Other checked: no zip/wav metadata, no LSB stego, envelope amp constant 8683, phase constant, tone 700.000Hz, no data in Morse gaps, no timing jitter (exact 70/210ms).
