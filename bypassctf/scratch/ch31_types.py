import struct, zlib
d = open('/home/thinh/ctf/bypassctf/scratch/ch31_archive.bin', 'rb').read()
N = len(d) // 512
secs = [d[i * 512:(i + 1) * 512] for i in range(N)]
def crc_ok(s):
    return (zlib.crc32(s[:508]) & 0xffffffff) == struct.unpack('>I', s[508:512])[0]

for want in (b"PLF2", b"HIX2", b"CLK2"):
    found = 0
    for i, s in enumerate(secs):
        if s[:4] == want:
            print("=" * 12, want, "sector", i, "crc_ok", crc_ok(s))
            print("hex:", s[:80].hex())
            if want == b"PLF2":
                medium = s[4]
                local = struct.unpack('>I', s[5:9])[0]
                frag = s[9:25]
                print("medium", medium, "local", local, "frag", frag.hex())
                print("rest:", s[25:80].hex())
            elif want == b"HIX2":
                seq = struct.unpack('>H', s[4:6])[0]
                tick = struct.unpack('>I', s[6:10])[0]
                sid = s[10:18]
                prev = s[18:50]
                sh = s[50:82]
                print("seq", seq, "tick", tick, "id", sid.hex(), "prev", prev.hex()[:32], "sha", sh.hex())
                print("payload head:", s[82:130].hex())
            elif want == b"CLK2":
                medium = s[4]
                ref = struct.unpack('>I', s[5:9])[0]
                local = struct.unpack('>I', s[9:13])[0]
                print("medium", medium, "ref", ref, "local", local)
                print("rest:", s[13:100].hex())
            found += 1
            if found >= 2:
                break
