p = '/home/thinh/ctf/bypassctf/artifacts/ch99/x/handout/capture.vcd'
t = 0
ev = {'d': [], 'n': []}
for line in open(p):
    line = line.strip()
    if line.startswith('#'):
        t = int(line[1:])
    elif line in ('1d', '0d'):
        ev['d'].append((t, int(line[0])))
    elif line in ('1n', '0n'):
        ev['n'].append((t, int(line[0])))
for k in ('d', 'n'):
    e = ev[k]
    print(k, "events", len(e), "first", e[:4], "last", e[-3:])
    durs = [e[i+1][0] - e[i][0] for i in range(len(e)-1)]
    from collections import Counter
    c = Counter(durs)
    print("  min", min(durs), "max", max(durs), "top:", c.most_common(8))
    # check multiples of 42633015
    B = 42633015
    bad = sum(1 for d in durs if d % B != 0)
    print("  not multiple of B:", bad, "of", len(durs))
