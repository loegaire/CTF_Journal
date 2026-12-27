New task from the user: help solve the Bypass CTF challenge set so we can retrieve all flags. Work in /home/thinh/ctf/bypassctf. Read notes.md and dumps/challenge_summary.txt first.

Assigned remaining challenges (not yet solved):
- 70 Left Behind (OSINT): artifacts/files/70_you_cant_find.png (flag format BYPASS_CTF{oldname_DDMMYYYY})
- 71 Quarantine Zone Perimeter (OSINT): artifacts/files/71_wowww.png (flag format BYPASS_CTF{CODE}; paid hint available via CTFd hints API cost 50 if useful)
- 84 Greedy Admins? (OSINT): artifacts/files/84_send_money_get_flag.jpeg
- 72 Continuum (Web): http://20.207.193.56:8796 (prior notes in scratch/web_dumps/cont_index.html, cont_app.js; /static/app.js leaks internal notes: health-probe POST /api/probe {"url":"..."} SSRF, GET http://orchestrator:9000/health, HS256 session tokens with key resolved by `kid`)
- 73 Blackbox (Web): http://20.207.193.56:8080 (prior dumps scratch/web_dumps/bb_index.html; /assets/worker.min.js ECDH P-256 + AES-GCM encrypted gateway, /assets/app.min.js, /telemetry_rules.json)
- 3 Sanity Check: https://bypassctf.isdf.tech/play/sanity
- 4 Dead Air II: https://bypassctf.isdf.tech/play/dead-air
- 5 Residual Signal: description is only "Scroll UP/DOWN" and no link in API description — find how to reach it.
- 6 Internal Ops Panel (Web): no link in API description; find how to reach it (description: internal tool to trigger automated jobs from a web form; find out what it trusts that it shouldn't).

Notes:
- Direct curl to https://bypassctf.isdf.tech/play/* returns 403 (Cloudflare/Turnstile); use the headed Playwright + /usr/bin/google-chrome approach in scratch/login2.py (cookies/session are in dumps/, session cookies in dumps/session_cookies_auth.json). Web challenge targets at 20.207.193.56 are reachable directly without Cloudflare.
- Do NOT modify anything under artifacts/ (original artifacts untouched). Put all scripts, dumps, extraction in scratch/agents/omp2/.
- Verify high-confidence candidate flags via CTFd API using scratch/submit_known.py as reference (cookie in dumps/cookie_header_auth.txt, CSRF nonce from https://bypassctf.isdf.tech/challenges, POST /api/v1/challenges/attempt). Only submit flags you are confident in; record verified "correct" flags in scratch/agents/omp2/verified.json.
- When finished, report per challenge: confirmed flag (or best candidate), verification status, concise method/evidence, and unresolved leads.
