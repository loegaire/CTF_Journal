# Skill: NR2 stereo differential DTMF + column-major Hamming chain (BypassCTF "Nocturne Relay")

**Category:** Steganography / signals + archive chain. Target: WAV with custom RIFF chunks (`nrly`, `nIDX`,
`nARC`), 8 kHz stereo PCM, NR2 protocol by `jasuskixd` (same family as Dead Air Hymn, Firefly Radio Silence).

## Pattern / tells
- Hidden RIFF chunks **after** `data`: `nrly` JSON (`model NR2`, `pilot 0123456789ABCDEF`,
  `nominal_samples 600`, `packet_samples [480,600]`, `sync DABCA1`, `length_digits 3`, `line DTMF`,
  `fec Hamming(7,4)/column/MSB`, `packet NR|idx:u8|total:u8|stream_crc:u32be|len:u8|data|crc:u32be`,
  `stream zlib`), `nIDX` (count, domain, SHAKE256 previous-answer chain), `nARC` (low-nibble u16 packed
  `u32le len | ciphertext` entries).
- `nARC` unpack: `low = u16 & 0xF`; bytes = `(low[0]<<4)|low[1]`; then repeated `[u32le len][ct]`.
- Entry key: `SHAKE256(domain || u32be(seq) || prev_utf8)`, XOR, zlib inflate; decrypted payload is
  `NRC4` + repeated `[u32le len | JSON record]`. `prev` = previous entry's canonical answers joined by LF
  (no trailing LF). Terminal entry is the raw UTF-8 flag.

## Audio layer — the decisive steps
1. **Pick the differential side channel.** `mid=(L+R)/2` may carry a clean-looking *decoy* DTMF stream
   (it even has a 16-symbol "pilot"); the real NR2 source is `side=(L-R)/2` (antipodal; common-mode jammer
   cancels). Tell: side is exactly 0 in inter-burst gaps and its pilot uses 16 **distinct** tone pairs.
2. **Clock stretch.** DTMF tones are scaled by 40/41 (8000 vs 8200 Hz): low 680/751/831/918, high
   1180/1303/1441/1593. Pilot burst = 16 × 615 samples (nominal 600 × 41/40); data symbols alternate
   615 (long) and 492 (short), pair period 1107.
3. **Pilot = mapping table.** The 16 pilot tone pairs in order define tone-pair→nibble 0..F (do not assume
   the standard keypad/row-major mapping). Then every data burst starts with sync `DABCA1`.
4. **Frame.** 6 sync symbols + 3 hex-digit byte length + payload symbols. Payload bits = 4 bits/symbol
   MSB-first, packed into `7 × 2·nbytes` bits = Hamming(7,4) codewords **column-major** (bit c of all
   codewords, then c+1...). Hamming(7,4) parity at 0-indexed 0,1,3; data at 2,4,5,6. Single-bit syndrome
   correction is expected (many codewords have nonzero syndromes) — verify by packet CRC anyway.
5. **Packets.** `NR | idx | total | stream_crc:u32be | len | data | crc:u32be`; `crc=zlib.crc32(pkt[:-4])`.
   Duplicate `idx` copies (stale replicas) each pass their own CRC: choose the combination whose
   concatenated `data` (idx order) has `zlib.crc32(stream) == stream_crc`, then `zlib.decompress` → dispatch.
6. **Chain.** Use `dispatch` as `prev` for entry 1; solve each entry's records with the author's puzzle
   families; verify each level by decrypting the next entry.

## Diagnostic checklist
1. RIFF declared size == file size but `data` ends early → enumerate all chunks; expect `nrly`/`nIDX`/`nARC`.
2. Symbol decoding gives a 16-symbol pilot with duplicates → wrong channel (mid vs side) or wrong stretch.
3. DTMF peaks off by ~2.4% → rescale filterbank by 40/41; re-measure pilot burst length (9840 = 16×615).
4. Bursts don't start with `DABCA1` → mapping is defined by the pilot tone-pair order, not a standard DTMF map.
5. Hamming sequential decode yields random bytes → deinterleave column-major over the whole payload first.
6. Packet CRC passes but chain won't decrypt → duplicate-idx stale copies; pick by stream CRC32.
7. Reuse the sibling-challenge solver library for the record families (same author); add solvers for any
   unseen family (e.g. affine byte-map with outlier calibration; XOR-differential frames with CRC chaining).

## Reference artifacts (this run)
- `scratch/15/solve.py` — automatic audio + chain solver.
- `scratch/15/solver_chain.py` — adapted 74-family NR2 suite from
  `scratch/refs/mik/bypass-ctf-2026/steganography/dead-air-hymn/solve/dah_solver.py` + 2 added families.
- `scratch/refs/akhil/Firefly_Radio_Silence.md`, `scratch/refs/mik/.../firefly-radio-silence/writeup.md`.
