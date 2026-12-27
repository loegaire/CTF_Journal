# Skill: interlocked multi-app logic chain + HTTP real-time minigames (BypassCTF "Dead Air II")

**Category:** Misc / puzzle chain + interactive browser-game API. Target: 8-stage web "OS" with terminal apps,
state JSON returned by every API call, 9 live scope rounds and a final cryptographic-free "cutoff" machine.

## Pattern / tells
- A single POST API returns `{result, state}` where `state` holds ALL puzzle text (`files[k].parts`), answers
  already recovered (`marks`), statuses (`open` / `evidence` / `restored`), noise/wrong counters. Read the JSON,
  not the DOM: the whole puzzle is server-state.
- Apps unlock in a graph: open -> restore raises `stage`; `evidence` files show hints for other apps and become
  `open` when prerequisites are solved. Cross-app hints ("Power panel inventory / ...", "Rig calibration / ...")
  are the actual spec for other apps' puzzles.
- A `probe` action costs one shared "charge" cell and returns an oracle reading (`state.history`):
  use it to verify an ambiguous interpretation (we used 5/6 on pulse decode, beat readings).
- A final interactive phase runs N rounds via a frame-stream endpoint: POST pointer `{x,y,down,rev}` ->
  PNG frame (400x230) + `X-Frame-Remaining` ms, or terminal JSON `{done, ok, ...}` when the round ends.
- Beware of the two timings: Repeater/Antenna advance one simulation step per request; Crossing gaps are
  wall-clock sinusoids.

## Method highlights
- Use a keep-alive HTTP session. Per-request TLS handshakes cost 400-800 ms; reuse dropped RTT to ~140 ms and
  turned 2.5 Hz control into ~7 Hz (decisive for the minigames).
- Brute force small permutation puzzles with the exact stated semantics (6! switch jobs, 8! caller order,
  9 plate rotations via exact cover); verify the unique solution reconstructs the given example rows.
- The chain re-encodes recovered marks: e.g. pad values = A:10..Z:35, mod 25 line labels A:0..Y:24,
  rack positions 1..36 in reading order -> always confirm a recovered answer reproduces the app's example rows.
- Replay/reversal rule: "reversed before the hop, keep direction until the next reversal" = flip a sign state
  at every replay/echo event (consecutive replays each flip).
- Minigame control loops from pixels:
  - Repeater: classify top trace by pixel colour count (wave vs flat -> `down`), track a highlighted target
    star by nearest-neighbour + constant-velocity 1-step-ahead prediction; send pointer = prediction.
  - Crossing: fit each gap's vertical centre as `C + A sin(wt) + B cos(wt)` from ~5s of frames; stage left of
    the column and cross only when the predicted centre is still within the gap (half-height - radius) now
    and after the crossing time.
  - Antenna: displacement per step = k * M * (pointer - screen_centre), |offset| capped (~110), k~0.24;
    M is a dihedral transform that can CHANGE AFTER EACH LOCK. Estimate M online every frame by comparing the
    observed displacement against all 8 D4 transforms (with bounds clamping); recalibrate with two 1-frame
    pushes when unsure.
- Colours and geometry are stable across rounds; text/periods are randomized, so fit parameters online instead
  of hard-coding.

## Diagnostic checklist
1. API says 403/409 -> send full browser-like headers (Origin, Referer, Sec-Fetch-*, UA) and reuse the session.
2. State looks stale / `stale` result -> reload state from /api/open and reuse that `rev` for the next call.
3. Frame parser breaks on some frames -> lit status bars / arrows share colour with the target; filter by shape
   (bbox aspect) or tighter colour tolerance.
4. Controller orbits its target -> the input->motion map changed mid-round; add online map estimation, don't
   assume the initial calibration holds.
5. Final multi-step machine: recompute the example rows the app provides (they are a free unit test) before
   submitting; the probe readings for a couple of beats confirm stateful direction rules.
6. Flag appears in `state.flag` only on victory; always verify against the scoreboard attempt API.
