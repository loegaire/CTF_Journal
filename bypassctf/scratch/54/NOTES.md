# Challenge 54 — A Photograph for Sarah (Forensics, 100 pts) — SOLVED

Flag (verified correct via submit_flag.py): `BYPASS_CTF{4_m3m0ry_7h3_w0rld_c4nn07_3r453}`

## Artifact
`artifacts/54/A_Photograph_for_Sarah.bmp` — 312x19 24-bit BMP (header cbSize 17838) with a 697,926-byte appended chunk at offset 17838:
magic `PHOT4\0`, u32 LE length 697926, JSON (`scratch/54/phot4.json`, 715774 = 17848+697926).

## Outer layer (PHOT4 JSON)
- `panels`: 8 pairs of 19x19 panels in 312-wide BMP. Each pair: ref cols 39p..39p+18, gap col 39p+19, negative cols 39p+20..39p+38.
- Per panel: solve 2x2 affine coord map mod 19 from 8 calibration [x,y,X,Y]; solve brightness affine `neg = scale*ref + offset mod 251` from calibration pixel pairs (unique, 8/8 match).
- Read 15x15 bits (x=1..15,y=1..15) from readout list: `(restored - ref) mod 251` is 1 -> bit 1, 250 -> bit 0. Confirmed bit==LSB(ref^neg at channel (x+2y+c) mod 3).
- Brightness affines: (190,176),(128,238),(78,81),(160,139),(221,242),(128,153),(209,129),(131,99); coord maps in scratch solve output.
- 8*40 bits = 40 bytes -> hex token `77a4226f5c81947caccc5addfaefaa10e1129e02ff8910ce05c4510aca1e4a3d6e8535bc6d528efc`.

## Notebook chain (21 sealed notes)
Rule: for note n, key=SHA256(prev_answer || salt) (salt a687968aaf6b68333a1bae8adbc975c4); keystream=HMAC-SHA256(key, uint16be(n)||uint32be(counter)) starting 0; XOR base64 body; zlib inflate; sha256 check. Each canonical answer feeds next note; note 21 = literal flag.

Canonical answers recovered (each verified by sha256 of next note):
1. 60-char uppercase message from 4 plate pairs:
   `VUS2QRYUDWMHVRBY5YDZ43Q8H9ESJBL4KRUP9TS4SEBHADPVSUFXHBD63QGS`
   (plate-0..3, transform lattices, un-XOR/restore, 26-byte frames: idx,len=20,20 chars,CRC32; pick 3 whose concat CRC32=721460532)
2. 42 star IDs + 5 fiducials from similarity transform (reflection, scale 1.7303):
   `S0047,...,S1087|S0050,S0155,S0616,S0621,S0720`
3. affine model: `-22,11,-20,-4,27,9,25,0,-12|5,4,1,2,3,7,6,0|3,-46|A000,A002,...,B108` (49 A? 25 A + 37 B rejected; genuine fits A=23,B=73; alternate model swapped counts)
4. 7x7 jigsaw: AC-3 bitset propagation solved with no branching; anchor LV93HWJS:0; answer 49 `tile:k` entries row-major.
5. 20-bit GF(2) affine cipher: RANSAC 21 equations, 20 output bits; invert 47 blocks; 47 hex values.
6. 3D frames + beacon: F1 perm(0,2,1) sign(1,-1,1) s=1 t=(-336,960,360); F2 (-1,-1,-1)s=1 t=(-420,-720,276); F3 (-1,1,1)s=3 t=(912,804,-492); F4 (1,-1,1)s=1 t=(888,-534,-924).
   True beacon `-280,374,226` (17 matches); false beacon `-50,536,623` (15); altered S05,S18,S29.
   Canonical `-280,374,226|<18 bad tie IDs>|<18 range IDs = all non-true stations>`.
7. RS stripes GF(257) degree 7, 8 groups x 12 shards: 2 bad shards/group by brute-force 10-good fit; 8 CRC-valid chunks; bad shards 16 IDs; answer text+`|`+bad IDs.
8. 6x6 grid 0..3 MILP (HiGHS): grid `333132220233230100202232113222031111`, bad H04,H07,H20,H21,H28,H46,H56.
9. 6-feature quadratic one interaction: pair (4,5), coeffs (14,14,-1,1,-7,-12,5,-6), 14 bad rows.
10. 5-channel axis transform + record match: perm [0,3,2,1,4], signs [-1,1,-1,1,-1], offsets [123,224,-178,-298,168]; 23 `leftID:rightID` pairs sorted by leftID.
11. 11x11 QAP: C enumeration (914,732 feasible matchings) unique optimum `3,6,4,9,8,10,5,0,2,7,1|7073`.
12. 3D point clouds: 48 orientations vote over pairs; unique 21-match transform per scan; answer `R00:...;R01:...` etc.
13. 12x12 5-bit rows: row_mask=field3^17; undo left shift (reverse odd rows); actual=exported^mask; select 32 cells via indices -> alphabet; `V3O33XQEVCIRDFZDHELCDELXO3C3LXIM` (sha256 matched).
14. 400x3 PPM nibbles: prototypes=calibration middle sample; undo row left shifts [261,86,168]; LSB nearest prototype; bytes[491] sha256 matches; answer bytes[256:304] = `437QTQ5SRDMFG7JZWIQ4KIUVFZDLPBL7IXH7FUWCMKO2FY2R`.
15. 48 triplets scanlines: scanA = ref rotated left (symbol+1), 15 mismatches; symbol=alphabet[k]; answer `BSF7LCK8N6T6BLSYZNPGSG4SAYFT2YJG2CUCZ3ERMVDQH9WK` (sha256).
16. 32x32 RGB raster: parity of 3 LSBs at 384 fiducials, MSB-first; `DGU8WYHZSWVQJYPYBWMHRSN93JVB943VMVHC7EMQ6PF6EQJE` (sha256).
17. 32-leaf ultrametric tree: majority of 7 per pair (5 true), union-find increasing heights; 31 merges; answer `h:leaves;...`.
18. 9x9 polyform exact cover with anchors: unique cover; format is raw pairs (x,y) sorted by (y,x) i.e. row then col, formatted `x.y`; pieces joined `|` in ID order.
19. GF(257) phase mesh 55 nodes complete graph 1485 readings, 260 faults: 2-hop majority from anchor R00=69; exact 260 residuals; answer phases|bad IDs.
20. 12 inscriptions len 23, 9 copies each (1 sub + 1 indel): generate from len-24 copy by delete+sub, filter CRC32, verify all copies <= edit distance 2; concatenate in index order (276 chars).
21. literal flag: `BYPASS_CTF{4_m3m0ry_7h3_w0rld_c4nn07_3r453}`.

## Verification
`python3 -I scratch/submit_flag.py 54 'BYPASS_CTF{4_m3m0ry_7h3_w0rld_c4nn07_3r453}'` -> status correct.
