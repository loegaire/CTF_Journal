#!/usr/bin/env python3
"""Page 3: dual-tone terminal. Training -> codebook (nominal Hz), then decode alternating-duration recording."""
import json, os, wave, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CLOCK = 624.0 / 640.0  # 0.975: actual_freq = nominal / CLOCK, actual_dur = nominal_dur * CLOCK

def loadwav(p):
    w = wave.open(p, 'rb'); n = w.getnframes(); sr = w.getframerate()
    x = np.frombuffer(w.readframes(n), dtype='<i2').astype(float); w.close()
    return x, sr

def load_card():
    p = json.load(open(os.path.join(HERE, 'page3.json')))
    ev = {e['name']: e for e in p['evidence']}
    return ev['terminal-card.json']['json']

def tone_magnitudes(seg, sr, nominal_cands):
    """Magnitude of projection onto each candidate actual frequency."""
    n = np.arange(len(seg))
    out = []
    for nom in nominal_cands:
        f = nom / CLOCK
        ph = np.exp(-2j * np.pi * f * n / sr)
        out.append(abs(np.dot(seg, ph)))
    return out

def measure_pair(seg, sr, cands):
    mags = tone_magnitudes(seg, sr, cands)
    order = np.argsort(mags)[::-1]
    a, b = order[0], order[1]
    lo, hi = sorted((cands[a], cands[b]))
    # confidence: strongest / 3rd strongest
    return (lo, hi), mags[a] / (mags[order[2]] + 1e-9), mags

def main():
    card = load_card()
    # Extract the two embedded WAVs from page3.json evidence (derived artefacts)
    import base64
    _pg = json.load(open(os.path.join(HERE, 'page3.json')))
    _ev = {e['name']: e for e in _pg['evidence']}
    for _name in ('recording.wav', 'training.wav'):
        open(os.path.join(HERE, _name), 'wb').write(base64.b64decode(_ev[_name]['base64']))
    cands = card['nominal_frequency_candidates']
    alphabet = card['alphabet']
    train_syms = card['training_symbols']
    tr, sr = loadwav(os.path.join(HERE, 'training.wav'))
    N = len(tr) // len(train_syms)
    print('training samples', len(tr), 'N', N, 'sr', sr)
    codebook = {}
    for i, sym in enumerate(train_syms):
        seg = tr[i*N:(i+1)*N]
        pair, conf, _ = measure_pair(seg, sr, cands)
        codebook[sym] = pair
        print('  ', sym, pair, 'conf %.1f' % conf)
    assert len(set(codebook.values())) == 32, 'codebook not injective'
    rev = {v: k for k, v in codebook.items()}

    # main recording
    rec, sr2 = loadwav(os.path.join(HERE, 'recording.wav'))
    # exact onset: first sample with significant amplitude
    onset = int(np.where(np.abs(rec) > 100)[0][0])
    print('recording samples', len(rec), 'onset', onset, 'tail', len(rec) - onset)
    delta = 78
    short, long_ = int(round(640 * CLOCK)), int(round(640 * CLOCK)) + delta
    assert short == 624 and long_ == 702
    durs = [short if i % 2 == 0 else long_ for i in range(77)]
    total = sum(durs)
    print('short/long', short, long_, 'total', total, 'end', onset + total, 'len', len(rec))
    assert onset + total <= len(rec) + 1

    # segment and decode
    pos = onset
    syms = []
    for i, d in enumerate(durs):
        seg = rec[pos:pos + d]; pos += d
        pair, conf, _ = measure_pair(seg, sr, cands)
        sym = rev.get(pair)
        syms.append(sym)
        if i < 6 or i >= 71:
            print('  sym', i, pair, sym, 'conf %.1f' % conf)
    msg_chars = syms[:6]
    sync = ''.join(s if s else '?' for s in msg_chars)
    print('decoded sync:', sync, 'expected', card['sync'])
    payload = ''.join(s if s else '?' for s in syms[6:6+64])
    crc_syms = ''.join(s if s else '?' for s in syms[6+64:])
    print('payload:', payload)
    print('crc digits:', crc_syms)
    # verify CRC: base32 digits encoded with alphabet, MSB first
    import zlib
    crc = zlib.crc32(payload.encode()) & 0xffffffff
    digits = []
    v = crc
    for _ in range(7):
        digits.append(v & 31); v >>= 5
    digits.reverse()
    exp_crc = ''.join(alphabet[d] for d in digits)
    print('crc32 hex %08x' % crc, 'expected digits', exp_crc, 'match', exp_crc == crc_syms)
    # directory translation (complementary) and octal interpretation
    print('octal digits:', ''.join(str(d) for d in digits), 'oct(crc)=%o' % crc)

    pairs_in_order = [codebook[ch] for ch in alphabet]
    pair_str = ','.join('%d/%d' % (lo, hi) for lo, hi in pairs_in_order)
    ans = payload + '|' + pair_str
    print('ANSWER:', ans)
    json.dump({'answer': ans, 'payload': payload, 'codebook': {k: list(v) for k, v in codebook.items()},
               'sync_ok': sync == card['sync'], 'crc_ok': exp_crc == crc_syms},
              open(os.path.join(HERE, 'page3_answer.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
