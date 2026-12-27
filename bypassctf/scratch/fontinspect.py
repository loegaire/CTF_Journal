from fontTools.ttLib import TTFont
import re
f = TTFont('/home/thinh/ctf/bypassctf/artifacts/type3.ttf')
for rec in f['name'].names[:25]:
    try:
        print(rec.nameID, rec.toUnicode()[:100])
    except Exception:
        pass
cmap = f.getBestCmap()
print("glyph order:", len(f.getGlyphOrder()), "cmap:", len(cmap))
names = f.getGlyphOrder()
odd = [n for n in names if re.search(r"[{}_]|flag|BYPASS", n, re.I)]
print("odd glyph names:", odd[:10])
# dump glyph order names to see if message hidden
print("last 30 glyphs:", names[-30:])
# check cmap entries for characters beyond ASCII (hidden message in cmap?)
extra = {k: v for k, v in cmap.items() if k > 126}
print("non-ascii cmap:", extra)
