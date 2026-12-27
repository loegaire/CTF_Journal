# Skill: 29-rule browser password gauntlet driven over its JSON API (BypassCTF "Sanity Check")

**Category:** Misc / web puzzle chain + timed in-browser games. Target: React "password game" behind an
HttpOnly cookie; every keystroke is an `evaluate` snapshot, 29 stacked rules unlock one by one, then a
3-round split-attention finale gates the flag.

## Pattern / tells
- The whole game state is the server session (`POST /sanity/api/session` -> `{sessionId, phase, text, ...}`);
  the DOM is a thin renderer. Read the bundle (`index.js`) for endpoint names, field names and the state machine.
- `POST /sanity/api/evaluate {sessionId, edits:[graphemeSnapshot,...], delta}` returns `{unlockedCount, allPassed,
  rules:[{id,passed,kind,extra}]}`. `extra` leaks every random per-session secret: captchaUrl, countryVisual,
  chess.fen, hexImage, clockImage, audioUrl, reflex.tokenImage.
- Rule kinds: text (classic password-game rules), captcha, wordle, country, chess, sacrifice, hex, time, audio
  (Morse), reflex (SSE target game).
- Loss vs harmless error: wrong captcha/word guesses just leave the rule `passed:false`; *breaking a rule that
  already passed* => `status:"lost"` and the whole session resets (new sid, empty text). Some bookkeeping rules
  (length prime/self-length) can flip False transiently without loss.

## Hard invariants (assert before every snapshot)
- Grapheme snapshots (ZWJ emoji = 1 grapheme). Server cap 131 graphemes: over that => 400 `{"error":"Invalid text"}`.
- BULK: strip common prefix+suffix of old/new snapshots => max(len(old_mid), len(new_mid)) <= 8, else loss.
  So every edit is a local <=8-char window; to insert X you first *free* chars elsewhere in earlier snapshots.
- "Digit sum == 67" and "uppercase Roman-run product == 35" are checked EVERY snapshot: never do a
  +/- digit or Roman change alone; compensate inside the same window (e.g. `96 -> 7Rg8#`, `1996 -> 1924-07:20`).
- Sacrificed letters (rule 22) must stay absent case-insensitively (choose letters you can scrub, e.g. N/Q).

## Method highlights
- Drive everything with one `requests.Session` + browser headers (cookie auth). RTT ~0.1-0.6 s.
- Captcha: 168x64 PNG, 6 glyphs on a 4px grid; block-grid with '#'/ink>=10, '+' >=4; 7 rows = cap/digit
  (digits, uppercase, ascenders), 5 rows = lowercase. Case-sensitive. GET re-renders the same text.
  Insert into the password right after a digit block and compensate the digit sum in the same snapshot.
- Wordle: `https://www.nytimes.com/svc/wordle/v2/<UTC date>.json` -> solution.
- Country: map `countryVisual.landmarkType` (christ->brazil, colosseum->italy, pyramids->egypt, bigben->uk).
- Chess: `python-chess`, find mate-in-1 (`b.san(m)`); insert SAN with digit compensation.
- Audio (Morse): wav 16k; loud chirp layer (RMS>7000). Burst durations: dot ~0.08-0.12 s, dash ~0.2-0.3 s;
  gaps ~80-110 ms = element, >0.2 s = letter boundary. Watch out for <=20 ms micro-dips inside a chirp sweep
  (merge those). Decoded word is a random 4-letter string, not necessarily an English word.
- Reflex: open SSE `GET /sanity/api/reflex/stream/{sid}` in a background thread, then POST `/reflex/hit`
  every ~40 ms until `{unlocked:true}` (3 hits; misses don't reset). `tokenImage` is a 120x53 PNG whose
  glyphs are 15 px (5-block, lowercase): read the 4 letters (e.g. j p x u).
- Hex swatch: dominant colour of `hexImage` = "#rrggbb". Clock: OCR `clockImage` "HH:MM".

## Endgame state machine (the part that kills runs)
1. `POST /lock {sessionId, chars}` -> `{locked,length,secondsAllowed:105}`, phase `confirming`, text erased.
   **Anti-bot:** calling `/confirm` immediately gives 400 "Suspicious instant submission detected.";
   it is accepted after ~25 s elapsed (seconds == 80). Wait ~20-25 s, then `POST /confirm {password}`.
2. Finale: `POST /finale {sessionId, id, practice:false, action, value}`.
   - `ready` -> `action:"start"` (id=state.id) -> `study {id,ms,path,round,lives}`
   - `study`: **sleep ms+30 ms then `action:"next"`** (the client's own timer). Earlier => 409 "This turn is no
     longer available." (retry quickly); later => "Study window expired." (life lost). ms 5500/5000/4500.
   - `cue {arrow,turn,step,total,ms}`: answer `value=(arrow+turn)%4` seconds-quick (0=↑,1=→,2=↓,3=←;
     turn names Follow / Turn right 90° / Opposite / Turn left 90°), ms 1550/1250/1050.
   - `recall {turns,reverse,count,ms}`: `value=[rot(p,turns) for p in path]`, reversed if reverse
     (round 3, "Last to first"). rot: r,c=divmod(i,3); k1: c*3+(2-r); k2: (2-r)*3+(2-c); k3: (2-c)*3+r.
   - 3 rounds -> `{phase:"won", verification}` -> `POST /claim {sessionId}` -> `{flag}`.
3. Do lock->confirm->finale->claim in ONE script (no multi-step shell gaps). 2 lives; losing both resets the
   whole session (empty text) and the entire 29-rule build must be repeated.
