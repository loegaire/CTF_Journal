# Challenge 15 — Nocturne Relay (Steganography, 250 pts, 72 solves)

**Status: SOLVED & VERIFIED**
**Flag: `BYPASS_CTF{nocturne_relay_155faf4e66694bf62f8d6094d2c275e6}`**
Verified: `python3 -I /home/thinh/ctf/bypassctf/scratch/submit_flag.py 15 'BYPASS_CTF{nocturne_relay_155faf4e66694bf62f8d6094d2c275e6}'`
→ `{"success": true, "data": {"status": "correct", "message": "Correct"}}`

Artifact: `/home/thinh/ctf/bypassctf/artifacts/15/Nocturne_Relay.wav` (8,549,346 bytes).
Author: `jasuskixd` (same NR2 protocol family as BYPASS CTF "Dead Air Hymn" and "Firefly Radio Silence").

---

## 1. RIFF container (hidden chunks after `data`)

`RIFF` → `WAVE`:

| chunk | size | content |
|---|---|---|
| `fmt ` | 16 | PCM s16le, 8000 Hz, 2 ch |
| `nrly` | 256 | NR2 physical-layer JSON |
| `data` | 1,686,780 | 421,695 stereo frames (52.71 s) |
| `nIDX` | 497 | archive index JSON |
| `nARC` | 6,861,744 | 61-entry encrypted archive (low-nibble packed u16 stream) |

`nrly`:
```json
{"model":"NR2","pilot":"0123456789ABCDEF","nominal_samples":600,"packet_samples":[480,600],
 "sync":"DABCA1","length_digits":3,"line":"DTMF","fec":"Hamming(7,4)/column/MSB",
 "packet":"NR|idx:u8|total:u8|stream_crc:u32be|len:u8|data|crc:u32be","stream":"zlib"}
```

`nIDX` (key fields): `count=61`, `domain="NR"`, `sequence="1-based"`,
`initial="recovered dispatch"`, `previous="canonical record answers in printed order, joined by LF, no trailing LF"`,
`terminal="UTF-8 flag"`, stream `XOR SHAKE256(domain || u32be(seq) || previous UTF-8); inflate zlib`.

---

## 2. Audio layer → recovered dispatch

### 2.1 The real transmission is the SIDE channel `(L-R)/2`
- `mid = (L+R)/2` contains a **decoy/jammer DTMF stream** (clean-looking DTMF, pilot `DF5AC2840D52C229`,
  10 distinct tone pairs, no `DABCA1` sync, no valid packets).
- `side = (L-R)/2` is the **real NR2 source**; it is exactly 0 in the inter-burst gaps and its pilot burst is
  16 **distinct** tone pairs: `0 3 5 8 7 B D 2 1 C 4 E 9 F A 6`.
- The pilot ("0123456789ABCDEF") defines the tone-pair→nibble mapping **by position**:
  `raw 0→0, 3→1, 5→2, 8→3, 7→4, B→5, D→6, 2→7, 1→8, C→9, 4→A, E→B, 9→C, F→D, A→E, 6→F`.

### 2.2 Clock stretch 41/40 (8000/8200)
- Measured DTMF frequencies are scaled by `8000/8200 = 40/41 = 0.97561`
  (680.0/751.2/831.2/918.0 Hz low; 1179.5/1303.4/1441.0/1593.2 Hz high).
- Symbol durations are therefore `600 × 41/40 = 615` (long) and `480 × 41/40 = 492` (short).
- Pilot burst = 16 × 615 = 9,840 samples.
- 8 data bursts alternate 615/492 strictly (pair period 1107):
  - 7 big bursts = 97 symbols (49L+48S = 53,751 if starts L; 48L+49S = 53,628 if starts S),
  - burst 5 (small) = 58 symbols (29L+29S = 32,103).
- Gap detection on side: RMS < 500 (gaps are zero) gives pilot + 8 data bursts.

### 2.3 Packet framing (per data burst)
`[6 symbols SYNC "DABCA1"] [3 hex-digit byte length] [payload symbols]`
- Decoded symbols (after pilot mapping) all start `DABCA1`.
- Length digits: `019` = 25 bytes (big bursts), `00E` = 14 bytes (small burst).
- Payload symbols: 88 (= 352 bits = 50×7 + 2 pad) / 49 (= 196 bits = 28×7).
- FEC: **column-major Hamming(7,4)**: codeword parity at positions 0,1,3 (1-indexed 1,2,4), data at 2,4,5,6
  (MSB first); Hamming-encode each nibble of the packet (2 nibbles/byte), write the codewords column-major
  (bit c of all codewords), pack into 4-bit DTMF symbols.
  Decode: bits ← 4 bits/symbol MSB-first; first `7 × 2·nbytes` bits split into 7 columns of `2·nbytes`;
  codeword i = column bits at i; syndrome-correct; nibble = data bits; nibbles → bytes (MSB nibble first).
- 16/25 (big) and 9/14 (small) codewords had nonzero syndromes (single-bit errors corrected); every packet
  passed its CRC.

### 2.4 Packets, duplicates, stream CRC
Packet = `"NR" | idx:u8 | total:u8 | stream_crc:u32be | len:u8 | data | crc:u32be`,
with `crc = zlib.crc32(packet[:-4])`. All 8 packets pass CRC; `total=6`, `stream_crc=0x3ce58395`.

| burst | idx | len | data | crc |
|---|---|---|---|---|
| 1 | 3 | 12 | 825445b089eca536c3624060 | ca159f82 |
| 2 | 1 | 12 | 9940817639d295446f26faff | c0fb443d |
| 3 | 2 | 12 | b73873deef531faf039be51c | db9ac29d |
| 4 | 4 | 12 | f294845d6fddc0062c824bfa (stale) | 3faf3c5e |
| 5 | 5 | 1 | 03 | 03c78187 |
| 6 | 1 | 12 | 93070ba198904d11feda453d (stale) | 4006552d |
| 7 | 4 | 12 | 0d955cb33c77b83a7e8a2f0d | 8087fa9c |
| 8 | 0 | 12 | 78da05c1410e80300804c017 | 66a5f929 |

Duplicate indices 1 and 4 → 4 combinations. The combo matching `stream_crc = 0x3ce58395` is
(idx1 from burst 2) + (idx4 from burst 7):

```
stream = 78da05c1410e80300804c017 9940817639d295446f26faff b73873deef531faf039be51c
         825445b089eca536c3624060 0d955cb33c77b83a7e8a2f0d 03        (61 bytes, zlib 78da)
inflate -> DISPATCH-8BCA4C20891185CEC89E713653528083E810976A49B54148
```

This is the `initial` `previous` value for the archive chain.

---

## 3. nARC archive → 61-entry puzzle chain → flag

- nARC unpack: low nibble of every little-endian u16 (high nibble first) → 1,715,436-byte stream →
  61 × `[u32le length | ciphertext]`.
- Entry decryption: `ks = SHAKE256(b"NR" + u32be(seq) + prev_utf8)`; `pt = zlib.decompress(ct XOR ks)`.
- Entry 1 with prev = dispatch → `NRC4` + 2 records (`Unwritten Parities`, `Carry Cipher`).
- Each record is `{record, specification, observations}`; answers joined with `\n` (no trailing LF) = prev for
  the next entry. Each level was verified by successfully decrypting the next entry; entry 61 is the terminal
  UTF-8 flag.
- The record families are the author's NR2 puzzle library. The reference suite
  `scratch/refs/mik/bypass-ctf-2026/steganography/dead-air-hymn/solve/dah_solver.py` (74 families, same
  author/protocol) solved all but two families once adapted (WAV path, domain `NR`, dispatch string):
  - **Affine Transport** (level 10): calibration pairs of `y=(a*x+b) mod 256`, 6/41 corrupted. Majority vote
    over all 128 odd `a` × 256 `b` → `a=117, b=62` (35/41 match). Decode
    `s[i] = a^-1*(e[i]-b) mod 256 XOR (e[i-1] if i>0 else initial_feedback)`; SHA-256 verified; answer =
    48 ASCII bytes at offset 256 = `CP6BIPNED25ABPHM2BVLPXZLM4KBKP2QMMDITI3ZBUPVQ2EN`.
  - **Differential Stream** (level 19): frames header BE `seq:u16 | parent_crc:u32 | len:u16 | crc:u32`;
    `stored[i] = pt[i] XOR pt[i-1] XOR ((parent_crc XOR (seq*41)) & 0xFF)`, `pt[-1]=0`; keep replicas whose
    decoded CRC matches; chain `seq+1` with `parent_crc = crc(prev pt)`; verify `terminal_crc` and
    `archive_sha256`; answer = 48 ASCII at offset 256 = `4OTUDP4XZAV36CIJMJEP5MKEPCWOPBC25DFSFZRNGEQGDLY6`.
- Levels 1–60 all solved & verified → entry 61:
  ```
  BYPASS_CTF{nocturne_relay_155faf4e66694bf62f8d6094d2c275e6}
  ```

---

## 4. Failed hypotheses / dead ends (for future reference)
- Only reading `fmt `/`data`: hidden chunks `nrly`/`nIDX`/`nARC` sit after `data` (RIFF size matches full file).
- Decoding DTMF from `(L+R)/2`: it produces clean DTMF (even a 16-symbol "pilot") but is a decoy stream; its
  pilot has only 10 distinct pairs, no `DABCA1`, and packets fail.
- Fixed 600-sample symbol grid: tone frequencies are scaled 40/41, pilot symbols are 615, and data symbols
  alternate 615/492.
- Standard DTMF row-major mapping (low*4+high) / physical-keypad mapping / column-major mapping: all wrong;
  the side-channel pilot defines the mapping by position.
- Searching for sync `DABCA1` in the mid stream, at bit-level, or trying sequential/column Hamming on the mid
  stream: no hits (because the real stream is the side channel).
- Treating the 2 pad bits / payload start as symbol 0 or 6: correct split is 6 sync + 3 length + payload.
- Assumptions about payload length were resolved by the 3 length hex digits: 019→25 bytes, 00E→14 bytes.

---

## 5. Files in `scratch/15/`
- `solve.py` — clean end-to-end solver (auto audio decode → dispatch → chain → flag). Reproduced end-to-end
  (`solve_run.log`): 9 bursts → CRC-checked packets → `DISPATCH-8BCA...` → levels 1–60 solved & verified →
  `TERMINAL: BYPASS_CTF{nocturne_relay_155faf4e66694bf62f8d6094d2c275e6}`.
- `solver_chain.py` — adapted 74-family NR2 suite + 2 added families (Affine Transport, Differential Stream);
  cache `chain/nr_cache.json`; `chain/dah_level_10.json`, `chain/dah_level_19.json` (new-family dumps).
- Audio stage: `side_probe.py`, `side_decode.py`, `side_packets.py`, `solve_audio.py`, `decode_arc.py`,
  `archive.py`, `parse_rec.py`.
- Exploration: `parse_chunks.py`, `dump_chunks.py`, `dtmf_scan.py`, `dtmf_*.py`, `demod_edges.py`,
  `grid_decode2.py`, `ref_*.py`, etc.
- Spectrograms: `spec_mid_full.png`, `spec_L_full.png`, `spec_side_full.png`, `spec_mid_first6s.png`,
  `spec_side_first6s.png`, `zoom_8000_20000.png`.
- Reference material used: `scratch/refs/mik/bypass-ctf-2026/{steganography/dead-air-hymn,forensics/firefly-radio-silence}/`
  and `scratch/refs/akhil/Firefly_Radio_Silence.md`, `scratch/refs/akhil/Firefly_Radio_Silence.md`.
