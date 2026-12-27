# Multi-Collection Provenance Chain Reconstruction (BypassCTF Greyhaven)

## Category / root cause
Forensics case built from 13 evidence collections. The flag is four identifiers from a
single accepted chain (run_id, ack_id, archive_key, closure_id). Every collection adds a
filter or a decoy; the wrong path is usually a plausible partial chain that fails a later
independence check (relay status, durable archive commit, blackout rule, dual review).

## Method
1. Read every collection_notes.txt — it encodes the exact acceptance rule of that source
   (e.g. "GRANTED + VERIFIED + valid active badge", "UTC = local - offset", "only ACK
   records the accepted write", "latest VERIFIED snapshot at/before blackout").
2. Seed candidates from the incident report scope (gate, packet class, time window, seal
   suffix, ISSUED not VOIDED). Expect several near-identical candidates.
3. Propagate each candidate through the full chain, keeping every intermediate id:
   dispatch -> reader session (verified badge) -> workstation commit within
   [login, login+120s] after clock correction -> relay mail ACCEPTED Message-ID ->
   browser COMPLETE+HTTP200 download GUID -> scanner FINAL PNG tEXt CaptureID ->
   UDP telemetry ACK record (match capture_id+station, ignore NACK) -> FAT12 recorder
   record (match volume+record_tag+capture_id) -> archive sqlite COMMITTED tx:
   bundle/revision/document_sha256 -> recovery fragments (try all candidate concatenations
   and match SHA-256) -> archive_key -> backup catalogue latest VERIFIED <= blackout ->
   member_name+member_sha256 -> sealed zip (verify independent SHA-256) -> closure_id with
   both MEDICAL_REVIEW and GATE_REVIEW ACCEPTED for the same manifest hash.
4. Use the closure/source-specific rules to kill candidates:
   - VOIDED dispatch; GRANTED+UNVERIFIED or DENIED reader events; DRAFT/ABORT commits;
     commits outside the login+120s window; REJECTED/DRAFT mail; INTERRUPTED/CANCELLED
     downloads; PREVIEW scans; NACK telemetry; STAGED/ROLLED_BACK archive txs; UNVERIFIED
     or post-blackout snapshots; WITHDRAWN reviews.
5. If two candidates still close, the incident scope (e.g. gate=WEST vs NORTH) picks the
   intended one.

## Tools/formats
- Parse classic pcap manually (Ethernet/IP/UDP port 48100, JSON payload).
- PNG tEXt chunks: 8-byte sig, then length/type/data/crc chunks.
- FAT12: copy image, use mdir/mcopy -i; FAT timestamps 2s precision UTC.
- SQLite journals: append-only, a single record may have COMMITTED/STAGED/ROLLED_BACK
  rows with the same timestamp — filter state='COMMITTED'.
- Recovery fragments: reconstruct with itertools.product over per-index candidates and
  compare full SHA-256 to the committed digest, no separators.

## Pitfalls
- The same run_id appears in ACCEPTED, REJECTED and DRAFT mails; only ACCEPTED counts.
- A run can have a valid commit window and ACCEPTED mail yet fail at closure.
- The latest VERIFIED snapshot at/before blackout may be after the reconstruction time
  (19:31) and before the blackout (20:00) — do not pick the earliest snapshot.
- Review rows can have two closure_ids for the same manifest (one withdrawn, one
  accepted); require both roles ACCEPTED under the same closure_id and exact member sha.
