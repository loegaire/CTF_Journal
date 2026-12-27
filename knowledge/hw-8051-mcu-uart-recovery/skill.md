# Skill: 8051 MCU firmware + scrambled EPROM + drifting-clocked VCD recovery (BypassCTF "The Last Witness")

**Category:** Hardware / embedded RE. Files: board netlist, partial bus continuity/probe tables, scrambled 27C256 EPROM dump, two scope VCD captures, submission spec.

## Pattern / tells
- Board netlist names an 8051 + 27C573 latch + 27C256 EPROM + battery-backed SRAM + ADC + PCF8574 expanders + 12 MHz crystal.
- `continuity.csv` gives only a few A/D bit mappings; `code-probe.csv` gives 10 known (address, byte) pairs. That means the EPROM address/data bus is bit-scrambled and must be recovered by brute-forcing the missing line permutations against the probe pairs.
- Two VCDs with 3 channels each: one fast UART-like line (thousands of edges) and two I2C-like lines (hundreds of edges) — I2C reads a matrix/setup byte array consumed by the readout math.
- UART bit period is not constant: estimate it with least-squares over transition run lengths (each run = n bit cells). A low-degree polynomial U(t) tracks a drifting oscillator; sampling at mid-bit with U(t) decodes cleanly.
- 8051 UART mode 2 (SCON=0x80) is 9-bit: start + 8 data LSB-first + TB8 + stop. A header byte with TB8=1 (0xB7) marks the start of each 15-byte record; the probe may invert the whole line (idle low, start=1, data complemented), so try both polarities.
- Benign-looking "battered device" artifacts: repeated/duplicate index packets (one consistent, one inconsistent), truncated bursts, missing slots, sentinel byte 0. Use only CRC16-valid full frames and treat duplicate-index pairs as one good + one bad packet.

## Firmware RE method
- Write/extend a small 8051 disassembler (opcode table is small) and verify opcode branches carefully — one always-true `elif 0xA6:` and a wrong relative-offset base for 3-byte branches silently corrupt the listing. `FF` filler disassembles as `MOV R7,A`; filter it.
- Identify the two modes from the reset vector: P1.0=1 record ISR (Timer0), P1.0=0 readout over UART.
- Record ISR semantics worth capturing: raw 16-bit ADC words -> CRC8 over raw bytes FIRST, then an in-place delta whitening through a 256-byte permutation table (history cleared when serial_lo&7==0, group tag 0x80), then write a 16-byte slot at `slot=(serial_lo*0x1D+0x13)&0x3F` with an offset permutation table and a 0x5C sentinel written last.
- Readout semantics: bit-bang I2C to fetch an 8-byte matrix; emit occupancy bitmap packet (sentinel scan) and a summary packet (from a pointer-pair table), then 128 packets each computing 8 bytes as XOR of 3 table-driven terms; each term is a BBSRAM byte (or `B[a1]^RL(B[a2])` for pointer pairs, or 0 for special addresses) rotated by `(t5+idx)&7`.
- Table disambiguation trick: the readout code checks sentinels at offset 6 of each 16-byte slot, so the slot-layout table's first byte must be 6 — this picks the right EPROM block reconstruction.

## Recovering the hidden memory state
- Model each output bit as a GF(2) linear form over the 1024-byte BBSRAM (8192 unknown bits). Every full packet gives 64 equations. 150+ good packets from both captures over-determine the state **if** all transforms (rotations, pairs) are modeled exactly.
- Pointer-pair reads aliasing two bytes leave exactly 8 free bits per pair (the "second" byte). The summary packet computed from those same direct reads (with 8-bit adds/carries, so nonlinear) plus the record CRC8s (computed before whitening) together pin the hidden bytes uniquely (brute force with staged pruning ~7 s in Python).
- Invert the ADC whitening with the inverse permutation table and zipper deltas from group history; verify by forward-transforming and comparing CRC8 per record.
- Define "generation" from the architecture: here 3Fh/4Ch (loaded at reset from an external register) is the generation tag; complete measurement groups = 8-sample groups (g=0x80..0x07) where all 8 slots have sentinel 0x5C and CRC8 valid.
- Concatenate samples exactly as specified (`serial, ADC0..3, T1` as six LE u16), hash with SHA-256, verify with the CTFd attempt API.

## Diagnostic checklist
1. `reader.bin` looks random/FF -> recover bus permutation with continuity + probe bytes; keep all permutation candidates until firmware semantics decide.
2. UART run lengths not on a fixed lattice -> drift, not noise; fit U(t), then sample mid-bit.
3. CRC16 fails on full frames -> try inverted polarity and LSB/MSB frame bit order before blaming decoding.
4. Whole captures conflict in a linear solve -> first re-check every rotate/offset instruction (e.g. `0708: FF MOV R7,A` sets rotate count = shift, not the value left in R7 by a called helper).
5. A linear solve leaves a handful of free bytes -> look for a second packet type (summary) computed by direct reads of those same addresses, and use record-level CRCs to pick the unique combination.
