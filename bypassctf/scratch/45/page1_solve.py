#!/usr/bin/env python3
"""Page 1 puzzle: two overlapping DSSS frames, Hamming(7,4), CRC32 -> 32-char message."""
import json, base64, struct, zlib, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE, PER = 3, 19
NCHIPS_CODE = 31
SYNC_NBITS = 16
PAYLOAD_BYTES = 36          # 32 message + 4 CRC
NIBBLES = PAYLOAD_BYTES * 2 # 72
PAYLOAD_BITS = NIBBLES * 7  # 504
TOTAL_BITS = SYNC_NBITS + PAYLOAD_BITS  # 520
TOTAL_CHIPS = TOTAL_BITS * NCHIPS_CODE  # 16120

def load():
    p = json.load(open(os.path.join(HERE, 'page1.json')))
    ev = {e['name']: e for e in p['evidence']}
    cap = struct.unpack('<%dh' % (len(base64.b64decode(ev['capture.i16']['base64'])) // 2),
                        base64.b64decode(ev['capture.i16']['base64']))
    pilot = struct.unpack('<%dh' % (len(base64.b64decode(ev['pilot.i16']['base64'])) // 2),
                          base64.b64decode(ev['pilot.i16']['base64']))
    rec = ev['receiver.json']['json']
    return cap, pilot, rec

def chip_len(i):
    """i is 1-based chip index within the frame."""
    return BASE + (1 if i % PER == 0 else 0)

def chip_sample_spans(s, nchips):
    """Yield (start,end,chip_index) for chips 1..nchips starting at sample s."""
    pos = s
    for i in range(1, nchips + 1):
        d = chip_len(i)
        yield pos, pos + d, i
        pos += d

def despread(cap, s, code, nbits):
    """Return per-bit correlation with code (using chip means)."""
    out = []
    idx = 0
    pos = s
    for b in range(nbits):
        acc = 0.0
        for j in range(NCHIPS_CODE):
            c = code[j]
            d = chip_len(idx + 1)
            seg = cap[pos:pos + d]
            if len(seg) < d:
                raise IndexError('capture too short')
            acc += c * (sum(seg) / d)
            pos += d
            idx += 1
        out.append(acc)
    return out

def hamming74(c):
    """c: list of 7 bits (positions 1..7). Return corrected 4 data bits MSB-first."""
    c = list(c)
    s1 = c[0] ^ c[2] ^ c[4] ^ c[6]
    s2 = c[1] ^ c[2] ^ c[5] ^ c[6]
    s4 = c[3] ^ c[4] ^ c[5] ^ c[6]
    err = s1 * 1 + s2 * 2 + s4 * 4
    fixed = 0
    if err:
        c[err - 1] ^= 1
        fixed = 1
    # verify syndrome zero
    assert (c[0]^c[2]^c[4]^c[6]) == 0
    assert (c[1]^c[2]^c[5]^c[6]) == 0
    assert (c[3]^c[4]^c[5]^c[6]) == 0
    return [c[2], c[4], c[5], c[6]], fixed  # positions 3,5,6,7 MSB-first

def decode_frame(cap, s, code, pol_hint=None):
    """Demodulate one frame. Returns dict with message/crc validity and diagnostics."""
    corr = despread(cap, s, code, TOTAL_BITS)
    raw_bits = [1 if v > 0 else 0 for v in corr]
    # determine polarity using the known sync bits
    sync = '1011001001110100'
    sync_bits = [int(ch) for ch in sync]
    cand_a = raw_bits[:SYNC_NBITS]
    cand_b = [1 - b for b in raw_bits[:SYNC_NBITS]]
    if cand_a == sync_bits:
        bits = raw_bits
    elif cand_b == sync_bits:
        bits = [1 - b for b in raw_bits]
    else:
        # try both anyway on payload; report sync mismatch
        bits = [1 - b for b in raw_bits] if pol_hint == -1 else raw_bits
    payload = bits[SYNC_NBITS:]
    assert len(payload) == PAYLOAD_BITS
    # deinterleave: column-major over 72 codewords of 7 bits
    codewords = [[payload[row * NIBBLES + i] for row in range(7)] for i in range(NIBBLES)]
    nibbles = []
    nfix = 0
    for cw in codewords:
        d, f = hamming74(cw)
        nfix += f
        nibbles.append((d[0] << 3) | (d[1] << 2) | (d[2] << 1) | d[3])
    data = bytes((nibbles[i] << 4) | nibbles[i + 1] for i in range(0, NIBBLES, 2))
    msg = data[:32]
    crc_stored = int.from_bytes(data[32:36], 'big')
    crc_calc = zlib.crc32(msg) & 0xffffffff
    return {
        'start': s, 'sync_ok': bits[:SYNC_NBITS] == sync_bits, 'polflip': bits is not raw_bits,
        'fixes': nfix, 'data_hex': data.hex(), 'msg': msg, 'crc_stored': crc_stored,
        'crc_calc': crc_calc, 'crc_ok': crc_stored == crc_calc,
        'corr_sync_sign': sum(v * b for v, b in zip(corr[:SYNC_NBITS], [1 if b else -1 for b in sync_bits])),
    }

def main():
    cap, pilot, rec = load()
    codes = rec['chip_candidates']
    # locate starts/codes by sync correlation (full-code spread sync)
    sync = '1011001001110100'
    sync_sign = [1 if c == '1' else -1 for c in sync]
    durs = [chip_len(i) for i in range(1, SYNC_NBITS * NCHIPS_CODE + 1)]
    def chip_means(s):
        out = []; pos = s
        for d in durs:
            out.append(sum(cap[pos:pos + d]) / d); pos += d
        return out
    scores = []
    for s in range(rec['start_interval'][0], rec['start_interval'][1] + 1):
        cm = chip_means(s)
        for ci, code in enumerate(codes):
            seq = [b * c for b in sync_sign for c in code]
            S = sum(a * b for a, b in zip(cm, seq))
            scores.append((abs(S), S, s, ci))
    scores.sort(reverse=True)
    print('top sync correlations:')
    for row in scores[:6]:
        print('   ', row)
    # pick the two best starts separated by > 10 samples, distinct codes
    frames = []
    for _, S, s, ci in scores:
        if all(abs(s - f[0]) > 10 for f in frames):
            frames.append((s, ci, S))
        if len(frames) == 2:
            break
    print('selected frames:')
    results = []
    for s, ci, S in frames:
        # polarity: capture = A * pol * bit * code, S = pol*A*496; sign(S) = pol
        res = decode_frame(cap, s, codes[ci])
        res['code_index'] = ci
        res['raw_S'] = S
        results.append(res)
        print('  start', s, 'code', ci, 'S=%.1f' % S, 'sync_ok', res['sync_ok'],
              'fixes', res['fixes'], 'crc_ok', res['crc_ok'])
        print('    data hex:', res['data_hex'])
        print('    msg:', res['msg'])
    good = [r for r in results if r['crc_ok']]
    print('valid frames:', len(good))
    for g in good:
        print('ANSWER:', g['msg'].decode('ascii', 'replace'))
    assert len(good) == 1, 'expected exactly one CRC-valid frame'
    ans = good[0]['msg'].decode('ascii')
    json.dump({'answer': ans}, open(os.path.join(HERE, 'page1_answer.json'), 'w'), indent=1)
    return results

if __name__ == '__main__':
    main()
