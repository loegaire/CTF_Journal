# Chained Self-Validating Puzzle Ledger (BypassCTF Marlene's Ledger)

## Category / root cause
A 24-page sealed "notebook" where page n is encrypted under a key derived from the exact
canonical answer string of page n-1:

- `key = SHA256(UTF8(prev_answer) || salt_bytes)`
- keystream = concat of `HMAC-SHA256(key, uint16be(page_number) || uint32be(counter))`
- ciphertext = base64(`zlib.compress(plaintext) XOR keystream`), with `sha256(plaintext)`
  stored beside the body.

Page 1's `prev_answer` is itself a token: `SHA256(compact ASCII JSON of four calibration
answers)`. Pages 1..23 are JSON notes containing a description plus evidence; page 24 is
raw flag text (not JSON). There is no exploitable crypto weakness — the challenge is a
ladder of heterogeneous math/CS inference puzzles, each answer being an exact
serialization (format, ordering, trailing-zero and tie-break conventions all matter).

## Diagnostic methodology
1. **Build the decryptor with the sha256 gate first.** Every candidate answer is an exact
   offline oracle: if page n+1 fails `sha256`, the answer is wrong. This resolves all
   convention ambiguities without guessing (affine direction, nibble order, byte packing,
   lexicographic ordering, trailing zeros). Decrypt page by page and never `json.loads` the
   final page blindly: a passing sha256 with a JSON parse failure means the raw flag string.
2. **Recover initial token by canonical-form search.** For the four calibration answers,
   enumerate plausible JSON wrapping/compaction (`separators=(',',':')`), then test the
   resulting token against page 1's sha256.
3. **Pattern: robust fitting against sparse corruption.** Nearly every note mixes exact
   trusted constraints with a stated number of false rows/cells:
   - majority vote over redundant labels (permutation recovery),
   - RANSAC + exact Gaussian elimination over GF(p) or GF(2) for affine maps / recurrences /
     polynomials (select minimal clean subset, count consensus),
   - per-output-bit independent GF(2) RANSAC when the linear map is large (e.g. 33 unknowns).
4. **Use the stated structural prior as a checksum and solver.** Examples that appeared:
   - rows of a map differ pairwise in exactly 2 bits ⇒ set is `{a ⊕ e_π(i)}`, recovering
     permutation + common parity; even popcount(a) proves invertibility;
   - one quadratic term per output bit ⇒ feature-space linear solve exposes it uniquely;
   - all exponents odd mod 2^16 ⇒ root extraction is unique (inverse mod 65536 exists);
   - prefix-free lexicon ⇒ codeword for a symbol appearing first is a prefix of every such
     compound, last is a suffix; intersecting candidate sets solved all 32 lexemes at once.
5. **State/search reconstruction.**
   - Chained blocks: invert affine step and subtract previous canonical output.
   - Linear recurrences given a suffix and stated full length: run the recurrence backwards
     using the nonzero oldest-state coefficient to recover the initial seed.
   - CRT: combine moduli until the product exceeds the stated bit bound; verify a provided
     SHA-256 of the fixed-width big-endian integer; brute-force small fault subsets
     (C(24,5)=42504) and accept the single subset producing a hash match.
   - Meet-in-the-middle (17+17) for constrained subset sums with a second cube-sum check.
   - Tonelli-Shanks for quadratic-root rows; tags pick the correct root; CRT.
6. **Validate each answer with every internal checksum** (CRC32 of decoded symbols/bits,
   answer_sha256 of canonical strings, symbol counts, exact fault counts) before feeding it
   to the next page.

## Key pitfalls
- Last page plaintext is not JSON; do not catch the JSON error as a decryption failure.
- A single corrupted ciphertext cell in a first-order recurrence can surface as two
  outlier equations (it affects d[j] and d[j+1]); match that against "one false cell".
- Map dimension matters: a "GF(2^8) affine map" can mean a 7-vector field-linear map
  (7×7 over GF(256)), not an 8-bit scalar map or an arbitrary F2 matrix. Check which model
  yields consensus.
- In lexicographic tree tie-breaks, serialized prefix-free trees guarantee optimal
  substructure; storing only (cost, lexicographically minimal string) per cell is exact.
- "First nine values of target" can mean the seed of a reconstructed longer stream, not the
  first nine given values — verify with the provided hash.

## Reusable artifacts
- `/home/thinh/ctf/bypassctf/scratch/47/lib.py` — sealed-page decryptor (salt + HMAC stream + sha gate)
- `/home/thinh/ctf/bypassctf/scratch/47/solve_all.py` — full reproducible chain solver (token → 23 puzzles → flag)
- `/home/thinh/ctf/bypassctf/scratch/47/solve_note1.py` … `solve_note23.py` — per-puzzle solvers
- `/home/thinh/ctf/bypassctf/scratch/47/NOTES.md` — per-page methods and exact answers
