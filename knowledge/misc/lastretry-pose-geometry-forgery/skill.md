---
name: lastretry-pose-geometry-forgery
description: Client-supplied webcam pose features can be forged by synthesizing 21-landmark hand arrays that satisfy the shared gesture classifier (BypassCTF The Last Retry)
---

# Forging Client-Side Pose Geometry (BypassCTF "The Last Retry")

**Category:** Misc / web-client trust.
**Root cause:** The browser runs MediaPipe hand landmark detection and posts *derived* feature frames (`{pose,hands,world,hints,positions,quality}`) to `/api/run`; the server re-evaluates gesture rules on the supplied geometry and never attests the camera input. Any JSON matching the target gesture passes.

**Method**
1. Fetch the game JS (`/main.js`, `/gestures.js`, `/tracking.js`). `main.js` builds features via `features(null, hands, aspect, world, [])` and submits `input.slice(-6)` to `{action:'answer', token, samples, recoveryMs}`.
2. `gestures.js` is an ES module; import it in Node and use `recognizeDetailed(sample, target)` as a local oracle.
3. Synthesize a normalized 21-point hand (wrist at origin, middle MCP at (0,1,0)): MCPs at index(-0.35,0.93) middle(0,1.0) ring(0.33,0.93) pinky(0.58,0.80); extended fingers straight (scoring saturates), curled fingers folded back toward the palm, thumb extended far or tucked near the index MCP; pinches place the thumb tip exactly at the target fingertip and keep other tips >0.43*scale away.
4. Dual gestures: two hands + `positions` chosen so `positions[0]<positions[1]` gives the ordered pairing; unordered duals try both orders.
5. API: POST `{action:'start'}` to get token/target/deadline (~3.9s per stage, 88s total), then POST six identical samples per stage; respond immediately; handle `retry` vs `won{flag}`.

**Why it works:** the gesture threshold is `label===target && confidence>=0.65`; crafted geometry yields 0.86-0.99. The server's only trust anchor is the client-computed feature vector.

**Lesson:** whenever a web game proves "skill" by sending derived sensor features, treat the feature vector as attacker-controlled; require raw signed frames or server-side inference.
