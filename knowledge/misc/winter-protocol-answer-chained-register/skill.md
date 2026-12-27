---
name: winter-protocol-answer-chained-register
description: 55-record SHAKE256(XOR) answer-chained puzzle archive keyed by previous record's canonical answers, dispatch DP gate, zlib/base85 lines (BypassCTF Winter Protocol)
---

# Winter Protocol — Answer-Chained 55-Record Puzzle Register (BypassCTF)

**Category:** Misc / puzzle chain. **Flag:** `BYPASS_CTF{winter_protocol_ab5a310c75cfd31b3c68c296e79018fb}` (challenge 27).

**Structure of `artifacts/27/Winter_Protocol.txt`**
- Line 1: JSON header with `archive-record` (stream spec), `budget` (228), `layers` (57 layers), `glyphs` (57 layers of 4 glyphs).
- Lines 2..56: 55 records as `sequence|base85` (split on the FIRST `|`; Python `base64.b85decode`).

**Unsealing record n**
```python
ct  = base85decode(line_part)
key = SHAKE256(b"WP" + u32be(n) + prev.encode()).digest(len(ct))
pt  = ct XOR key
rec = json.loads(zlib.decompress(pt))        # 1..54; record 55 is the raw flag UTF-8
```
- `prev` (the header's `previous`) is ONLY the immediately preceding record's canonical answers, in printed
  case order, joined by `\n` (no trailing LF) — NOT cumulative.
- For record 1, `prev` is the dispatch string derived from the header.
- Wrong prev -> zlib error at the next record, so every record is a built-in oracle; candidate serializations
  can be tested by calling `decode_record(n+1, candidate_prev)` before committing.

**Dispatch gate (57-layer DP)**
- Edge = `[prior, dest, cost, reward]`; start node 0 before layer 0; pick one edge per layer; total cost <= budget.
- Maximize total reward; tie by lexicographically smallest complete destination sequence; read `glyphs[layer][dest]`.
- Result: reward 9611, cost 228, end node 2 -> `DISPATCH-F9079D285EC075D731C6DBD159CC7C484DFD95E70E09F47C`.
- 57*4*229 states; DP state `(node, cost) -> (reward, smallest seq)` is enough.

**Records 1..54**
- Each record JSON has `batch` and `cases` (2 cases per record); each case has `record` (puzzle name),
  `specification`, `observations` (JSON/base64 blobs), and answer-validation fields (sha256/CRC of the answer).
- Families repeat across records with new data: Carry Cipher, Mosaic of Salt, Road Time Audit, Network Projection,
  Cipher Cages, State Bus, Triangular Function, Unwritten Parities, Projection Calc, Copper Ledger,
  Blackout Timetable, Oblique Datum, Prism Matrix, Violet Transit, Feedback Cell, Exponent Ledger,
  Weighted Syntax, Polyform Foundry, dendrogram, HMM path, CYK, subset DP, RANSAC, Berlekamp-Welch, etc.
- Typical solvers: exact rational/mod-prime RANSAC, GF(2) Gaussian elimination, Berlekamp-Welch over F257,
  CYK/Viterbi/Dijkstra/subset DP, meet-in-the-middle, arithmetic coding, nonogram/backtracking, z3, SHAKE/CRC gates.

**Pitfalls that broke the chain**
- The answer string MUST match the expected serialization exactly: whitespace, separators (`|`, `,`, `;`), order.
  Tie-breaks are usually "lexicographically smallest" for trees, routes, sorted ID lists, coordinate lists.
- Polyform Foundry (R35): case1 prints `x.y` (column.first, row.second) but sorts by row (y) then column.
  Fixed by testing variants through the next record's decrypt.
- Oblique Datum (R53): do NOT require unimodular det +/-1; any integer 2x2 matrix with det != 0 (invertible over Q).
- Copper Ledger (R46, R54): refund updates source += refund and destination -= conv(refund, payment rate);
  exactly 11 nonzero diffs expected. Blackout Timetable discount = min(voucher_toll, 19).
- Exponent Ledger (R37): target = symbol^e mod 65537; decode target^(e^-1 mod 65536) mod 65537 -> ASCII.
- Triangular Function (R42): per-bit GF(2) fit over unknown product pair; invert; 24-bit little-endian packing.
- State Bus (R44/R52) & Feedback Cell (R29/R50): record is outputs; invert via per-state input->output bijection;
  pick role assignment by matching sha256 of candidate initial state; backward recursion from terminal.
- `python3 -I` ignores user site-packages: `sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')`.

**Artifacts (scratch/27/)**
- `dec.py` — `decode_record(n, prev)` + CLI (`python3 -I dec.py N` saves recN.json and summarizes).
- `solve.py` — final reproducible script: DP dispatch + replay records 1..54 from `answers.json` + terminal flag.
- `answers.json` — verified canonical answers for records 1..54 (and "55" = [flag]); `recN.json`, `rec55.raw`.

**Lesson:** answer-chained archives are self-validating: a wrong answer breaks the next record's decompression
immediately, so serialization ambiguities can be resolved empirically by testing candidate answer strings
against the next record's decrypt rather than guessing. Keep a `decode_record(n, prev)` helper for that.
