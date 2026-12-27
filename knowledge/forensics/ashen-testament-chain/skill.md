# Ashen Testament: 55-step Chained Multi-Puzzle Volume (BypassCTF)

## Category / root cause
Forensics challenge: a 2.3 MB synthetic volume (ASHN2) whose records form a 55-sequence
cryptographic chain. Each sequence contains two puzzle blocks; the canonical answers of
both blocks (joined by a newline) are the previous-plaintext for the next sequence's
PLX4 payload: SHAKE256(domain||u32be(seq)||prev) XOR stream -> zlib.inflate. The final
sequence (55) decrypts directly to the flag string (not a PLR4 bundle). A single wrong
answer breaks the zlib header check of the next sequence, giving immediate feedback.

## Method
1. Parse the volume header/records (CLK2/HIX2/PLF2/PLX4/PLR4). HIX2 payloads:
   (A|B) XOR prev. Recover the initial `previous` (dispatch) from the dispatch block.
2. For seq N: decrypt PLX4 (seq, prev), parse PLR4 bundle into 2 blocks. Each block has
   a spec string plus JSON/binary files. The spec's "Canonical answer" line defines the
   exact string format.
3. Solve each puzzle; prefer verification inside the data (answer_sha256, crc32, archive
   sha, final tag chain). When absent, successful decryption of seq N+1 (zlib ok) is the
   verification.
4. Continue 1..55; seq 55 payload is the flag.

## Puzzle archetypes encountered (seq 21-55)
- Constraint/optimization: constraint propagation mosaics (rotation-only tile adjacency,
  darkness = exterior), RANSAC/MILP linear projections, exact cover, DP routing
  (resource-constrained shortest path with gate schedules, voucher, colors, checkpoints),
  Viterbi/convolutional, Hamming(7,4) with interleaving, Held-Karp TSP, job-shop DP,
  stable matching brute force.
- Crypto/algebra: Berlekamp-Welch, polynomial square roots mod p, Mobius/projective,
  mixed radix, CRT (Residue Mirror: common root of 3 polynomials per prime),
  discrete logs mod 65537 (odd exponent inversion: symbol = target^(e^{-1}) mod p).
- Formats: BMP (negative height = top-down), PPM tiles, MTF+BWT+RLE+XOR-delta chains,
  carved records (marker+seq+nonce+parent+len+payload+sha256-16+crc32be), JPEG-like
  headers, canonical Huffman with burst repair, GF(2) ANF fitting.
- Signal: overlapping spread-spectrum frames (pilot gives base/period; sync = 16 bits
  x 31-chip code; payload = 504 bits x 31 chips; Hamming(7,4) codewords interleaved
  column-major; CRC32 in last 4 bytes selects the genuine frame among correlated
  candidates).
- Log replay: directory journal (checkpoint/rollback/rename/xor) sorted by sequence.

## Pitfalls
- Tie-breaking order matters: e.g. "minimize toll, then arrival, then lexicographic node
  sequence, then voucher edge ID". Normalize voucher/stage on arrival at checkpoints.
- Multiple candidate decodings can be equivalent because candidate codes are correlated
  (e.g. 60 CRC hits in quiet carrier, all the same message) - the CRC-valid message set
  is what matters.
- Validate the answer's hash (answer_sha256 of the canonical string) before chaining.
- A hash-verified cracked grid can still be ambiguous unless uniqueness is argued (rank
  argument: 53 satisfied equations + totals have full rank; MILP optimum = stated faults).
