# Ch12 "The Last Ration" — SOLVED & CTFD-VERIFIED

Flag: `BYPASS{the_last_ration_off_western_avenue_8d168f7023313690cb5ae2066e48d87c}`
Submit status: correct (CTFd).

## Construction (salt_lake.py)
- TAG_FIELD p = 2^31-1. 88 random labels (core=64, +8 local per field).
- values[x] = 2 random bytes.
- 3 fields q0=2^61-1, q1=2^61-31, q2=2^61-45. Brackets `interpret`:
  field0 = LE (u+256v), field1 = BE (256u+v), field2 = u+256*(255-v).
- Per field: 72 tickets = core+8 locals. Each ticket label aliased by an
  independent Möbius transform mod p: a_i = (a*x+b)/(c*x+d).
- 26 receipts: coeffs random mod q, salt random, reading=(salt+sum a_j b_j)%q,
  reveal only `reading >> cut`, cut in 16..20.

## Attack
1. Aliases across fields are related by a Möbius map (composition of the two
   transforms). Found via cross-ratio (S4-canonical) hashing on random 4-tuples,
   then 24 permutations -> exact map. Each pair of fields shares exactly 64/72
   tickets (verified). This matches core tickets across all 3 fields.
2. Unknowns = 88 two-byte values = 176 bytes x. Receipt equations become 78
   linear congruences A x - c == r (mod q), r in [0,2^cut). Each single field
   underdetermined (~2^34 solutions); all 3 jointly unique.
3. Lattice: center y=x-128, shift r->rho (center 2^(cut-1)), Kannan embedding
   dim 255 (176 latent + 78 residue + 1). Scale latent block W=2048.
   fpylll LLL found the short vector (row 24, sign -1) and x verified against
   all 78 receipts.
   NOTE: fpylll lives in ~/.local/lib/python3.14/site-packages, hidden by -I;
   script inserts that path explicitly.
4. key = sha256(b"SALT-LAKE/QUARANTINE\x00" + concat of the 64 core 2-byte
   values sorted by field0 alias ascending). HMAC-SHA256 over receipt tag
   matched; SHAKE256 stream decrypt gave the flag.

Files: scratch/12/solve12.py, mobius_match.py, x_bytes.json, flag.txt.
