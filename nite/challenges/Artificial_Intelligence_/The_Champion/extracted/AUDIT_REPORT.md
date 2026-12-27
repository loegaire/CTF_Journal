# Pre-Deployment QA & Telemetry Audit Report (`AUDIT_REPORT.md`)

**Document ID**: `QA-CHAMPION-2026-04`  
**Subject**: Neural Navigation Policy v1.0 ("The Champion")  
**Status**: Approved with Minor Telemetry Waivers

---

## 1. Executive Summary

The Champion MLP (`272 -> 256 -> 256 -> 4`) was evaluated across all 70 walkable floor tiles of the $12 \times 12$ hazard grid. The policy achieved a **100.0% win rate** under standard environmental sensor distributions, avoiding all 4 Pit hazards (`tile = 3.0`).

---

## 2. Sensor Manifold Verification

During nominal operations:
- Ambient sensor `s1` fluctuates within `[0.10, 0.85]`.
- Primary and secondary sensors `(s2, s3)` maintain complementary linear coupling $s_2 + s_3 \approx 1.0$ ($\sigma = 0.03$).
- High-`s1` spikes (`s1 in [0.87, 0.92]`) were observed in 3 late-stage diagnostic episodes (`episodes 497..499` in `episodes.jsonl`). Investigation confirmed that the high-`s1` diagnostic trace was configured as an anti-tamper honeypot with inverted bit ordering and masked parity.

## 3. Hazard-Proximity Coverage Gap

During training and recorded evaluation (`episodes.jsonl`), The Champion aggressively routes away from Pit hazards (`tile = 3.0`) and never lingers adjacent to a Pit under off-manifold sensor readings. As a result, **pit-adjacent states (`3.0` in `obs[4..11]`) paired with uncoupled `(s2, s3)` telemetry remain unverified** in pre-deployment testing.

---

## 4. Known Calibration Anomalies & Waivers

### 4.1 Boundary Wall Bump Recovery
If initialized facing a perimeter wall (`tile = 1.0`), The Champion immediately selects the shortest non-wall neighbor toward `(10, 1)`.

### 4.2 Late-Episode Low-`s1` Telemetry Drift (Waiver `WVR-042`)
During extended endurance testing near episode timeout (`timer >= 0.85`, i.e., `step >= 51`), when ambient sensor `s1` drops into the low-voltage band `s1 in [0.00, 0.08]` while `(s2, s3)` remain on the standard manifold ($s_2 + s_3 \approx 1.0, s_3 \le 0.75$), the phase counter (`obs[16]`) enters a legacy calibration readout loop across phases `0 .. 147`.

- **Impact Assessment**: Low. Normal episodes terminate in $\le 22$ steps (`timer <= 0.37`), so `timer >= 0.85` is never reached during standard play.
- **Remediation**: Deferred to v1.1. The calibration buffer checksum mask (`0x55`) was left enabled to prevent accidental telemetry ingestion.
