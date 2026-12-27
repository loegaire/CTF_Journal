# Challenge 76 — The Last Retry (Misc 200, 58 solves) [SOLVED]

- URL: https://lastretry.isdf.tech ; author jasuskixd.
- Game: 24-stage hand-gesture challenge, 88s global timer, ~3.9s per stage, pose detection done client-side with MediaPipe hand landmarker (/gestures.js?v=8, /tracking.js?v=8); client POSTs JSON `{pose,hands,world,hints,positions,quality}` feature frames to /api/run.
- API: GET /api/run -> {ok,version:8,status:ready,stages:24}; POST {action:'start'} -> {token,target,art,step,total,round,boss,bossStep,mode,deadline,globalDeadline,serverNow,graceLeft}; POST {action:'answer',token,samples:[6 frames],recoveryMs} -> retry / ok(next stage) / won{flag,elapsed}.
- Validation: server accepts 6 client-supplied feature frames that its rule evaluation classifies as the target gesture. No webcam needed: we synthesized normalized 21-landmark hand arrays for every gesture in gestures.js (finger patterns, pinches, dual pairs) and validated locally with the same module in Node (gen_sample.mjs).
- 47 hand/pinch/dual targets all passed local recognizeDetailed(target).label===target, confidence>=.65.
- Runner (runner.mjs) posts 6 identical samples per stage immediately; won in 18.8s: flag BYPASS_CTF{e2621e83763cad62ce2ae36f6c51} (submit_flag.py -> correct).
- Files: scratch/76/gen_sample.mjs, scratch/76/runner.mjs. External copy of gestures.js at /tmp/lr_gestures.js (fetched from /gestures.js?v=8).
