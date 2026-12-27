# Dead Air II (bypassctf #4, Misc 250) — SOLVED

**FLAG (verified via CTFd):** `BYPASS_CTF{l00k_f0r_th3_l1ght_063cba90347ad0a325de86bf2527a8df5256338455c4c4b2}`

## Run summary
- Run id 707AA5C98B, route East, stage 8, 9/9 live rounds, noise 0, wrong 11 (failed live attempts only), charge 1/6.
- API: https://16.178.198.97:8444, cookie `__Host-play-dead-air=...`, POST JSON /api/{open,launch,move,scope}.
- **Use a keep-alive requests.Session: RTT 400-800ms -> 140ms** (TLS handshake per request was the bulk of latency).
- Recovery after 401: none needed (cookie valid 24h).

## Chain of 8 restore stages
stage counts restored files; victory at stage==8 (s.flag in state).

### 0 Power (k=0) — "The five lamps"
- Deducing 6 switch jobs from 3 example strips (5 lamps, ring, mod 7), unique assignment:
  A=03 self+mirror, B=05 next, C=06 self²+1, D=02 self+2next, E=01 prev, F=04 self+prev.
  Ops: (x,y) offsets on 5-vector ring mod 7.
- Row outputs: 13556/ABECDF→16140; 52411/AFDEBC→53525; 61323/AFEBDC→15252. Concatenate → **161405352515252**.

### 1 Dispatch (k=1) — "The missing patrol"
- Order 8 callers A–H from 16 truth/inverted statements; replay arrival positions 1,7,8 are liars.
- Noon = 12:00, compare |t-12:00| strictly (slot4=11:30 and slot5=12:30 tie).
- Unique: **BFGDHCEA** (callers at pos 1,7,8 = B,E,A are the replay voices).

### 2 Radio (k=2) — "Borrowed voices"
- 15 pulses, one per Power digit; roster loops BFGDHCEA from first caller B.
- Replay voices' tapes reversed ("play stolen reel backwards"); for each pulse:
  head = (power_digit + drift) mod 7, drift = pulse_index (bench log 0,2,5 at pulses 1,3,6 → 1/pulse);
  mark = tape[head].
- Answer **232621163354331**. Validated via /api/probe pulse 1 → "2", pulse 6 → "1".
- Note: Repeater/Antenna live rounds are NOT what this is — different thing.

### 3 Floor plan (k=3) — "Two runners"
- 6x6 map; Mira B1, Dev A6, dial E, bars closed, echo N (mirror axis → reflect E/W).
- Dev move = reflect E/W then rotate clockwise by dial; on ENTRY (only when moving onto):
  + toggles bars, * advances dial. Walls/#/closed-bars stop only that walker; sharing/trading cells invalid.
- BFS (entry-only effects): East goal needs ≥19 cmds. Submitted East route (19, damage-free):
  **NNNEWNSNNEEEWWSEWEE** → route=East (persistent).
- Route stamp: EAST = normal plates, clockwise film, add both pads.

### 4 Console (k=4) — "The relay rack"
- 9 tetromino plates (4 cells) with fixed screws on 6x6 rack; rotate quarter turns to tile exactly.
- Unique tiling (row-major A1..F6): **FDDDBAFDGGBAFHGGBAFHHEBACHEEEICCCIII**.
  Grid:
  FDDDBA / FDGGBA / FHGGBA / FHHEBA / CHEEEI / CCCIII

### 5 Memory (k=5) — "The spliced film"
- 15 beads (ABCDEFGHJKLMNPQ) circle, socket 1 = H, sockets clockwise; tape direction = clockwise (East).
- Each row: live caller From→To stride s ⇒ pos(To)=pos(From)+s; replay voices B,E,A swap endpoints.
- Socket order clockwise from socket 1: **HCNBFPJMGQKAELD**.

### 6 Isolation (k=6) — "The wrong wires"
- 25 meter equations: meter = count_hot(group) + padI + padII (mod 36, wrap after 35); East = add both pads.
- Pads read 1-based from recovered codes (Memory bead→padvalue A=10..., Radio digit, Console letter→padvalue).
- Exactly 5 HOT among A–Y; unique solution **FJPSY**.

### 7 Shut down (k=7) — 9 live rounds then the cutoff
- After stage 7, app 7 runs 9 rounds: Repeater ×3 (rounds 0-2), Crossing ×3 (3-5), Antenna ×3 (6-8).
- Each round via /api/move {action:track, app:7, rev} → then /api/scope {x,y,down,rev} loop.
  rev comes from the track response state (increment before scope). Frames PNG 400x230, x-frame-remaining ms.
- All live rounds are symmetric-step (one sim step per scope request) for Repeater/Antenna; Crossing gaps are
  real-time sinusoids. Failed round → wrong++, round unchanged, retry allowed.

#### Repeater (rounds 0-2): live_player.py
- Frame: top trace yellow (234,187,99) 1579px = WAVE (hold), flat (98,117,103) 1200px = release.
- Green (153,243,202) highlighted light = marked light (visible ~first 12 frames). Then follows its track:
  identify nearest white star (249,235,203) to velocity prediction; send pointer = target + velocity (1-step ahead).
- Thresholds: lock% ≥ 62/66/70 and match% ≥ 48/53/58. Got 97/84/97 — passed all 3.

#### Crossing (rounds 3-5): crossing_player.py
- Player (white dot, r≈5.5) moves at ~93 px/s TOWARD the pointer while down=True; down=False stops.
- 5-7 vertical pole columns; gap height 64-78px; gap center sinusoid in wall-clock time (T≈4.6-6.8s).
  Caps are 13px wide (x0..x1 with x0=cap left edge).
- Successful strategy: wait 5.5s to fit per-column sinusoids (grid search T, LSQ A sin + B cos + C);
  stage 16px left of each column at the oscillation extremum nearest current y; wait until gap center is
  near player y now AND 0.30s later; then cross (pointer at x1+16, y=predicted center).
- Rounds 3/4/5 passed (round 5 with 0 dmg after fixing state machine; note round 5 had 7 columns).
- Pitfall: a "ring" detector that matched the lit status bars caused an orbital bug; in Crossing the
  yellow caps/arrows corrupt naive gap run lengths — filter runs or use narrower color tolerance.

#### Antenna (rounds 6-8): antenna_player.py
- Cross (white 249,235,203) at screen center (200,115); ring (yellow 234,187,99 circle, r≈24, 49x49 bbox);
  5 status bars at top (dim sum≈230, lit sum≈598); bar fills (~+45/frame) while cross stays inside ring
  (ring vanishes during fill); leaving resets the bar.
- Physics: while down=True, displacement per step = k * M * o, o = pointer − (200,115), clamped |o|≤~110,
  k≈0.24; per-axis clamp to playfield (y 24..221.5). M is one of the 8 dihedral transforms AND CAN CHANGE
  AFTER EACH LOCK (round 8 flipped 180°, then rotated repeatedly).
- Calibrate with two 1-frame pushes (offset +60,0 and 0,-50) → recover M,k.
- **Online estimator**: each frame compare observed displacement to all 8 D4 predictions (with bounds clamp),
  adopt best if err ≤ 4px. Round 8 detected 4 mapping changes (n=23,42,63,90) and passed 5/5 stations.
- Rounds 6,7,8 passed (stations 5 each).

#### Final cutoff (Shut down submit, entry "15 rack letters · A–I")
Rebuild with EAST route:
- beads order [H,C,N,B,F,P,J,M,G,Q,K,A,E,L,D]; roster BFGDHCEA cycles; replay voices B,E,A.
- dir starts +1 (forward); at each beat if caller ∈ {B,E,A} → dir = -dir BEFORE hop (persists).
- hop = radio_digit+1; cur = (cur + dir*hop) mod 15; bead = beads[cur].
- line = (padval(bead) + (beat-1)) mod 25 → A..Y (padval: digit=value, A=10..Z=35).
- heat = HOT iff line ∈ {F,J,P,S,Y} (Isolation set).
- socket = cur+1; rack = ((socket-1 ± hop) mod 36)+1, + for HOT, − for COLD.
- rack letter = Console rack string[rack-1].
- Beats 1–2 came in the app as examples: (B,3,E,O,COLD,10), (F,4,G,R,COLD,5) — model reproduced them exactly.
- Probes of beats 7, 8, 15 (2 cells): "E/2/K/B/COLD/9", "A/7/B/S/HOT/11", "E/2/L/K/COLD/12" — all matched.
- 15 rack letters = **GBDHHFGBADCDDBA** → result "won", s.flag revealed.

## API notes
- POST /api/move body: {app, action:'submit'|'probe', value, rev}; action:'track' uses {action:'track',app:7,rev,value:''}.
- /api/scope body {x,y,down,rev}, Accept: image/png, application/json. rev = state.rev from the track response.
- Wrong submit: result 'miss' → noise+1 (only until Isolation restored) + wait cooldown. Failed live round: wrong++.
- Probe: result 'probe', appends [file, input, reading] to state.history; costs 1 charge (6 total).

## Files (scratch/4/)
- solve.py — API helper / state dumps (state_latest.json)
- live_player.py — Repeater rounds
- crossing_player.py — Crossing rounds
- antenna_player.py — Antenna rounds (online mapping estimation)
- NOTES.md — this file; frames_* — captures; antenna_log.json/crossing_log.json — run logs
