import glob, os, sys
from fontTools.ttLib import TTFont
os.makedirs('ttf', exist_ok=True)
ok=0; bad=0
for f in sorted(glob.glob('woff/*.woff')):
    out='ttf/'+os.path.basename(f).replace('.woff','.ttf')
    if os.path.exists(out): ok+=1; continue
    try:
        t=TTFont(f, fontNumber=0)
        t.flavor=None
        t.save(out); ok+=1
    except Exception as e:
        bad+=1
print('converted',ok,'bad',bad)
