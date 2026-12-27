import sys, struct as st, zlib, hashlib
from collections import defaultdict, Counter

def parse_palm2(path, root_digest=None, verbose=True):
    d = open(path, 'rb').read()
    N = len(d) // 512
    clk = defaultdict(list); hix = defaultdict(list); plf = defaultdict(list)
    for s in range(N):
        sec = d[s*512:(s+1)*512]
        mg = sec[:4]
        if mg == b'CLK2':
            med, ref, loc = st.unpack('>BII', sec[4:13])
            crc = st.unpack('>I', sec[13:17])[0]
            ok = (zlib.crc32(sec[:13]) & 0xffffffff) == crc
            clk[med].append(dict(s=s, med=med, ref=ref, loc=loc, ok=ok))
        elif mg == b'HIX2':
            seq, tick = st.unpack('>HI', sec[4:10])
            id8 = sec[10:18]; prev = sec[18:50]; sha = sec[50:82]
            crc = st.unpack('>I', sec[82:86])[0]
            ok = (zlib.crc32(sec[:82]) & 0xffffffff) == crc
            hix[seq].append(dict(s=s, seq=seq, tick=tick, id8=id8, prev=prev, sha=sha, ok=ok, tail=sec[86:]))
        elif mg == b'PLF2':
            med = sec[4]; loc = st.unpack('>I', sec[5:9])[0]; frag = sec[9:25]
            crc = st.unpack('>I', sec[25:29])[0]
            ok = (zlib.crc32(sec[:25]) & 0xffffffff) == crc
            plf[med].append(dict(s=s, med=med, loc=loc, frag=frag, ok=ok))
    # clock offsets: majority loc-ref by medium
    offsets = {}
    for med, recs in clk.items():
        offs = [r['loc'] - r['ref'] for r in recs if r['ok']]
        c = Counter(offs).most_common(1)[0]
        offsets[med] = c[0]
        if verbose:
            print(f"medium {med}: n={len(recs)} offsets {Counter(offs).most_common(5)} chosen {c[0]}")
    # group PLF2 by seq: loc = 190000 + 1200*seq + offset + resid
    frags = {0: defaultdict(list), 1: defaultdict(list)}
    for med, recs in plf.items():
        for r in recs:
            if not r['ok']: continue
            seq = round((r['loc'] - 190000 - offsets[med]) / 1200.0)
            resid = r['loc'] - (190000 + 1200*seq + offsets[med])
            frags[med][seq].append(dict(r, resid=resid))
    if verbose:
        for med in frags:
            seqs = sorted(frags[med].keys())
            print(f"med {med}: seq range {seqs[0] if seqs else None}..{seqs[-1] if seqs else None} counts {Counter(len(v) for v in frags[med].values())}")
    seqmax = max(hix.keys())
    # pair fragments with HIX2 shards via digest
    accepted = {}
    for seq in sorted(hix.keys()):
        shards = [h for h in hix[seq] if h['ok']]
        pairs = []
        for h in shards:
            payload = None
            for a in frags[0].get(seq, []):
                for b in frags[1].get(seq, []):
                    raw = a['frag'] + b['frag']
                    pay = bytes(x ^ y for x, y in zip(raw, h['prev']))
                    dig = hashlib.sha256(st.pack('>H', seq) + st.pack('>I', h['tick']) + h['id8'] + h['prev'] + pay).digest()
                    if dig == h['sha']:
                        pairs.append((h, a, b, pay))
        # there should be exactly 5 pairs partitioning the 10 fragments
        if verbose and len(pairs) != 5:
            print("WARN seq", seq, "pairs", len(pairs), "shards", len(shards))
        # accepted: sha must equal next seq's prev (or root digest for last)
        nxt_prev = None
        if seq + 1 in hix and hix[seq+1]:
            # use the sha that equals next seq's prev in the chain; determine after
            pass
        accepted[seq] = pairs
    # determine accepted HIX2 by chaining from seq 0 prev == zeros then prev[next]=sha
    # build map sha->pair for seq
    chain = {}
    zeros = b'\x00'*32
    cand_prev = zeros
    for seq in range(seqmax + 1):
        matching = [p for p in accepted.get(seq, []) if p[0]['prev'] == cand_prev]
        if not matching:
            # fallback: any shard with that prev among hix even if pairing failed
            if verbose: print("seq", seq, "no matching pair with prev", cand_prev.hex()[:16])
            break
        # all shards with same prev? there may be multiple shards sharing prev but different sha
        # next prev unknown; try each matching to continue chain
        if len(matching) == 1:
            p = matching[0]
            chain[seq] = p
            cand_prev = p[0]['sha']
        else:
            # try to continue
            for p in matching:
                # look ahead: does next seq have a shard with prev == p.sha?
                if seq + 1 <= seqmax and any(h['prev'] == p[0]['sha'] for h in hix.get(seq+1, [])):
                    chain[seq] = p; cand_prev = p[0]['sha']; break
            else:
                if verbose: print("seq", seq, "ambiguous", len(matching))
                chain[seq] = matching[0]; cand_prev = matching[0][0]['sha']
    if root_digest is not None and seqmax in chain:
        last = chain[seqmax][0]['sha']
        if verbose: print("last sha matches root_digest:", last == root_digest, last.hex()[:16], root_digest.hex()[:16])
    # payload types
    Ds = []
    if verbose:
        print("payload first bytes:", Counter(chain[s][3][:1] for s in sorted(chain)))
    for seq in sorted(chain):
        pay = chain[seq][3]
        if pay[:1] == b'D':
            idx = pay[1]; size = pay[2]; data = pay[3:3+size]
            Ds.append((seq, idx, size, data))
    return dict(offsets=offsets, chain=chain, Ds=Ds, hix=hix, frags=frags, nsec=N)

if __name__ == '__main__':
    path = sys.argv[1]
    d = open(path, 'rb').read()
    print("magic:", d[:8])
    print("header32:", d[6:38].hex())
    res = parse_palm2(path, root_digest=d[6:38])
    Ds = res['Ds']
    print("D records:", [(s, i, sz) for s, i, sz, _ in Ds])
    if Ds:
        z = b''.join(data for _, i, _, data in sorted(Ds, key=lambda x: x[1]))
        print("concatenated D data:", z.hex())
        try:
            disp = zlib.decompress(z)
            print("DISPATCH:", disp)
        except Exception as e:
            print("zlib fail", e)
