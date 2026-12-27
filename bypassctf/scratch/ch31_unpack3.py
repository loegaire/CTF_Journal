d = open('/home/thinh/ctf/bypassctf/scratch/ch31_archive.bin', 'rb').read()
import collections, re
mags = collections.Counter()
for m in re.finditer(rb'[A-Z]{4}[0-9A-Z]', d):
    mags[m.group()[:8]] += 1
print("common magics:", mags.most_common(20))
# sector-aligned scan: 512-byte sectors?
print("len", len(d), "mod 512", len(d) % 512)
for i in range(0, 4096, 512):
    print(i, d[i:i+16])
# find long ascii runs
runs = re.findall(rb'[ -~]{40,}', d)
print("ascii runs:", len(runs))
for r in runs[:15]:
    print("RUN:", r[:200])
