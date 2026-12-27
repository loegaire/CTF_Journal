# Challenge 21 — Ashen Testament (Forensics, 200 pts)

## Verified format facts
- Image: 4530 sectors x 512 B. ASHN2 header sector 0:
  - "ASHN2" + 0x00 + 32-byte field + '\n' + ASCII spec lines (offset 39).
  - 32-byte field = SHA256 chain head = sha field of chosen HIX2 seq-23 record (sector 425).
- CLK2 (30): "CLK2"+med u8+ref u32be+loc u32be + crc32be(s[:13]) at 13:17. Good offsets:
  - med0: loc-ref=4311, med1: loc-ref=6340. 3 corrupt clock records per medium (ref 120000,128500,137000).
- PLF2 (288): "PLF2"+med u8+loc u32be+fragment 16 B + crc32be(s[:25]) at 25:29 + noise.
  - 240 pass CRC = 24 seqs x 10 clean fragments (5 median 0 + 5 med 1); 48 fail CRC = damaged backups (one byte XOR 0x58, either fragment byte or tick/med byte).
  - ref = loc - offset(med); seq = round((ref-190000)/1200), delta=ref-(190000+1200*seq) in [-3,3].
  - Each seq: 10 clean fragments; exactly 2 of them had a damaged duplicate (one per medium) = special A,B.
- HIX2 (120 = 24 seqs x 5 copies): "HIX2"+seq u16be+tick u32be+id 8+prev 32+sha256 32 + crc32be(s[:82]) at 82:86.
  - Chain: prev(seq0)=0; sha(chosen seq i)=prev(seq i+1); final sha = ASHN2 32-byte field.
  - Chosen sectors: 0:312,1:1321,2:1031,3:7,4:1132,5:1148,6:550,7:236,8:1221,9:829,10:1200,11:1285,12:342,13:1006,14:276,15:44,16:754,17:1225,18:217,19:959,20:1209,21:325,22:669,23:425.
  - payload = (A|B) XOR prev, A = clean special fragment from med 0, B = clean special fragment from med 1 (16B each -> 32B payload).
  - digest = SHA256(s[4:50] + payload) verified for all 24.
- HIX2 payload format: tag 'D' (3 records) or 'N' (21 records):
  - D: 'D'+index:u8+size:u8+data[size]; D records at seq3(idx0,sz25), seq9(idx1,sz25), seq17(idx2,sz11).
    concat data in index order = 61 B zlib stream -> inflate:
    DISPATCH-84FB9CCE9CC18DAB6F7C19E1EE1869C4F111ABEA6723CC54  (= "initial" previous for PLX4 seq1)
  - N: "notation" payloads — not yet decoded; may be hints/aux.
- PLX4 (2889 sectors, 55 seqs): "PLX4"+seq u16be+part u16be+parts u16be+size u16be+bytes(size)+crc32be.
  - 2664 CRC-good parts = exact declared counts, no gaps; 225 CRC-bad = damaged duplicate decoy parts (ignore).
  - Decrypt seq n: XOR SHAKE256(b'AT'+u32be(n)+prev UTF-8), zlib.inflate.
  - Inflated: 'PLR4' then repeated blocks: header_length:u32be, file_count:u32be, JSON header, files[name_len u16be, size u32be, name, bytes].
  - prev(seq1) = dispatch above. answers of record(s) in seq n (printed order, LF-joined, no trailing LF) = prev for seq n+1.
  - terminal = UTF-8 flag (seq 55?).

## Seq 1 (decrypted) — 2 records
- BLOCK 0: "Phantom Choir: Detuned Pilot" (files pilot.wav, receiver-card.json, receiver.wav)
- BLOCK 1: "Archive of Echoes: Broken Directory" (directory-card.json + fragments/000..158.bin)

## Next steps
1. Solve Archive of Echoes (build D/B format decoder).
2. Solve Phantom Choir (audio).
3. previous = ans0\nans1, decrypt seq2; continue chain to seq55.

## Chain progress (solved sequences)
- SEQ1: Phantom Choir -> VR6BXLVEF5XUYHQL7SL39XB3ABJSC6DF9WHVFSTZN5XS82TH (CRC32 ASCII 0xee98e2c8=DZKT2YJ)
        Archive of Echoes -> archive_echoes_answer.txt (1004 chars base32, sha matches card)
- SEQ2: Fragmented Seating -> WE3LNG,GT85EE,ZLAKRU,2Z3M2S,PQC277,CJPD6C,N6NK4B,NLSVGV,CHXW84,72BKBN
        Residue Mirror -> 21108207761045150523869738410561 (sha matches)
- SEQ3: Phase Mesh -> seq3_phase_answer.txt (phases|fault edge ids; 260 faults)
        Threefold Budget -> 1318|B00,B02,B04,B05,B07,B11,B17,B22,B23
- SEQ4: Meridian Ash -> seq4_meridian_answer.txt (84,-1142|bad cp ids|bad range ids; 19 genuine)
        Overlapping Export -> 228,123,94,168,202,255,58,132,200,238,63,106,68,253,53,79,204,51,224,139,141,57
- SEQ5: Reversible Loom -> 76,8,19482060092062,16692073899681 (rule 76; export rot 8 = integer rotl)
        Adjacent Powers -> 26,29,17,39,26,35,36,21,7,5,19,14,29,16,15,9,10,1,19,41,20,35,34
- SEQ6: Feedback Alphabet -> 8UZHLPJW4GVET5DRTD65Z4NNWV466QVL (a=134, k=[180,2,153,91,234], IV=145)
        Frozen Recurrence -> seq6_recurrence_answer.txt (coefs|forecast; mod 65537, order 11)
NOTES: seq N decryption previous = all record answers of seq N-1 in printed order joined by LF.
- SEQ7: Mutual Preference (stable marriage, 4 stable matchings) -> 752|8,1,5,0,6,7,4,2,3
        Spectrum Card (Dual-tone, r=39/40, short=624 long=702 d=78 start=304) -> seq7_spectrum_answer.txt (msg|codebook)
- SEQ8: Scarred Inscription (12 originals, 9 noisy copies, CRC32) -> seq8_inscription_answer.txt (276 chars)
        Sequence Alignment (DP cost+lex) -> 156|MDIMMMMMMMIMMMMMMMMMMDMMMMDDMMMDIMMMMMMMMMMMMMMMMMMMDMMDMDIMMMMMMMMMMMMMMMMMMIMDMMIMMDMMMMMMMMMMMIMMM
- SEQ9: Fractional Press (arithmetic decode, weights sum 307, denom 2^795) -> seq9_press_answer.txt (96 chars)
        Resonance Kernel (c=[1,-1,-3,-3,-3,-1,-3,1,3], bias=-1, rotation 79) -> seq9_resonance_answer.txt
- SEQ10: Packed Oracle (perm 0,2,1 masks 213,16,128; export perm 15,14,8,10,2,4,13,9,7,12,1,11,0,3,6,5;
         ops 15:MIX 75:ROL 87:SWAP 126:XORMIX 128:ADD 159:MUL 217:XOR; init 6abb8667df28ef28c0f60a1f40c23977) -> seq10_oracle_answer.txt
         Field of Mirrors (p=65539,gain=43146,bias=60454; deg8 P,Q; bad x) -> seq10_mirrors_answer.txt
- SEQ11: State Bus (Mealy inverse, 85 chars) -> seq11_statebus_answer.txt
         Rational Refraction (p=65537, robust rational interp) -> seq11_refraction_answer.txt
- SEQ12: Postfix Scriptorium -> seq12_postfix_answer.txt (mapping ez:XOR,ko:SUB,mi:ROL,ra:ADD,su:MIX,ve:MUL)
         Coupled Placement (QAP 11, B&B) -> 9,0,5,7,2,3,8,4,10,6,1|8157
- SEQ13: Stripe Morgue (F257 RS, 8 groups -> 8 frames 140 chars) -> seq13_stripe_answer.txt
         Blackout Timetable (gate schedules + route DP) -> seq13_blackout_answer.txt
- SEQ14: State Echo (Mealy table from 704 traces; outputs + delta) -> seq14_stateecho_answer.txt (220 chars|table sha)
         Violet Transit (per-edge gates route DP) -> seq14_violet_answer.txt
- SEQ15: Interaction Ghost -> 1,4|-10,-3,-8,-3,-10,5,3,9|I02,I04,I05,I06,I08,I10,I18,I22,I24,I28,I29,I32,I35,I41
         Copper Ledger: Split Settlement -> 11 nonzero closing diffs -> seq15_copper_answer.txt
- SEQ16: Masked Parity Volume (perm 3,2,4,5,0,6,1; masks 37,255,29,219,76,132,106) -> FJFU2U9MVF2W7NB3PCDARDRHXM89T59ZJ4JYFDJ866K59RKX
         Black Pendulum (d in 12..48 RANGE! x0=143,v0=24,d=34,fv=-140,k=0,g=5,b=-393; bad ticks 36,48,56,64,88,92) -> seq16_pendulum_answer.txt
- SEQ17: Balanced Severance (22 verts, quotas, min cut 1370) -> 1370|0,4,6,8,9,12,13,14,15,16,19
         Redundant Delta Log -> CW4TY5T46A38AKABN3BMJFUUBEAGSFH52LX82BX33GYJTV8M
- SEQ18: Ghost Instrument (perm 7,6,1,5,2,4,0,3; gain3 bias-5; q=11; genuine coefs 1,23,11,-17,5,2,11,-2,5; rejects 25A+37B) -> seq18_ghost_answer.txt
         Drifted Public Clocks (quadratics per channel) -> 65437,42655,32374,23152,27468,78481,36367,60674,48323
- SEQ19: Directory Rollback (checkpoint/rollback/rename/xor replay) -> seq19_rollback_answer.txt
         Polyform Foundry (25 polyforms exact cover; coords pair=(x=col,y=row), sorted (row,col), format x.y) -> seq19_foundry_answer.txt
- SEQ20: Residue Chronicle (24 channels affine; robust CRT) -> 689033046391062568312530653469697075768506630|C00,C07,C10,C11,C22
         Composite Register (6x6 affine map over F257) -> WZRWRZ758JU9XFBQYWJ79672C2LUDRN8

## Progress update: SEQ 21-38 solved (chain prev = ansA + "\n" + ansB)

Verified answers (files in scratch/21):
- seq21: Binary Lattice (47 hex) + Mosaic of Salt (49 tile:k sorted row-major).
- seq22: Prism Matrix = GPQ2UZDPXI35JGHYSOJUPUAC5WB2JU26U5ABSVB62VQJZVPAUKT3RTY4CHGWTIFFIRUGRT6UHPF2GE|K00,K03,K04,K08,K12,K13,K15,K20,K27 ; Quiet Carrier = RXM7CC8SQFEYLB6CHYNGFBVDGD2FSDAQ
- seq23: Circular Multiplication = 95VLEB6UHAR2CLRL9YRTCJDJRK6UNX8M (sha ok); Rotated Bit Bus = 32G4XG7QX7VXCTQF8AV6XBC494X9XZZC (sha ok)
- seq24: Sealed Cargo = 6|0,2;1,3,5;4,6;7,12,13;8,10,11;9,14 ; Twofold Inventory = M00,M04,M08,M09,M15,M17,M18,M19,M21,M22,M24,M26,M27,M30,M31,M32,M33
- seq25: Causal Order = 24 ids order (crc ok); Red Dispatch = C00:J08>J10|C01:J03>J05|C02:J01>J09|C03:J04>J07|C04:J00>J12|C05:J06>J02|C06:J13>J11|11916 (unique optimum)
- seq26: Projection Calc = 302213100220300320000321321233311310|H05,H09,H14,H17,H19,H25,H33 (unique via z3); Twelve Notices = 22 event ids (sha ok)
- seq27: Triangular Function = F2X5E7E36XAJM2YLFXHYZRJJYSUVT97G (sha ok); Network Projection = 59 edges + perm (verified)
- seq28: Anonymous Erasure Rows = AJKGSN4HPQCKURRUST62HDBQGLCUPNVMDB23RG42JC9ASF23 (sha ok); Weighted Syntax = 71|tree (leaf = nonterminal(terminal value), mode 1 decrypted seq29!)
- seq29: Hidden Dendrite = 31 merges h:leaves; Last Logbook = 42 ids|sha(payloads); chain via digest (genesis->terminal)
- seq30: Column Cipher = S62NK9VHKJEW5BAYMVC2FT63DF3NZZNR (32ch, sha); Anonymous Scans = transforms (21 matches each)
- seq31: Serpentine Film = 6AN54Q4RKJGZQVKQ4G6QKH74ONTW2VBV (mask=field^17, odd y reversed, sha); Latent Channel = 759|path (Viterbi)
- seq32: Numbered Shares = 12 coeffs (BW over F65537, 9 errors, sha ok); Sable Grammar = 32 glosses joined | ; tense orders: future VSO, present SOV, past OVS; subj qu/obj za prefixes; num il/vor(-or irregular); verb suffixes es/ak/um
- seq33: Subset = 1,2,3,5,12,13,14,15,16,21,22,24,28,29,30 (sha); Two Half-Rounds = XNUFKHL5VL5SFYW4MK5XLQCWPX2UA5P4 (sha)
- seq34: Textile Codec = 1056-char concatenated message (archive sha ok); Perspective Survey = 6,7 (sha ok, homography k=101, 20/25 inliers)
- seq35: Parity Cathedral = two deg-7 coeff vectors | 9 bad x; Interference Spectrum = 748|123010202210312021201 (unique optimum among 720 colorings)
- seq36: Clockwork Oracle = init hex|perm|opcodes (mapping 18:ADD,38:XOR,50:XORMIX,57:MUL,70:ROL,114:MIX,127:SWAP; verified forward); Trellis Echo = msg|31,27,25|101 (Viterbi, CRC ok)
- seq37: Congruence Matrix = 236031922,159169424,529978873,636337112,122208467 (sha ok); Circular Bloom = 742-nt circle from anchor (unique of 720 passing 7 bridges)
- seq38: Mixed Radix = 694665175375 (sha ok); Carved Record Trail = REQ5F75KJ6YUHCSBGA6DEFDV89Z3CJ94ZJJK9SGJYPASTKFK (sha ok)

Conventions learned:
- puzzle answers often verified by answer_sha256 in JSON or by next-seq decryption (zlib.inflate check).
- seq27 triangular: 24-bit; seq29 logbook: digest=sha256 id|seq|time|payload|parent.
- seq37 bloom: multiplicity = round(count/6) on canonical (min of rc) 17-mers; sum == L.


## Progress update: SEQ 39-55 solved — FLAG VERIFIED

- seq39: Fragments = Q76S7436UPYGXJYEGEFSPNPJ3QK8KPTMS7NFAKF3UDY48SG6 ; Parities = 169-bit string
- seq40: Codebook = msg|0,6,5,3,4,2,1|0100111 ; Telegraph = B2TE2EZXN7A3PPPU54AU7WUV875DVE3JQSUH5LGG7YHYW3EEDB35JPDBR2LHQNJH48S6SVZKS9X47WU7BD4TFG|53:2,251:2|4:5,A:7,C:6,W:4
- seq41: Exponent = YGJRY79PR66ZC5AMKL77GPQQTWL628ZQ ; Nonlinear = 80-char msg|512-hex perm P
- seq42: Itinerary = 654|0,11,7,6,13,12,8,4,10,2,5,3,1,9,14 ; Register = 24 5-char tokens joined ','
- seq43: Vault = 23 left:right pairs ; Aliases = 22 tokens joined ','
- seq44: Jobshop = 30|0,1,0,2,3,1,2,0,3,4,2,3,4,1,4 ; Mosaic = 576-bit nonogram board
- seq45: Clock = 100 event ids sorted|D00..D06 specs ; Datum = 946,-417,971|18 range IDs|S00,...,S33
- seq46: Lexicon = 140-char msg|32 lexemes ; Trajectory = -413,-165,-4,14,-2,2|11 control points
- seq47: Plates = JSG2R56XT4JDK9X8N2DZKHXPHGU9DLWQWEYT8XR7NHG9KNJMJM4LH6YFP3TG ; Projective = N8W25RUMKPS4ZXJYCV7LVXMCPRPUMLUF
- seq48: Matching = 2140|5,3,1,4,2,6,0,8,7 ; Violet = N00>N02>N09>N15>N21>N23>N25>N32>N39>N44>N48|E121|153|38
- seq49: Delta = ZD8YGZF96MB983B49ZMFNATLEFMWL84PNLSYZ5LRRLRM67Z6 ; Mosaic(anchor 3Z3KEQ3L at (0,0), k=1; unique) = 49 tile:k entries
- seq50: Carrier = V3AHL9NFV6JWCXAZ95Z6SVWEJBGVUCC9 (CRC-verified; pilot b=3,p=19; 16x31 sync + 504x31 payload; Hamming(7,4) col-major) ; Exponent = ZVCYAX5F6TZPZMNAZQYKFMJSQXHATVBQ (symbol^e mod 65537)
- seq51: Textile = 1056-char concat of chunks 00..15 (archive sha ok; MTF-perm from 95 witnesses majority; BWT inverse by CRC/primary row; parent tag chain) ; Trail = L4FQH2QRHQYZZ5BJPNHQZ9UW8NCB4CY588KLPLKXEUWDP7ZJ (sha ok)
- seq52: Rollback = 96-hex target LBXYU data ; Scans = R00:0,2,1,1,-1,1,-142,-1016,782;... (5 scans)
- seq53: Echoes = 954-char concat of 29 genuine blocks (sha ok; rev A/B, whitening key, runs, xor-delta, crc, ordinal=pos%8, parent=prev crc&255) ; Residue = 38897655926530818396739372649542 (CRT of 12 primes)
- seq54: ProjectionCalc = 001001133110210323102001221001303311|H02,H12,H14,H42,H44,H48,H50 (MILP min 7 faults; 53 eqs rank 36) ; Timetable = G00:7,6,4;...;G08:6,3,2|N00>N03>N06>N11>N13>N16>N18>N24>N28>N35|Q065|165|41
- seq55: terminal plaintext (60 bytes) = FLAG

## FLAG (verified via scratch/submit_flag.py 21)
BYPASS_CTF{ashen_testament_f2bb92ca22d2d6683f745cf3da6b7e86}
(submit_flag returned {"success": true, "data": {"status": "correct", "message": "Correct"}})
