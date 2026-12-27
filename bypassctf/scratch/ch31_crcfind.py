import struct, zlib
d = open('/home/thinh/ctf/bypassctf/scratch/ch31_archive.bin', 'rb').read()
N = len(d) // 512
secs = [d[i * 512:(i + 1) * 512] for i in range(N)]
for want in (b"PLF2", b"HIX2", b"CLK2", b"PLX4"):
    for i, s in enumerate(secs):
        if s[:4] == want:
            crc_end = struct.unpack('>I', s[508:512])[0]
            hits = []
            for k in range(4, 509):
                if (zlib.crc32(s[:k]) & 0xffffffff) == crc_end:
                    hits.append(k)
            print(want, "sector", i, "crc at 508:", hex(crc_end), "matching k:", hits[:5])
            # also try crc stored big-endian within other positions
            break
