# Challenge 59 — Greyhaven: The Last Evacuation (Forensics, 150)

Flag: `BYPASS_CTF{RUN-19B7067568_ACK-59B72360AA_AK-6D62D1450D_CL-0B39B69950}`

Submission result: `{"success": true, "data": {"status": "already_solved", "message": "Correct but you already solved this"}}`

## Verified chain (all timestamps UTC)

1. **Dispatch (E01)**: incident report narrows to WEST gate EVACUATION, 19:28:55–19:29:20Z, seal ending 7C2F, state ISSUED.
   Candidates: DS-9B021E7D45, DS-A6FFD1072B, DS-224E33C1DD (NORTH DS-B673230C96 out of scope; VOIDED ignored).
2. **Access (E02)**: GRANTED + VERIFIED + ACTIVE badge sessions for all three candidates (further narrowed by later steps).
3. **Workstation (E03)**: UTC = local - offset. W-1642 offset -42; EXPORT_COMMIT RUN-19B7067568 local 19:29:07 -> 19:29:49Z, within [login 19:29:19Z, +120s].
4. **Relay mail (E04)**: ACCEPTED mail for RUN-19B7067568 -> MID-C987D7F5AE@relay.qz.invalid.
5. **Browser (E05)**: HTTP 200 + COMPLETE -> DL-2830B5793CD705BD, station SCAN-FD31.
6. **Scanner (E06)**: FINAL capture matching download GUID -> CAP-F69D7BBA0C.
7. **Relay telemetry (E07)**: event=ACK for CAP-F69D7BBA0C / SCAN-FD31 -> ACK-59B72360AA (VOL-2A16C8, TAG-B7C3E0ACB8).
8. **Field recorder FAT12 (E08)**: matching volume+tag+capture -> REC-498A4C4B2F, journal JR-9A589E77BF, COMMITTED.
9. **Archive audit (E09)**: COMMITTED TX-144084BA9D -> bundle BND-FD06446135 rev 10, sha256 6771f4868c4a084a32f1abaf94e0f71dcc223d04d4d80965c5f69f951312ab37.
10. **Fragments (E10)**: frag-14EABD5BEAAA.bin + frag-EDC046C04813.bin + frag-75D4545E8059.bin -> sha matches; archive_key AK-6D62D1450D, manifest MAN-4D43AA2C13.
11. **Backup catalogue (E11)**: latest VERIFIED <= blackout 20:00:00Z = SNAP-BFA91C3A00 (19:31:27Z) -> M-CC6B1CD9.json, sha256 56e7eaac7aa7bf363eb4fdd15bf29a6f42f2e5a222adf5590b6a9bb1b2c88d13.
12. **Sealed zip (E12)**: M-CC6B1CD9.json sha matches; manifest MAN-4D43AA2C13, seal QZ-C835B-7C2F, content_state SEALED.
13. **Closure (E13)**: CL-0B39B69950 has GATE_REVIEW ACCEPTED + MEDICAL_REVIEW ACCEPTED (19:32:07Z) for exact manifest hash. Decoy CL-8C58F615E3 has GATE withdrawn.

Competing chains fail at:
- DS-9B021E7D45 / RUN-7726212902 / ACK-F61CC4EE23 / AK-6F24BED844 / MAN-3EC1B292DB: no closure with both reviews accepted (GATE withdrawn).
- DS-A6FFD1072B / RUN-FA01307E75 / ACK-EF3B0A8959: archive transaction only STAGED/ROLLED_BACK.

## Answers
1. RUN-19B7067568
2. ACK-59B72360AA
3. AK-6D62D1450D
4. CL-0B39B69950
