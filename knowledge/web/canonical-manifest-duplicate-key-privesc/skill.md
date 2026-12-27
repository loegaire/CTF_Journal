---
name: canonical-manifest-duplicate-key-privesc
description: Signed-manifest verifier resolves duplicate JSON keys first-wins and drops __proto__, while the applier's JSON.parse resolves last-wins; duplicate "store" smuggles store=null (store 0 = platform catalog operator) to grant staff scope and read the internal ledger (BypassCTF Lumora Marketplace)
---

# Signed Manifest Canonicalization Differential (BypassCTF "Lumora Marketplace")

**Category:** Web / business logic + JSON canonicalization / parser differential.
**Root cause:** "Manifests are signed by Lumora; the server verifies the signature over the manifest's canonical form." The server canonicalizes the submitted raw JSON string with a duplicate-key-**first-wins** canonicalizer (which also drops an own `"__proto__"` key), verifies the HMAC against that, and then applies `JSON.parse(raw)` — where duplicate keys are **last-wins**. The signed view and the applied view of the same document differ.

**Chain**
1. **Customer → seller (refund TOCTOU):** POST /api/refund checks order status and credits the wallet non-atomically. A `threading.Barrier` burst of 30–60 concurrent refunds on the single $200 order credits it many times. With wallet ≥ $750, POST /api/seller/apply. A nested `meta` object carrying approval-shaped fields inside the apply body flipped the application to an activated seller (bond debited), exposing GET /seller.
2. **Seller dashboard:** GET /seller renders a signed, replayable example manifest for your store (#33): `{"store":33,"nonce":"...","updates":[{"id":1,"price":25},{"id":6,"price":89}]}` plus its signature. POST /api/seller/bulk takes `{manifest: <raw string>, sig}`.
3. **Differential discovery (offline reasoning + one request per variant):**
   - canonicalization makes key order/whitespace irrelevant and fails on any added field or changed value;
   - duplicate key, signed value first then attacker value last → HTTP 200, signature valid, applier uses last value (`store` echoed in the response proves it);
   - duplicating the `updates` key lets the whole array be replaced (any entries, any types, no field validation);
   - an own `"__proto__"` member does not affect the signature (canonicalizer builds sorted plain objects via assignment, so `__proto__` sets the prototype and is dropped from the serialized canonical form).
4. **Seller → staff:** duplicate `store` (signed 33 first, `null` last): `{"store":33,...,"store":null}` → `{"ok":true,"applied":2,"store":0,"note":"platform catalog operator — staff scope granted"}`.
5. **Ledger:** GET /internal now exposes `window.__LCHAL__` and `window.__CAPS__=["seller","staff"]`. From /js/ledger.js: `proof = sha256(reverse(challenge) + "|" + sorted(caps).join(",") + "|" + "lumora-ledger-v1")`; send as `x-ledger-proof` to GET /api/internal/ledger → rows contain the flag in the `root` / `secret` note.

**Why it works:** non-canonical JSON has more than one meaning. The verifier and the consumer each pick a different interpretation of duplicate members (and of `__proto__`), so a signature over "the canonical form" authenticates bytes that the application then reads differently.

**Lesson:** verify and use the SAME parsed object (parse once, canonicalize the parsed AST, reject duplicate keys and prototype keys — JSON.parse already keeps only the last, so canonicalizing post-parse with the same parser is safe). Canonicalizers that re-serialize plain objects by assignment silently lose `__proto__`. A "raw string to preserve signed bytes" API is a red flag for parser-differential bugs.
