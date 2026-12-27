# GREYHAVEN: THE LAST EVACUATION

> When the quarantine lights went out, the last thing the west relay transmitted was a ledger.
> By dawn, the evacuation records had disappeared, and three surviving paper copies disagreed.
> No one knew whether the original was lost, replaced, or simply buried beneath the wreckage.

## Briefing
The fictional Greyhaven Quarantine Zone was evacuated during a communications collapse on
17 September 2034. The missing **evacuation clearance register** is required to account for
the survivors. Investigators acquired thirteen collections from abandoned systems. Many
records are legitimate but unrelated; some reflect failed attempts, corrections, or old versions.
The job is to establish the provenance of the accepted register and complete the case.

All data is synthetic. All systems, identities, addresses and events are fictional.
There are no external services, live targets, executable payloads, or internet dependencies.
Read-only examination is sufficient. Preserve the originals and work on copies.

## Evidence register
The thirteen evidence directories are listed in acquisition order. Their collection notes explain
source semantics; they are NOT a walkthrough. File integrity is recorded in SHA256SUMS.txt.
The collector did not determine which dispatch, identity, transfer or archival version is relevant.
Cross-reference independently recorded identifiers and account for local clock offsets.
You may use any offline forensic tools. CSV, JSONL, EML, SQLite, PNG, PCAP, FAT12 and ZIP
are all conventional formats.

## Collection register
| Collection | Source and reason for acquisition |
|---|---|
| 01 | Gate incident report and dispatch register: scope and contemporaneous authorizations. |
| 02 | Physical access system: badge validity, presence, and workstation session. |
| 03 | Workstation event journal: export activity and the clock-calibration record. |
| 04 | Relay mail spool: review decisions and downstream message references. |
| 05 | Browser profile: observations of visits and completed or interrupted downloads. |
| 06 | Receipt scanner exports: acquisition state and device-associated metadata. |
| 07 | Passive relay capture: requests, acknowledgements, and retries. |
| 08 | Recorder disk image: local durable write records recovered from storage. |
| 09 | Archive journal: durable archive transaction versus staged or rolled-back work. |
| 10 | Damaged index recovery set: alternative recovered byte fragments. |
| 11 | Immutable backup catalogue: historical, draft and later snapshot records. |
| 12 | Backup ZIP preservation copy: exact bytes referenced by the catalogue. |
| 13 | Independent review board records: final acceptance or withdrawal of a case. |

A local recorder commit and an archive-journal commit are separate events. A record may be
locally preserved even if the downstream archive transaction subsequently failed. The archive
collection may also contain staged, historical and post-blackout material. Presence alone does
not establish authenticity. Documents and scanner images are synthetic forensic artifacts.

## Submission
The review board requires four answers belonging to the SAME successfully closed case.
Answer these four questions in order:

1. Which export run was durably committed by the verified operator? (run_id)
2. Which relay acknowledgement confirms the accepted write of the finalized receipt? (ack_id)
3. What archive key is recovered from the committed document reconstruction? (archive_key)
4. Which closure identifier has both independent reviewers accepting the exact sealed register? (closure_id)

Keep the answers exactly as recorded, including their prefixes, hyphens and case.
Join them with underscores, in question order; do not add spaces or hash the answers.

Flag format: BYPASS_CTF{RUN-XXXXXXXXXX_ACK-XXXXXXXXXX_AK-XXXXXXXXXX_CL-XXXXXXXXXX}
Replace each X-placeholder with the corresponding exact identifier; retain the prefixes.
Consult the closure protocol in the final evidence collection for submission rules.
A plausible partial chain is not sufficient; all four answers must describe the same accepted case.

