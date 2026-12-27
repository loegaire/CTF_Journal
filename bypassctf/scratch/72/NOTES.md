# Challenge 72 — Continuum (IN PROGRESS)

Target: http://20.207.193.56:8796 (edge, Werkzeug 3.1.9, X-Release: continuum-2026.12-ga)

## Confirmed chain so far

1. Register/login → viewer JWT, HS256, kid=default.
2. `/static/app.js` leak: orchestrator:9000/health; POST /api/probe (server-side GET, operator only); JWT signing key resolved by kid.
3. **kid SQL injection** in JWT header → choose HMAC key:
   `kid = "' UNION SELECT 'mykey42' -- "`, HTN header alg HS256, sign with `mykey42` (utf8), claims role=operator → /api/probe returns 200.
   - Token used by previous agent and reproduced successfully.
4. SSRF via /api/probe (operator token) → http://orchestrator:9000/config:
   ```json
   {"debug_asset":"/assets/app.js.map",
    "instance_seed":"c33cf4a323e5043fd359e84015fa9fa3",
    "legacy_flag":"BYPASS_CTF{0rch3str4t0r_d3c0y_n0t_th3_r34l_fl4g}",  <-- DECOY
    "note":"invite signing logic is in the debug asset. release channel is on the edge X-Release header.",
    "service":"continuum-orchestrator",
    "sign_key_part":"renderer-preview-seed"}
   ```
5. /assets/app.js.map leaks internal-app.js:
   - deriveSecret = sha256(`${signKeyPart}:${releaseChannel}:${instanceSeed}`) hex
   - invite payload exactly {email, role, scope, exp}
   - token = base64url(canonicalJSON(payload)) + "." + hmacSHA256(canonical, secret) hex
   - POST edge /api/invite/accept {"token": "..."} upgrades session to backoffice admin
6. **Forged invite accepted** with secret = sha256("renderer-preview-seed:continuum-2026.12-ga:c33cf4a323e5043fd359e84015fa9fa3").hexdigest()
   = 6dc2aeaad03c5734b1fcd70728a68c120a2c1d3a5b14dfba5714be325434fb79 (HMAC key = hex string utf8)
   - payload role=admin, scope=backoffice, email=agent72@example.com, exp now+7200 → 200
     {"message":"session upgraded to backoffice admin","status":"admin granted"}
   - Set-Cookie ct_session: header {"alg":"HS256","typ":"JWT","kid":"default"}
     claims {"email":"agent72@example.com","role":"admin","exp":...,"adm_sig":"314cb24d84871363865af6232a1ef3c41220095905ccad256e38b36140102989"}
   - adm_sig depends on email (other72@example.com → 7d0484759d847dc89e2eedb01d923193543743d648d4afff76083531162e270c), independent of exp; derivation unknown.
   - Other role/scope combos rejected 403 "invite does not grant backoffice admin".

## Post-admin exploration
- /dashboard and / identical with admin cookie (no extra links).
- Host header vhost tests (backoffice, admin.*, room, etc.) → same index page.
- Internal network via SSRF: only hostname `orchestrator` resolves (Docker DNS). backoffice/room/admin/staff/etc. do NOT resolve.
- orchestrator:3000 serves the edge app; orchestrator:9000 is orchestrator.
- Earlier 127.1 port scan 1-10000 (unreliable due to timeouts/throttle) found only 3000 and 9000.
- orchestrator:9000 route enum (GET via SSRF): only /, /health, /config, /assets/app.js.map exist (all others 404).
- No internet egress from probe (example.com → Network unreachable).
- file:// scheme blocked: {"error":"target blocked by SSRF policy (loopback / numeric hosts denied)"}.

## Active/next
- Focused edge path scan with admin cookie running (edge_rooms.py) — waiting for results.
- TODO after: test whether admin role changes SSRF policy/forwarding; probe /static/*.js and orchestrator /assets/*.map for more debug bundles; retry port scan of localhost slowly for common ports; investigate adm_sig semantics.

## UPDATE 2 (after route scans)
- Edge focused scan with admin cookie (550 theme paths: backoffice/room/decision/boardroom/warroom/control-room/admin/etc, prefixes /,/api/,/api/v1/,/admin/,/backoffice/,/ops/,/internal/,/staff/):
  ONLY known routes found: /dashboard 200; /api/login,/api/probe,/api/register,/api/invite/accept 405. No hidden backoffice path on edge.
- Orchestrator:9000 GET enum: only /, /health, /config, /assets/app.js.map.
- **BOOLEAN SQLi ORACLE CONFIRMED** in kid:
  kid = `' UNION SELECT CASE WHEN (<cond>) THEN 'mykey42' ELSE 'zzz' END -- `
  sign HS256 with mykey42. Response 200 if cond true, 403 if false.
  DB = SQLite. Tables: users (email, role, password; 1000 rows, all role=viewer, polluted by agents), signing_keys (kid, secret; 1 row kid='default').
- Extracting signing_keys.secret (48 hex chars) via blind binary search: starts 88ba75c2c7def080307f3cdbb09e9845e0cac6469055f17... (final char pending).
- users LIKE '%BYPASS%' true but many (>5) matches, likely helper-agent pollution; role column all viewer.

## UPDATE 3
- Secret extracted: `88ba75c2c7def080307f3cdbb09e9845e0cac6469055f17c` (48 hex).
  Used as UTF-8 string HMAC key for kid=default tokens (hex-decoded fails).
  Verified: forged kid=default role=operator/admin -> /api/probe 200. Role admin also accepted by probe.
- /api/probe: dead/internal IP ConnectTimeout ~5s; error bodies leak requests exception strings.
- SSRF policy bypasses confirmed:
  - 127.0.0.1 / localhost / 0 / 0.0.0.0 / 2130706433 / 0x7f000001 / [::1] / file,gopher,dict,ftp,data -> blocked 400.
  - ALLOWED: http://127.1:9000/, http://0177.0.0.1:9000/, http://[::ffff:127.0.0.1]:9000/, and
    ARBITRARY private IPs via IPv4-mapped IPv6: http://[::ffff:172.17.0.1]:80/ -> fetch attempted (ConnectTimeoutError, not blocked).
    Also octal http://0254.027.0.01/ allowed.
- Hostnames resolved from SSRF: `orchestrator`, `continuum` (and any 127.x encoding). ~113 other candidate service names (backoffice, room, decisions, boardroom, warroom, etc.) do NOT resolve. No K8s DNS (default.svc.cluster.local fails).
- Topology: 127.1:3000 = edge app, 127.1:9000 = orchestrator config. continuum:3000 = edge; continuum:9000 refused. orchestrator:3000 = edge; orchestrator:9000 = orchestrator.
  Suggests one container/pod running both (orchestrator bound 127.0.0.1:9000).
- Port sweeps (65 common + earlier 1-10000): only 3000 and 9000 found. 172 unconfirmed timeout ports from earlier noisy scan were being re-tested (no hits in first ~35); not worth 14min.
- Edge 550-path theme scan with admin cookie: only known routes (/dashboard 200; 4 POST routes 405). No /backoffice, /room, /decisions, /admin, etc.
- Orchestrator route scans (400+ paths via SSRF): only /, /health, /config, /assets/app.js.map. No render/sign/invite/verify/room/backoffice/control-plane routes among guesses.
- Edge /static traversal (encodings) and orchestrator /assets traversal: no leak. Extra asset names: 404.
- Invite validation details: expired -> 403 "invite expired"; bad sig -> 403 "invalid invite signature"; only role=admin + scope=backoffice accepted; extra payload fields ignored (JWT claims exactly email, role, exp, adm_sig).
- adm_sig: email-dependent, exp-independent: agent72@example.com -> 314cb24d84871363865af6232a1ef3c41220095905ccad256e38b36140102989; other72@example.com -> 7d0484759d847dc89e2eedb01d923193543743d648d4afff76083531162e270c.
  Not matched by 45k+ HMAC/SHA formula guesses with default/invite/seed/part/release keys.
- Public host 20.207.193.56: ports 3000,9000,9001,8797 time out; 8795 is another challenge (ignore).
- Server rate limiting: combined scans caused latency climb to 6.7s; backed off. Keep <=1 req/s ideally, avoid concurrency.

## Dead ends / ruled out
- kid path traversal to /dev/null/static/app.js (earlier agent) — wrong model; kid is SQLi.
- Role mass assignment at register/login.
- Extra edge routes from theme wordlists and Host/X-Forwarded-Host vhosts.
- Orchestrator debug assets/traversal; internet egress (Network unreachable).
- SQLite readfile() (not available).
- JWT default secret not in 5.2M password wordlist (strong random); recovered via blind SQLi instead.

## UPDATE 4
- Extension scan (.html/.htm/.js for 38 theme words + /static/*.js + maps): no hidden pages; only /static/app.js (200).
- Wave2 edge scan (199 paths: missing room synonyms backroom/control-plane/command-center/board-room/crisis-room/executive-room/chamber/oval-office/preview/warmup + /api/ variants + /dashboard/<sub> + /orchestrator/*, /renderer/*, /upstream/*) — running.
- /api/probe ignores extra JSON fields (timeout/method/json/data/headers/...): only url used, GET only, server-side timeout ~4.2s. Tested against POST-only /api/login via probe: always 405 inner.
- Mapped-IPv6 bypass reaches 127.0.0.1; subnet discovery over 172.17-31.0.{1..4} and 192.168.{0,16,..240}.0.{1..4} port 3000 found NO live hosts (124 probes, all timeouts, 140s).
- Public IP via [::ffff:20.207.193.56]:8796 and octal 024.0317.0301.070:8796 timed out from inside (no hairpin) — inconclusive re: remote mapped-IPv6.
- /dashboard and / identical for admin token, query params, and X-Release request-header variants (preview/internal/etc).
- adm_sig not derivable via HMAC/SHA over email/role/scope with any known key encoding.
- DB: emails/passwords contain '{' and '@continuum.local' (many, likely helper-agent pollution); all users role=viewer.
- Plan: check stacked SQLi (CREATE TABLE test), orchestrator ADMIN-token probe differential, orchestrator /config/<key> dynamic route, third-wave room names.

## UPDATE 5 (post-compaction)
- Port retest (253 ports incl. 177 unconfirmed + highs) finished: only 127.1:3000 (edge) and :9000 (orchestrator) open; 18080 was a throttle timeout artifact (retested -> refused fast). Both services Flask/Werkzeug (404 pages confirm), so GET on POST-only routes would show 405.
- DB re-verified: tables = 2 only (users(email,password,role), signing_keys(kid,secret)); views/triggers = 0; signing_keys rows = 1 (kid=default); users role<>'viewer' = 0; users role='admin' = 0. DB row count >= 5000 (heavy helper-agent pollution).
- DB email mining: no case-sensitive BYPASS/FLAG/CTF strings in emails or passwords (GLOB '*BYPASS*'=0 etc.). LIKE '%BYPASS_CTF{%' = 2 are lowercase "bypass_ctf{test}" test canaries. 54 emails contain '{'; 3 passwords contain '{'; 1 password matches LIKE '%bypass%' but no BYPASS/FLAG/CTF substring (likely test junk).
- Probe header/cookie forwarding not observable; invite-accept with existing admin cookie same as without; extra probe fields (include_headers/headers/debug/verbose/raw/full/meta/...) ignored; admin vs operator probe response identical.
- invite pairs with admin cookie for other roles/scopes still 403 "invite does not grant backoffice admin".
- X-Release request header (ga/internal/preview) on /,/room,/decisions,/backoffice,/admin,/flag -> no change.
- *.localhost names resolve to 127.0.0.1 and PASS the SSRF policy (decisions.localhost etc.) but edge/orchestrator ignore Host (same responses). Broad Host-header vhost scan (190 hostnames, admin cookie, / and /room, incl. *.continuum.local, *.continuum, bare words, IPs) -> no differences (only throttle timeouts).
- Parameterized paths scan (561 paths: /room/<id|slug>, /api/..., /internal/... combos) with admin cookie -> all 404.
- SSRF-based edge scan for localhost-only routes (614 internal-style paths) hit 400s timeout after covering all /internal/*, /api/internal/*, /_internal/* and part of /__internal/* -> no hits (only one outer timeout artifact).
- Orchestrator extra scans: 82 internal/_/renderer/worker paths, ~30 asset guesses (.map/.json/flag/...), 65 sign/invite paths -> all 404.
- /board, /hall, /chair(/man), /ceo, /president, /directors, /executive, /management, /leadership, /boardroom/ etc. on edge w/ admin -> 404.
- WebSearch tool is non-functional in this environment (returns meta text, no results).
- Still stuck on locating the "room". Current leading hypotheses: (a) route name still unknown on edge (admin-checked); (b) orchestrator route requiring admin credential we can't send via SSRF; (c) something about adm_sig semantics.

## UPDATE 6 (after compaction, continued)
- Admin token from 17:47 expired at 18:47 local, BUT edge still accepts it on /api/probe (200) -> exp not enforced for role check. Minted fresh 2h token anyway (exp 1798335456, same adm_sig) and saved to admin_token.txt (old in admin_token_old.txt). Fresh-token reran: param_scan (561), fresh_rerun (303 edge + trust headers), all 404/no diff.
- Discovery: edge accepts session JWT via `Authorization: Bearer <jwt>` too. With Bearer <adm_sig> (not a JWT) + valid admin cookie, /api/probe -> 403 operator role required (Authorization takes precedence over Cookie). Bearer admin JWT works. Bearer on room paths still 404.
- Port scan verified: 1-10000 only 3000/9000 (retest skipped NewConnectionError but only refused results; 18080 artifact was throttle). continuum:9000 refused; continuum common ports only 3000 -> continuum likely eth0 IP, orchestrator 127.0.0.1.
- IPv6: [0:0:0:0:0:0:0:1] etc allowed by policy but connection refused on 3000/9000; [::ffff:7f00:1] = mapped 127.0.0.1 works.
- *.localhost resolves to 127.0.0.1 and passes SSRF policy, but both apps ignore Host (broad vhost scan 190 hosts on edge + sample on orchestrator; no diff).
- /api/probe ignores method/headers/json/data/room fields even for admin; SSRF policy identical for admin. Outer headers/cookies on /api/probe produce no observable change on orchestrator /config.
- Lumora challenge (same author devjr, ch90, scratch/s90) uses /api/internal/ledger with header x-ledger-proof = sha256(reverse(challenge)+"|"+sorted(caps).join(",")+"|"+"lumora-ledger-v1"), 403 "Staff scope required." when unauthorized, client bundle/js leaks algorithm. Continuum scans of two-level /api/<internal|admin|backoffice|decisions|room>/<103 words> with admin cookie -> 0 hits (edge); orchestrator /api/<internal|admin|backoffice>/<87 words> -> 0 hits.
- /assets and /static: only app.js / app.js.map known; tried many bundle names (backoffice.js, admin.js, ledger.js, proof.js, *.map, json).
- adm_sig dictionary crack (480k words from /usr/share/dict + scanned tokens) over 14 hmac/sha256 templates -> no match.
- Edge direct + 127.1 SSRF scans: ~555 plain thematic words via SSRF (only /dashboard 200); two-level seeds/default-secrets as path segments; decoy/config vocabulary paths (/real_flag,/decoy,/sign_key_part,...), end-of-road/terminus/crossroads paths, 'the-*' and cockpit/helm/wardroom/scif/panic-room etc. -> all 404.
- DB: signing_keys 1 row default; users role<>viewer 0; our admin email agent72@example.com EXISTS in users (TRUE). email/password flag-like content: only test canaries (bypass_ctf{test} x2, mixed-case bypass in 1 pw). hq email contains 'continuum' (likely hq@continuum...).
- Still no room/flag endpoint. Unexplored: route name knowledge; big wordlist scan; POST-only routes on orchestrator (can't send); cookie forwarding unprovable.

## UPDATE 7 (INSTANCE RESET + post-reset)
- **INSTANCE RESET DETECTED**: orchestrator /config instance_seed changed c33cf4a323e5043fd359e84015fa9fa3 -> c3602eab160fd903f9649807011390fb. users table dropped from 5000+ to 16 rows; old admin JWT now 403 (default signing key changed at reset; signing_keys 1 row new secret). Edge X-Release unchanged continuum-2026.12-ga.
- New invite secret = sha256("renderer-preview-seed:continuum-2026.12-ga:c3602eab160fd903f9649807011390fb") = c1798b93011e2dad27b9c43a12a6280d7230075a97f245bb1ceeb3cd34abb537.
- Minted fresh admin token (saved admin_token.txt): claims email agent72@example.com, role admin, exp, adm_sig f65ba243eec81b0be71f0352ffa105043d41cf87d5b9178f093fc836ac7539cd. invite_client.py INSTANCE_SEED updated.
- Fresh DB 16 rows: 2 room-*@example.test (e.g. room-e3e77fb0@example.test), some @continuum.test/@example.com; no flag-like rows (all EXISTS checks false for flag/secret/admin/etc). Looks like other agents' fresh test registrations.
- Post-reset valid-admin scans: param_scan(561) 0; fresh_rerun(303+trust hdrs) 0; twolevel /api/<internal|admin|backoffice|decisions|room>/<103 words> 0; orchestrator twolevel /api/<internal|admin|backoffice>/<87> 0; Bearer-admin room paths 0; release/deploy/promote 2-level (599) 0; capitalized paths 0; query-param view switching 0; batch3 description words (crew/storm/lights/seams/platform/sre/infra/vote/override, 109x3) 0; header+proof scan (330 paths w/ X-Adm-Sig/X-Admin-Sig/X-Room-Proof/X-Backoffice-Proof/X-Proof + admin cookie) 0; preview/unfurl names (orch+edge) 0; seed/secret/adm_sig-derived path segments with NEW seed (/room,/api/room,/decisions covered, 480) 0; email-in-path 0; traversal round2 encodings 0; orchestrator admin-cookie scan (268) only /config /health.
- adm_sig confirmed per-instance (same email different sig across resets) => HMAC with per-boot server secret, not derivable from config.
- JWT claim injection via invite email (quotes/backslash/newline) not possible (proper JSON escaping).
- Trajectory: route name still unknown. All evidence says edge+orchestrator have same small route set.

## UPDATE 8 (final post-reset attempts, still unsolved)
- Post-reset valid-admin attempts all negative: header_room_scan (330 paths with X-Adm-Sig/X-Admin-Sig/X-Room-Proof/X-Backoffice-Proof/X-Proof + cookie); admin_ssrf_combo (242 paths via 127.1 SSRF with ADMIN outer cookie); freshseed root scan (160 new-seed-derived values at '/'); vhost x path scan (31 hosts x 14 room paths, Host header); UA-gating scan (13 renderer/orchestrator UAs x 17 room paths); action segments under /room//decisions//boardroom//backoffice//admin//api/* (280 paths: decide/vote/approve/enter/join/...); decision-process nouns (minutes/motions/approvals/orders/rulings/verdicts/directives/resolutions/docket/... 480 paths under internal/backoffice/admin/decisions/room prefixes); same nouns with all proof headers (400 paths); preview/unfurl names on orchestrator+edge; uppercase LOCALHOST blocked by policy (case-insensitive); Hindi regional room names; invite-accept extra body fields (room/enter/action/scope/next/...) ignored; email-in-path; traversal round2; orchestrator admin-cookie scan 268 paths (only /config,/health); JWT claim injection via invite email impossible (JSON escaping).
- Confirmed at end: edge X-Release continuum-2026.12-ga; new seed c3602eab160fd903f9649807011390fb; new invite secret c1798b93011e2dad27b9c43a12a6280d7230075a97f245bb1ceeb3cd34abb537; fresh admin token in admin_token.txt (adm_sig f65ba243eec81b0be71f0352ffa105043d41cf87d5b9178f093fc836ac7539cd).
- STATUS: UNSOLVED. Room endpoint/flag not located. No flag candidate verified via submit_flag.py.
