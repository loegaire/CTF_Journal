# BMP Appended PHOT4 Chunk + Affine-Panel Token + Key-Chained Notebook (BypassCTF A Photograph for Sarah)

## Category / root cause
Forensics challenge in three layers:
1. A BMP whose header declares only the 312x19 image (`cbSize 17838`) but the file is 715,774 bytes.
   At `cbSize` sits an appended `PHOT4\0` chunk: u32le length + JSON (697,926 bytes) containing a
   spec, 8 panel descriptors, and a 21-page sealed notebook.
2. The notebook's first key ("native token") is encoded in the image itself as affine-transformed
   19x19 grayscale panel pairs (coordinate affine mod 19, brightness affine mod 251, differential
   readout bits -> 40 bytes -> 80-hex token).
3. The notebook is a self-validating key chain: for note n (1-based),
   `key=SHA256(UTF8(prev_answer)||salt)`, keystream = concat of
   `HMAC-SHA256(key, uint16be(n)||uint32be(counter))`, XOR base64 body, zlib inflate,
   `sha256==page.sha256`. Each canonical answer is the input to the next page; page 21 is the raw flag.

## Diagnostic methodology
1. **Always compare header cbSize to real file size.** `cbSize 17838` vs 715,774 bytes -> look at
   offset 17838. Parse the magic as fixed-size ASCII plus NUL, then a length field. Here:
   `PHOT4\0` (6 bytes) + u32le size at +6 + JSON at +10; end == file size exactly.
2. **Read the JSON spec literally; every convention is stated.** PHOT4 defines:
   - layout: 8 paired 19x19 grayscale panels (ref + 1-col gap + negative), 312 = 8*(19+1+19) wide;
   - geometry: per-negative invertible affine map mod 19; 8 calibration `[x,y,X,Y]` points;
   - exposure: `neg=(scale*ref+offset) mod 251`; solve from calibration pixel pairs (all 8 must agree);
   - readout: restore coords + inverse brightness at listed `(x,y)`; `(restored-ref) mod 251` is
     +1 -> bit 1, -1 -> bit 0; bits MSB-first across panels -> 40 bytes (80 hex chars).
   Independent cross-check: bit == LSB(ref ^ neg) at channel `(x+2y+c) mod 3`, c in 0..2.
3. **Use the next page's sha256 as an exact oracle for every canonical-answer convention.**
   When a decryption fails, enumerate formatting/interpretation variants (sort order, coordinate
   order, which records count as "corrupted", inclusion of decoy records). Here page 6's
   "corrupted range IDs" meant ALL stations not matching the true beacon (18), including the
   15 coherent false-beacon rows, not only the 3 altered readings.
4. **Puzzle families in the 21 notes** (all offline; each is a robust-fitting/inference problem):
   affine lattice plate-pair frames + combined CRC; similarity-transform star matching; affine
   model with permuted instrument and swapped bad counts; 7x7 edge-matching jigsaw (bitset AC-3);
   GF(2) affine cipher with sparse faults; 3D frame/b beacon RANSAC; GF(257) RS stripes;
   MILP grid tomography; one-interaction quadratic regression; channel-permuted record matching;
   11x11 QAP (only 914k feasible matchings -> enumerate in C); 3D cloud matching; row-shift XOR
   raster; PPM nibble film; cyclic-shift scanlines; LSB-parity fiducials; ultrametric tree;
   polyform exact cover; GF(257) phase mesh; inscription edit-distance consensus.

## Pitfalls
- The BMP image itself is a decoy shell: the payload is the appended chunk, not LSB stego.
- Panel 0 works with base 0; forgetting to add `base=39*p` to reference columns breaks panels 1-7.
- "Bad counts specify how many rows each genuine model must reject" — the alternate model can
  have exactly the swapped counts (A 25 / B 37); never pick by majority, pick by the stated reject counts.
- Decoy coherent models and decoy records are everywhere; the canonical answer often includes
  every record that rejects the genuine model, not just the outliers you first think of.
- Exact answer strings gate the HMAC key; a single wrong separator/sort/whitespace fails zlib.
