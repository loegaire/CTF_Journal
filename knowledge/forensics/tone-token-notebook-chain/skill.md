# Audio-Encoded Token + Key-Chained Notebook (BypassCTF Joel's Tuning Fork)

## Category / root cause
Forensics challenge in two layers:
1. A WAV whose appended RIFF chunk (`qCFG`, JSON) holds a spec + a 19-page sealed
   notebook; the notebook's first key is a "native token" that must be recovered from
   the audio itself.
2. The notebook uses the same self-validating chain as BypassCTF Marlene's Ledger:
   `key=SHA256(UTF8(prev_answer)||salt_bytes)`, keystream = concat of
   `HMAC-SHA256(key, uint16be(page)||uint32be(counter))`, XOR base64 body, zlib inflate,
   `sha256(plaintext)` gate. Every page is a heterogeneous signal/math puzzle with an
   exact canonical-answer string feeding the next page; last page is the raw flag.

## Diagnostic methodology
1. **Always dump RIFF chunks, not just the audio.** `data` size 26208 vs file 397358 ->
   extra chunk `qCFG` at 26252: `json.loads` the chunk directly.
2. **Deconvolve using the stated calibration.** qCFG says the first 32 frames are an
   impulse (amp 100 at frame 0) through a causal FIR `y[t]=sum h[d]x[t-d]`, reset per
   burst. `h = response/100` exactly (integers). Invert the recurrence forward:
   `x[t] = (y[t] - sum_{d>=1} h[d] x[t-d]) / h[0]` (here `(y[t]+x[t-2]-2x[t-4])/4`), the
   filter is minimum-phase so the inverse is stable.
3. **Classify symbols by template SSE.** qCFG gives closed-form template formulas per
   mode (two-tone, phase, chirp, position, amplitude, parallel). Generate templates with
   `t = sample_index / symbol_samples`, pick argmin SSE over the 16 symbols (sample rate
   and amplitude factor 1200 from the spec). Margins are enormous; classification is exact.
4. **Undo the per-burst affine label.** Rule `k=(a*x+b)%16`, a odd. `known_prefix [1,4,10]`
   are the ORIGINAL labels of the first 3 symbols. Brute force a odd, b over the 3 pairs
   -> unique mapping; apply to all 19 symbols. Key gotcha: 19 nibbles = 3-nibble prefix
   header + 16 data nibbles; drop the header and pair the rest high-then-low -> 8 bytes
   per burst -> 48-byte token (hex). Pairing all 114 nibbles globally fails the zlib gate.
5. **Use the notebook sha256 gate as the oracle for every convention** (nibble pairing,
   answer formatting, tie-breaks, trailing zeros). Decrypt page by page; on the final page
   sha256 passes while `json.loads` fails -> it is the raw flag.
6. **Puzzle families in pages 1-18** (all solvable offline, each answer validated by the
   next page's sha256): DSSS + Hamming(7,4) with CRC32 frame selection, FIR+bias robust
   fit, DTMF codebook with clock factor and symbol durations, faulty Hamming serializer,
   sparse interaction regression, convolutional Viterbi, F257 affine/circular
   convolution, substitution+permutation blocks, bit permutation+mask, 8-lane archives,
   permuted base32 records, phase-increment modulation, chirp slopes, dual-revision
   fragment chain, canonical Huffman, F257 polynomial stripes, PPM calibration film.

## Tools/formats
- `wave`, plain `struct`; JSON inside RIFF chunk; `json.loads`.
- Grep the qCFG `templates`/`symbols`/`token` strings — the spec is the solution plan.
- Reproducible solver pattern: one script per page + `solve_all.py` chaining answers.

## Pitfalls
- Naive audio data parsing misses the appended chunk entirely.
- The audio is only 0.8 s (13104 frames) while the file is 397 KB.
- The 3-symbol known prefix must be removed before packing nibbles into bytes.
- The 3 damaged calibration records per medium / sparse faults are intentional: use
  robust fitting / majority, never least-squares on all rows.
