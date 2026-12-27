import json

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note17.json'))
g2 = n["evidence"][1]["json"]
prog = g2["instructions"]
exp_term = bytes.fromhex(g2["exported_terminal"])
NR = 20
perm = [3, 11, 14, 9, 6, 19, 12, 17, 8, 4, 15, 10, 5, 18, 7, 16, 0, 1, 13, 2]
mapping = {28: "SWAP", 82: "XORMIX", 133: "ROL", 249: "MIX", 101: "ADD", 104: "XOR", 170: "MUL"}

# canonical terminal: canonical[perm[i]] = exp[i]
can = [0] * NR
for i in range(NR):
    can[perm[i]] = exp_term[i]
print("canonical terminal:", "".join(f"{b:02x}" for b in can))

def rotr(v, k):
    k %= 8
    return ((v >> k) | (v << (8 - k))) & 0xFF if k else v

r = list(can)
for op, a, b in reversed(prog):
    name = mapping[op]
    if name == "XOR":
        r[a] ^= b
    elif name == "ADD":
        r[a] = (r[a] - b) & 0xFF
    elif name == "ROL":
        r[a] = rotr(r[a], b)
    elif name == "MUL":
        m = b | 1
        r[a] = (r[a] * pow(m, -1, 256)) & 0xFF
    elif name == "SWAP":
        r[a], r[b] = r[b], r[a]
    elif name == "MIX":
        r[a] = (r[a] - r[b]) & 0xFF
    elif name == "XORMIX":
        r[a] ^= r[b]

initial_hex = "".join(f"{x:02x}" for x in r)
print("initial:", initial_hex)

# verify forward
def rotl(v, k):
    k %= 8
    return ((v << k) | (v >> (8 - k))) & 0xFF if k else v
s = list(r)
for op, a, b in prog:
    nm = mapping[op]
    if nm == "XOR": s[a] ^= b
    elif nm == "ADD": s[a] = (s[a] + b) & 0xFF
    elif nm == "ROL": s[a] = rotl(s[a], b)
    elif nm == "MUL": s[a] = (s[a] * (b | 1)) & 0xFF
    elif nm == "SWAP": s[a], s[b] = s[b], s[a]
    elif nm == "MIX": s[a] = (s[a] + s[b]) & 0xFF
    elif nm == "XORMIX": s[a] ^= s[b]
print("forward check == canonical terminal:", s == can)

parts = [
    initial_hex,
    ",".join(map(str, perm)),
    ",".join(f"{k}:{mapping[k]}" for k in sorted(mapping)),
]
ans = "|".join(parts)
print("ANSWER:", ans)
open('/home/thinh/ctf/bypassctf/scratch/ch52_n17_answer.txt', 'w').write(ans)
