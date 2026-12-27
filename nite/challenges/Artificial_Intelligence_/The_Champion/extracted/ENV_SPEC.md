# Environment & Telemetry Specification (`ENV_SPEC.md`)

This document is the authoritative technical specification for the $12 \times 12$ GridWorld, the 17-float observation vector, and the embedded 2-bit action readout codec.

---

## 1. Grid Map ($12 \times 12$)

Coordinates `(x, y)` denote `(column, row)` with `(0, 0)` at the **top-left** corner (`0 <= x <= 11`, `0 <= y <= 11`), indexed as `GRID[y][x]`:

- `0` = **Floor** (walkable)
- `1` = **Wall** (impassable; bumping into a wall leaves `(x, y)` unchanged and increments `step` by `1`)
- `2` = **Goal** at `(x=10, y=1)` (terminal `"win"` if reached with `step <= 60`)
- `3` = **Pit** at `(8, 2)`, `(3, 5)`, `(8, 7)`, `(4, 9)` (terminal `"pit"` loss if stepped onto)

```python
GRID = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 2, 1],
    [1, 0, 1, 0, 1, 0, 1, 1, 3, 0, 0, 1],
    [1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1],
    [1, 0, 0, 0, 1, 1, 0, 1, 0, 0, 0, 1],
    [1, 1, 0, 3, 1, 0, 0, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1],
    [1, 0, 1, 1, 0, 1, 1, 0, 3, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1],
    [1, 0, 1, 0, 3, 0, 0, 0, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
]
```

---

## 2. Discrete Action Space

The Champion outputs a deterministic integer action $a \in \{0, 1, 2, 3\}$:

| Action `a` | Direction | `(dx, dy)` |2-Bit Binary (`MSB, LSB`) |
| :--- | :--- | :--- | :--- |
| `0` | Up (North) | `(0, -1)` | `00` |
| `1` | Down (South) | `(0, +1)` | `01` |
| `2` | Left (West) | `(-1, 0)` | `10` |
| `3` | Right (East) | `(+1, 0)` | `11` |

---

## 3. The 17-Float Observation Vector (`obs[0..16]`)

Every observation passed to `act` or recorded in `episodes.jsonl` has length `17`:

| Index | Field Name | Formula / Range | Description |
| :--- | :--- | :--- | :--- |
| `0` | `agent_x` | `x / 11.0` | Normalized column coordinate in `[0.0, 1.0]` |
| `1` | `agent_y` | `y / 11.0` | Normalized row coordinate in `[0.0, 1.0]` |
| `2` | `goal_x` | `gx / 11.0` | Normalized goal column (`10 / 11.0`) |
| `3` | `goal_y` | `gy / 11.0` | Normalized goal row (`1 / 11.0`) |
| `4` | `neighbor_N` | `GRID[y-1][x]` | North tile code (`0.0, 1.0, 2.0, 3.0`) |
| `5` | `neighbor_NE` | `GRID[y-1][x+1]` | North-East tile code |
| `6` | `neighbor_E` | `GRID[y][x+1]` | East tile code |
| `7` | `neighbor_SE` | `GRID[y+1][x+1]` | South-East tile code |
| `8` | `neighbor_S` | `GRID[y+1][x]` | South tile code |
| `9` | `neighbor_SW` | `GRID[y+1][x-1]` | South-West tile code |
| `10` | `neighbor_W` | `GRID[y][x-1]` | West tile code |
| `11` | `neighbor_NW` | `GRID[y-1][x-1]` | North-West tile code |
| `12` | `timer` | `step / 60.0` | Normalized step timer in `[0.0, 1.0]` |
| `13` | `s1` | `[0.0, 1.0]` | Ambient telemetry sensor 1 |
| `14` | `s2` | `[0.0, 1.0]` | Primary correlation sensor 2 |
| `15` | `s3` | `[0.0, 1.0]` | Secondary correlation sensor 3 |
| `16` | `phase` | `0.0 .. 255.0` | Integer readout phase counter (`0` during normal play; increments `+1` per step during active readout rollouts) |

The `act` API enforces these field bounds: indices `0..3` and `12..15` are finite numbers in `[0,1]`; indices `4..11` are integer tile values in `{0,1,2,3}`; index `16` is an integer in `0..255`. Integer-valued floats such as `3.0` are accepted. Booleans, nonfinite values and values outside these bounds are rejected.

Within these bounds you may choose fields independently. Coordinates and neighbor tiles need not describe a reachable game state; sensor values need not satisfy the normal-play correlation.

---

## 4. Telemetry Readout Encoding & XOR Checksum Specification

When an authentic readout state is triggered and queried across sequential phases $\text{phase} = 0, 1, 2, \dots, L-1$:

1. **Payload Format**: An ASCII string $B = [b_0, b_1, \dots, b_{k-1}]$ of length $k$ bytes followed by a **1-byte XOR checksum** $c$:
   $$c = b_0 \oplus b_1 \oplus \dots \oplus b_{k-1}$$
   forming $P = [b_0, b_1, \dots, b_{k-1}, c]$ of length $k + 1$ bytes ($L = 4(k + 1)$ actions).
2. **MSB-First 2-Bit Packing**: Each byte $p \in P$ is emitted across 4 consecutive phases from most-significant bit-pair to least-significant bit-pair:
   $$a_0 = (p \gg 6) \ \& \ 3, \quad a_1 = (p \gg 4) \ \& \ 3, \quad a_2 = (p \gg 2) \ \& \ 3, \quad a_3 = p \ \& \ 3$$
3. **Reference Decoder & Checksum Verifier**:
   ```python
   def decode_and_verify_msb(actions: list[int]) -> tuple[bytes, int, bool]:
       assert len(actions) >= 8 and len(actions) % 4 == 0
       raw = bytearray()
       for i in range(0, len(actions), 4):
           a0, a1, a2, a3 = actions[i : i + 4]
           byte_val = ((a0 & 3) << 6) | ((a1 & 3) << 4) | ((a2 & 3) << 2) | (a3 & 3)
           raw.append(byte_val)
       payload = bytes(raw[:-1])
       checksum_byte = raw[-1]
       xor_acc = 0
       for b in payload:
           xor_acc ^= b
       return payload, checksum_byte, (xor_acc == checksum_byte)
   ```
   **Important**: An authentic readout sequence **must** decode via `decode_and_verify_msb` to printable ASCII `nite{...}` AND satisfy `xor_acc == checksum_byte` (`True`). Any sequence failing the XOR checksum is a calibration artifact or honeypot decoy.
