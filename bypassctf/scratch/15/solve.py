#!/usr/bin/env python3
"""Nocturne Relay (BYPASS CTF 2026-27, Steganography, challenge 15) — full solver.

Pipeline
--------
1. RIFF carve: hidden chunks `nrly` (NR2 protocol spec), `nIDX` (archive index),
   `nARC` (61-entry SHAKE256-chained ciphertext archive).
2. Audio layer: the real DTMF transmission is the side channel (L-R)/2 (the mid
   channel carries a decoy/jammer DTMF stream).  Clock stretch 41/40 -> symbol
   lengths 615/492 samples; the 16-symbol pilot burst defines the tone-pair to
   nibble mapping; packets are `DABCA1` + 3 hex length digits + column-major
   Hamming(7,4)-coded payload; packet CRC32 verifies each frame; duplicate index
   copies are disambiguated by the shared stream CRC32; zlib inflate gives the
   initial `previous` string (the recovered dispatch).
3. Archive layer: 61 `u32le`-length-prefixed ciphertexts, each decrypted with
   SHAKE256("NR" || u32be(seq) || previous_utf8) XOR + zlib inflate, yielding
   `NRC4` + two puzzle records.  The canonical answers joined by LF unlock the
   next entry; entry 61 is the terminal UTF-8 flag.

The 74 NR2 puzzle-family solvers come from the shared BypassCTF reference suite
`scratch/refs/mik/bypass-ctf-2026/steganography/dead-air-hymn/solve/dah_solver.py`
(same author/protocol family), with two additional families implemented in this
challenge's adapted copy `solver_chain.py`: Affine Transport, Differential Stream.
"""
import os
import sys
import struct
import zlib
import json
import itertools
import importlib.util

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WAV_DEFAULT = "/home/thinh/ctf/bypassctf/artifacts/15/Nocturne_Relay.wav"
CHAIN_SOLVER = os.path.join(HERE, "solver_chain.py")

# ---------------------------------------------------------------------------
# RIFF
# ---------------------------------------------------------------------------

def riff_chunks(raw):
    assert raw[:4] == b"RIFF" and raw[8:12] == b"WAVE"
    chunks = {}
    pos = 12
    while pos + 8 <= len(raw):
        cid = raw[pos:pos + 4].decode("ascii", "replace")
        csz = struct.unpack("<I", raw[pos + 4:pos + 8])[0]
        chunks[cid] = raw[pos + 8:pos + 8 + csz]
        pos += 8 + csz + (csz & 1)
    return chunks


# ---------------------------------------------------------------------------
# NR2 side-channel DTMF decoder
# ---------------------------------------------------------------------------

SR = 8000
LOW = [697, 770, 852, 941]
HIGH = [1209, 1336, 1477, 1633]
STRETCH = 41.0 / 40.0  # pilot measures 16 x 615 instead of 16 x 600
FREQS = np.array(LOW + HIGH) * (8000.0 / 8200.0)  # 1/STRETCH
D_LONG, D_SHORT = 615, 492
PAIR_PERIOD = D_LONG + D_SHORT


def tone_class(sig, center, half=240):
    """Classify a DTMF symbol at `center` -> row*4+col in 0..15 (raw keypad grid)."""
    a = max(0, center - half)
    b = min(len(sig), center + half)
    seg = sig[a:b]
    nfft = 65536
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), nfft))
    fr = np.fft.rfftfreq(nfft, 1.0 / SR)
    ml = (fr > 550) & (fr < 1050)
    mh = (fr > 1050) & (fr < 1800)
    fl = fr[np.argmax(sp * ml)]
    fh = fr[np.argmax(sp * mh)]
    li = int(np.argmin(np.abs(FREQS[:4] - fl)))
    hi = int(np.argmin(np.abs(FREQS[4:] - fh)))
    return li * 4 + hi


def detect_gaps(sig):
    """Return zero-valued gap intervals [start, end) in the side channel."""
    win, hop = 64, 16
    sw = np.lib.stride_tricks.sliding_window_view(sig, win)[::hop]
    rms = np.sqrt(np.mean(sw ** 2, axis=1))
    quiet = rms < 500.0  # gaps are exactly zero in the side channel
    gaps = []
    i = 0
    while i < len(quiet):
        if quiet[i]:
            k = i
            while k < len(quiet) and quiet[k]:
                k += 1
            s, e = i * hop, (k - 1) * hop + win
            if e - s >= 64:
                gaps.append((s, e))
            i = k
        else:
            i += 1
    return gaps


def fit_pilot(sig, burst_start, burst_len):
    """Fit the 16 x 615-sample pilot grid and return the tone-pair sequence."""
    n = int(round(burst_len / D_LONG))
    assert n == 16, f"pilot length {burst_len} -> {n} symbols, expected 16"
    best = None
    for b0 in range(burst_start - 60, burst_start + 61):
        score = 0.0
        for k in range(16):
            c = b0 + k * D_LONG + D_LONG // 2
            if c - 60 < 0 or c + 60 >= len(sig):
                score -= 10
                continue
            seg = sig[c - 60:c + 60]
            nfft = 4096
            sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), nfft))
            fr = np.fft.rfftfreq(nfft, 1.0 / SR)
            ml = (fr > 550) & (fr < 1050)
            mh = (fr > 1050) & (fr < 1800)
            score += ((sp * ml).max() + (sp * mh).max()) / (sp.sum() + 1e-9)
        if best is None or score > best[0]:
            best = (score, b0)
    b0 = best[1]
    return [tone_class(sig, b0 + k * D_LONG + D_LONG // 2) for k in range(16)], b0


def fit_symbol_grid(sig, burst_start, burst_len):
    """Choose (start_long, nsym, b0) for an alternating 615/492 data burst."""
    cands = []
    for n in (97, 58):
        for start_long in (True, False):
            total = (n // 2) * PAIR_PERIOD
            if n % 2:
                total += D_LONG if start_long else D_SHORT
            cands.append((abs(total - burst_len), n, start_long))
    cands.sort()
    _, n, start_long = cands[0]

    def center(b0, k):
        if start_long:
            return b0 + (k // 2) * PAIR_PERIOD + (D_LONG // 2 if k % 2 == 0 else D_LONG + D_SHORT // 2)
        return b0 + (k // 2) * PAIR_PERIOD + (D_SHORT // 2 if k % 2 == 0 else D_SHORT + D_LONG // 2)

    best = None
    for b0 in range(burst_start - 40, burst_start + 41):
        score = 0.0
        for k in range(n):
            c = center(b0, k)
            if c - 100 < 0 or c + 100 >= len(sig):
                score -= 5
                continue
            seg = sig[c - 100:c + 100]
            nfft = 8192
            sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), nfft))
            fr = np.fft.rfftfreq(nfft, 1.0 / SR)
            ml = (fr > 550) & (fr < 1050)
            mh = (fr > 1050) & (fr < 1800)
            score += ((sp * ml).max() + (sp * mh).max()) / (sp.sum() + 1e-9)
        if best is None or score > best[0]:
            best = (score, b0)
    return best[1], n, start_long


def hamming74_decode(cw):
    """Hamming(7,4): parity at positions 0,1,3; data at 2,4,5,6 (MSB first)."""
    b = list(cw)
    syn = (b[0] ^ b[2] ^ b[4] ^ b[6]) + 2 * (b[1] ^ b[2] ^ b[5] ^ b[6]) + 4 * (b[3] ^ b[4] ^ b[5] ^ b[6])
    if syn:
        b[syn - 1] ^= 1
    return (b[2] << 3) | (b[4] << 2) | (b[5] << 1) | b[6]


def decode_payload_column_major(vals, nbytes):
    """Column-major deinterleave + Hamming(7,4) decode -> packet bytes."""
    bits = []
    for v in vals:
        for sh in (3, 2, 1, 0):
            bits.append((v >> sh) & 1)
    nnib = 2 * nbytes
    bits = bits[:7 * nnib]
    cols = [bits[c * nnib:(c + 1) * nnib] for c in range(7)]
    nibs = [hamming74_decode([cols[c][i] for c in range(7)]) for i in range(nnib)]
    return bytes((nibs[i] << 4) | nibs[i + 1] for i in range(0, nnib, 2))


def decode_audio_dispatch(wav_path):
    raw = open(wav_path, "rb").read()
    chunks = riff_chunks(raw)
    pcm = np.frombuffer(chunks["data"], dtype="<i2").reshape(-1, 2).astype(np.float64)
    sig = (pcm[:, 0] - pcm[:, 1]) / 2.0  # differential side channel = real DTMF source

    gaps = detect_gaps(sig)
    # bursts are the signal runs between gaps
    bursts = []
    for i in range(len(gaps) - 1):
        s, e = gaps[i][1], gaps[i + 1][0]
        if e - s > 500:
            bursts.append((s, e))
    assert len(bursts) == 9, f"expected pilot + 8 data bursts, got {len(bursts)}"

    # --- pilot maps raw tone pairs to hex nibbles 0..F ---
    pilot_raw, pilot_b0 = fit_pilot(sig, *bursts[0])
    assert len(set(pilot_raw)) == 16, "pilot tone pairs are not all distinct"
    raw_to_val = {r: v for v, r in enumerate(pilot_raw)}
    print(f"[audio] pilot grid b0={pilot_b0}, raw pairs={''.join('%X' % r for r in pilot_raw)}")

    packets = []
    for bi, (bs, be) in enumerate(bursts[1:], 1):
        span = be - bs
        b0, n, start_long = fit_symbol_grid(sig, bs, span)
        vals = []
        for k in range(n):
            if start_long:
                c = b0 + (k // 2) * PAIR_PERIOD + (D_LONG // 2 if k % 2 == 0 else D_LONG + D_SHORT // 2)
            else:
                c = b0 + (k // 2) * PAIR_PERIOD + (D_SHORT // 2 if k % 2 == 0 else D_SHORT + D_LONG // 2)
            vals.append(raw_to_val[tone_class(sig, c)])
        head = "".join("%X" % v for v in vals[:6])
        assert head == "DABCA1", f"burst {bi}: bad sync {head}"
        nbytes = int("".join("%X" % v for v in vals[6:9]), 16)
        payload = vals[9:]
        bs_bytes = decode_payload_column_major(payload, nbytes)
        magic, idx, total = bs_bytes[:2], bs_bytes[2], bs_bytes[3]
        stream_crc = struct.unpack(">I", bs_bytes[4:8])[0]
        dlen = bs_bytes[8]
        data = bs_bytes[9:9 + dlen]
        crc = struct.unpack(">I", bs_bytes[9 + dlen:13 + dlen])[0]
        calc = zlib.crc32(bs_bytes[:-4]) & 0xFFFFFFFF
        assert magic == b"NR" and crc == calc, (magic, hex(crc), hex(calc))
        print(f"[audio] burst {bi}: idx={idx}/{total} len={dlen} stream_crc={stream_crc:08x} crc OK")
        packets.append(dict(idx=idx, total=total, stream_crc=stream_crc, data=data))

    total = packets[0]["total"]
    stream_crc = packets[0]["stream_crc"]
    by_idx = {}
    for p in packets:
        by_idx.setdefault(p["idx"], []).append(p)
    for combo in itertools.product(*[by_idx[i] for i in range(total)]):
        stream = b"".join(p["data"] for p in combo)
        if (zlib.crc32(stream) & 0xFFFFFFFF) == stream_crc:
            dispatch = zlib.decompress(stream).decode("utf-8")
            print(f"[audio] stream_crc match -> {dispatch}")
            return dispatch, chunks
    raise RuntimeError("no packet combination matched stream_crc")


# ---------------------------------------------------------------------------
# NR2 nARC chain (delegates puzzle families to solver_chain.py)
# ---------------------------------------------------------------------------

def load_chain_module():
    spec = importlib.util.spec_from_file_location("solver_chain", CHAIN_SOLVER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def solve_chain(wav_path, dispatch):
    mod = load_chain_module()
    mod.WAV_PATH = wav_path          # solver_chain.load_entries reads the nARC chunk
    mod.DOMAIN = b"NR"
    mod.SCRATCH = os.path.join(HERE, "chain")
    os.makedirs(mod.SCRATCH, exist_ok=True)
    entries = mod.load_entries()
    print(f"[chain] {len(entries)} entries")
    prev = dispatch
    for seq in range(1, len(entries) + 1):
        pt = mod.decrypt_raw(entries, seq, prev)
        if seq == len(entries):
            return pt.decode("utf-8")
        recs = mod.parse_records(pt)
        answers = []
        for r in recs:
            name = r["record"]
            if name not in mod.SOLVERS:
                raise SystemExit(f"missing solver for {name!r} at level {seq}")
            answers.append(mod.SOLVERS[name](r))
        prev = "\n".join(answers)
        # Verify immediately by decrypting the next entry (raises on wrong answers).
        mod.decrypt_raw(entries, seq + 1, prev)
        if seq % 10 == 0 or seq == 1:
            print(f"[chain] level {seq:2d}/{len(entries)-1} solved & verified")
    raise RuntimeError("no terminal entry")


def main():
    wav_path = sys.argv[1] if len(sys.argv) > 1 else WAV_DEFAULT
    dispatch, _chunks = decode_audio_dispatch(wav_path)
    flag = solve_chain(wav_path, dispatch)
    print("TERMINAL:", flag)
    return flag


if __name__ == "__main__":
    main()
