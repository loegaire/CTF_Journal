# Sealed Notebook Chain + Embedded VM (BypassCTF Jackson Gatekeeper)

## Category / root cause
Reverse-engineering challenge built as a chain of independent puzzles. A binary/JSON blob
contains (1) a first-stage VM whose output is a "native token", and (2) a notebook of
sealed pages. Page n is encrypted under a key derived from the exact canonical answer of
page n-1. The final page is the literal flag. One broken convention in any intermediate
puzzle blocks the whole chain, so "solved notes 1..k" gives no partial credit.

## Diagnostic methodology
1. Locate the embedded JSON (search for magic/`{"` in the binary) and separate metadata,
   VM programs and the notebook body.
2. Decrypt chain:
   - key_n = SHA256(UTF8(prev_answer) || salt_bytes)
   - keystream = concat HMAC-SHA256(key_n, uint16be(n) || uint32be(counter)) from counter 0
   - XOR body, zlib inflate, verify page["sha256"]; parse JSON except for the last page
     (last plaintext is the raw flag string, so don't `json.loads` it).
   - `prev_answer` for page 1 is the VM token; afterwards it is the exact canonical
     answer string (no trailing newline). Verify every answer by successfully decrypting
     the next page — this is an offline oracle, no server needed.
3. Read the *file schemas* carefully before brute-forcing: names like `divisors: [12,48]`
   in a file full of `*_bounds: [lo,hi]` are a RANGE, while `gain_options: [2,3,5]` is a
   discrete option set. Misreading a range as two candidates makes the model unsolvable.
4. For state-space puzzles, use parity/residue arguments to fix discrete parameters
   (e.g., 28/31 even sensor values with bias integer forces gain=2, bias even), then
   vectorize the remaining search over initial states with NumPy.
5. For "XOR/reorder + unknown opcode map" VMs: calibrate physical->logical byte mapping by
   majority XOR across paired assembly rows (outlier rows are deliberate false bytes),
   then identify opcode semantics from short traces; all listed ops are invertible, so
   rewind the long program from the trusted terminal state and check a provided hash.

## Key pitfalls
- Off-by-one in "record labeled t measures physical tick t+k": if xs[0] is the initial
  state and update tick t is 0-based, the state after tick m is xs[m+1], so k = k_bf - 1.
- Floor division on negatives: Python `//` is mathematical floor; C/trunc differs.
- Last notebook page is not JSON; the sha256 assert passing but json.loads failing means
  you have found the flag string.
- Do not trust the majority model: a puzzle may deliberately make the decoy model the
  majority and tell you the genuine model's exact rejection count to disambiguate.

## Reusable artifacts
- `scratch/notebook48.py` (page decryption + note1 solver)
- `scratch/note16..20` solvers and page-17..21 decrypted JSONs
