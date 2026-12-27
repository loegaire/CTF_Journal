import json
d = open('/home/thinh/ctf/bypassctf/artifacts/winter_protocol.txt').read()
j = json.loads(d[:d.index("\n")])
g = j["glyphs"]; L = j["layers"]
print("glyphs type", type(g), "len", len(g))
print("glyphs[0]:", g[0])
print("glyphs[1]:", g[1])
print("glyphs[-1]:", g[-1])
print("len g[0]:", len(g[0]))
print("layers len:", len(L))
print("layer lens:", [len(x) for x in L][:10])
print("layer0 edges:", L[0])
print("layer1 edges:", L[1][:8])
print("nodes per layer:", set())
# check layer structure: number of nodes and edges
import collections
for i, lay in enumerate(L[:5]):
    priors = sorted(set(e[0] for e in lay)); dests = sorted(set(e[1] for e in lay))
    print("layer", i, "priors", priors, "dests", dests, "edges", len(lay))
print("all layer edge counts:", collections.Counter(len(x) for x in L))
