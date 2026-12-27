New task from the user: help solve the Bypass CTF challenge set so we can retrieve all flags. Work in /home/thinh/ctf/bypassctf. Read notes.md and dumps/challenge_summary.txt first.

Assigned remaining challenges (not yet solved):
- 48 Jackson Gatekeeper (Reverse Engineering): artifacts/files/48_Jackson_Gatekeeper.bin
- 43 Cordyceps Transmission (Cryptography): artifacts/files/43_Cordyceps_Transmission.dat (starts with magic SPC9 + JSON)
- 61 Mercy's Last Resonance (Forensics): artifacts/files/61_Mercys_Last_Resonance.wav
- 56 The Silence of Fireflies (Forensics): artifacts/extracted/56/Transmission_01..03.wav (original zip artifacts/files/56_*)
- 58 What Silence Conceals (OSINT/Stego): artifacts/extracted/58/unknown_img.jpeg
- 82 Butter+Flyyy (Misc): artifacts/extracted/82/handout/*.png
- If time permits: 59 Greyhaven: artifacts/extracted/59 (README.md + 13 evidence dirs).

Rules:
- Do NOT modify anything under artifacts/ (original challenge artifacts stay untouched). Put all scripts, extractions, dumps in scratch/agents/omp1/.
- Challenge flag format BYPASS_CTF{...}.
- You may verify high-confidence candidate flags via CTFd API using scratch/submit_known.py as a reference: cookie in dumps/cookie_header_auth.txt, CSRF nonce from https://bypassctf.isdf.tech/challenges, POST https://bypassctf.isdf.tech/api/v1/challenges/attempt with JSON {"challenge_id": <id>, "submission": "<flag>"}. Only submit flags you are confident in (no blind guessing/brute force). Record only verified "correct" flags in scratch/agents/omp1/verified.json.
- When finished, report per challenge: confirmed flag (or best candidate), verification status, concise method/evidence, and any unresolved leads.
