# Challenge 3 — Sanity Check (bypassctf) — SOLVED 2026-12-27

Flag (verified via scratch/submit_flag.py -> {"status":"correct"}):
    BYPASS_CTF{sanity_a6ef1f3fd95e5aab695b0ad5cada8fe5489b323c28fa9ad2}
Saved in ../../dumps/verified_flags.json as key "3".

Winning session: 467334c0-c0ce-44d5-85e6-7f0c970d1b47
Winning password (131 graphemes, 67 digit sum):
    1317#0d1e41-1924-07:20https://www.youtube.com/watch?v=xvFZjo5PgG0&t=4s7Rg8#bdxuBghumjjpxu₾JulyVeVIIguilt🌖brazil🐛🏋️‍♂️🏋️‍♂️🏋️‍♂️i love jasuskixd

## Transport
- Game server https://16.178.198.97:8443, cookie __Host-play-sanity=b9d0449...2c7d (see api.py), verify=False.
- All endpoints under /sanity/api/... (api.py `S` session with browser-like headers; 0.1-0.6 s RTT).
- evaluate: POST /sanity/api/evaluate {sessionId, edits:[snap(text),...], delta:true}
  -> {status, unlockedCount, allPassed, rules:[...]} ; wrong-but-valid edits are harmless;
  breaking a PASSED rule => status "lost" (password erased). Some rules (24/25) can flip False
  transiently without loss (observed repeatedly; the old run relied on it too).
- Grapheme snapshots: grapheme_util.snap(text) = [{"char":g},...] (emoji ZWJ = 1 grapheme).
- HARD CAP: 131 graphemes. >131 => 400 {"error":"Invalid text"} (no loss, text unchanged).
- BULK: strip LCP+LCS between old/new snapshots => max(len(old_mid),len(new_mid)) <= 8 else LOSS.
- Rule 5 digit sum == 67 at EVERY snapshot; Rule 9 roman-run product == 35 at every snapshot;
  Rule 7 at least one uppercase roman numeral; Rule 22 sacrificed letters absent (ci) at every snapshot.

## Rule map (final state)
1 len>=17 | 2 currency (₾) | 3 uppercase | 4 special | 5 digit sum 67 | 6 month (July)
7 Roman numeral | 8 moderator (jasuskixd, inside compliment) | 9 roman product 35 (VeVII = V·VII)
10 captcha (case/case-exact: bdxuBg) | 11 wordle (guilt for 2026-12-27) | 12 element symbol (Br/Li from brazil)
13 moon 🌖 | 14 country (from extra.countryVisual: christ -> "brazil") | 15 bounded 4-digit leap year (1924, dash-bounded)
16 chess best SAN (FEN 7k/8/5N2/8/8/8/8/6RK w -> Rg8#) | 17 🐛 | 18 poop echo (T+🐛+💩💩 then T+🐛) | 19 3x 🏋️‍♂️
20 compliment ("i love jasuskixd", chunked) | 21 exact YouTube URL | 22 sacrifice (N,Q) | 23 hex color (#0d1e41)
24 includes own length ("131") | 25 length prime (131) | 26 time (07:20) | 27 no 4 identical in a row
28 Morse audio word (humj) | 29 reflex token (jpxu)

## Verified step sequence (session 467334c0)
A) Build rules 1-9:
   type "sanity-test-123AB₾" incrementally (batches of 8 snapshots),
   then snap "sanity-test-99999994AB₾", +June chars, +X, +Preacher chars, +VeVII chars, then del X
   -> unlocked 10 (captcha pending).
B) Captcha: GET /sanity/api/captcha/{sid}?v=1 once. 168x64 PNG, 6 glyphs, 4px block grid,
   ink (15,23,42). block '#' if ink>=10 px, '+' if >=4. 7 rows tall = cap/digit, 5 rows = lowercase.
   This run: b d x u B g  -> "bdxuBg"  (B is the 7-row glyph with a middle bar; lowercase g 5-row).
   Insert after "99999994" (digit-neutral: no digits in bdxuBg) -> unlocked 11.
   NOTE: a second GET re-renders the SAME captcha text (noise differs) - our first read (0 instead of B) was wrong.
C) +" guilt" (NYT wordle 2026-12-27), +"🌖", +" brazil" (countryVisual landmarkType=christ).
D) leap: "99999994" -> "999-1996-96" (mids 99994(5)->-1996-96(8), digit sum kept 67).
E) chess: FEN from extra.chess; python-chess mate-in-1 = "Rg8#"; replace "96" -> "7Rg8#" (digits 9+6=15 = 7+8).
F) 🐛 (injectPoop 💩💩) -> eval [T+🐛+💩💩, T+🐛] -> 3 emoji one snapshot each -> "i love ", "jasuski", "xd".
G) URL build (each step <=8 diff): "sanity-test-"->"sanity-", "999-1996-7"->"99-1996-97",
   "97Rg8#"->"5&t=4s7Rg8#", "&t=4s"->"G0&t=4s", "G0&t=4s"->"PgG0&t=4s", "5PgG0"->"xvFZjo5PgG0",
   "xvFZjo5PgG0"->"watch?v=xvFZjo5PgG0", ...->"ube.com/watch?v=...", ...->"www.yout"+"ube.com/...",
   "www.yout"->"https://www.yout"  -> unlocked 22.
H) Sacrifice: "June"->"July"; rm "sanity-"; letters now absent: n,q; POST /sanity/api/sacrifice {letters:["N","Q"]},
   eval same text -> unlocked 23.
I) hex: extra.hexImage reads "#0d1e41" (dominant swatch colour). "99-1996-" -> "93#0d1e41-1996-"
   (9(1) -> 3#0d1e41(8); digit sum 18 -> 18). Then "93#0d1e41" -> "13107#0d1e41" (g=131, "131" present):
   unlocked 24/25 (len 131 prime, contains "131").
J) time: clock extra.clockImage = "07:20 (7:20 AM)".
   Need 5 chars: shrink "Preacher"->"He-" (8->3, g 126, rules 24/25 flip False transiently, NO loss),
   then "-1996-https" -> "-1924-07:20https" (mids 96-(3) -> 24-07:20(8); leap 1924 valid; digits 25 -> 16+9=25)
   -> g=131 -> unlocked 28 (rules 24,25,26,27 all pass).
K) Morse audio: GET extra.audioUrl (wav 16k mono). Loud chirp layer (RMS>7000) is the word:
   chirp durations: G1 [0.10,0.07,0.11,0.10] = "...." H ; G2 [0.11,0.10,0.30] = "..-" U ;
   G3 [0.31,0.22] = "--" M ; G4 [0.085,0.27,0.23,0.31] = ".---" J  -> "humj".
   (G3 chirp1 has a 14 ms mid-dip at ~2.48s - NOT an element gap; true element gaps are 80-112 ms.)
   Freed 4 graphemes: rm 2 spaces (before guilt/brazil) and "AB"; inserted "humj": first guess "huwj" failed
   harmlessly (unlocked stayed 28), then "humj" -> rule 28 True, unlocked 29.
L) Reflex: open SSE GET /sanity/api/reflex/stream/{sid} in a thread, POST /sanity/api/reflex/hit repeatedly
   (~40ms apart) until {unlocked:true} (hits 1..3). extra.reflex.tokenImage = 120x53 PNG -> glyphs
   5-block (15 px) lowercase: j p x u  -> "jpxu".
   Freed 4 more: rm "He-" (3 chars; element still ok from "br"/"li" in brazil) and "13107"->"1317" (remove a 0,
   digit sum unchanged) -> g 127; insert "jpxu" after "humj" -> g 131, contains "131" -> allPassed TRUE.
M) Endgame:
   POST /sanity/api/lock {sessionId, chars: snap(T)} -> {locked:true, length:131, secondsAllowed:105}
   PHASE "confirming" (text erased, 105 s countdown).
   *** ANTI-BOT: POST /sanity/api/confirm immediately after lock => 400
       {"error":"Suspicious instant submission detected. Type your password normally."}
       It was accepted at ~25 s elapsed (seconds=80). WAIT ~15-25 s after lock before confirming! ***
   POST /sanity/api/confirm {sessionId, password: T} -> {"status":"finale"}.
   Finale state machine (POST /sanity/api/finale {sessionId,id,practice:false,action,value}):
     ready {id,...} --"start"(id=state.id)--> study {id, round, lives, ms, path[]}
     study: MUST wait ms+30 ms (client timer) then action "next" with study id. Earlier => 409
            "This turn is no longer available." (retry); later => "Study window expired." -> lives--.
            (ms: 5500 / 5000 / 4500 for rounds 1/2/3.)
     cue {id, ms(1550/1250/1050), arrow, turn, step, total}: answer value = (arrow+turn)%4
        (0=↑,1=→,2=↓,3=←; turn names Follow/Turn right 90°/Opposite/Turn left 90°). Answer immediately.
     recall {id, ms(8500/8000/7500), turns, reverse, count}: value = [rot(p,turns) for p in path],
        reversed if reverse true (round 3).
        rot: r,c=divmod(i,3); k=0:i ; k=1: c*3+(2-r) ; k=2: (2-r)*3+(2-c) ; k=3: (2-c)*3+r.
     after round 3 recall -> {phase:"won", verification:{ready:true}}.
   POST /sanity/api/claim {sessionId} -> {"flag":"BYPASS_CTF{sanity_a6ef...}"}  (verified "correct").

## Pitfalls that cost the previous run (session 254367b0)
- Finale "next" too early => 409; doing it many seconds later => "Study window expired." x2 => lives 0 => LOST =>
  /session returns a NEW session with empty text (whole build gone). Do the whole finale in ONE script.
- Confirm too fast after lock => 400 anti-bot error (not a loss; the countdown keeps running).
- >131 graphemes => 400 Invalid text.
- Breaking a passed rule => loss: keep digit sum 67, roman product 35, no 4-run, sacrificed letters absent at EVERY snapshot.
