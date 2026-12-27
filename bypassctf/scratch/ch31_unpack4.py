import struct
d = open('/home/thinh/ctf/bypassctf/scratch/ch31_archive.bin', 'rb').read()
N = len(d) // 512
print("n sectors", N)
import collections
kinds = collections.Counter()
firsts = {}
for i in range(N):
    s = d[i * 512:(i + 1) * 512]
    tag = s[:4]
    kinds[tag] += 1
    if tag not in firsts:
        firsts[tag] = i
print("sector first-4-bytes kinds:", kinds.most_common(15))
for tag, i in firsts.items():
    s = d[i * 512:i * 512 + 80]
    print("first", tag, "at sector", i, ":", s.hex())
