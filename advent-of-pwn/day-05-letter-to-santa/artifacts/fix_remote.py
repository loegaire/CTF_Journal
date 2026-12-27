import re

s = open('/tmp/adversarial.py').read()
s = s.replace("str(ROOT/'santa.gguf')", "'/challenge/santa.gguf'")
s = s.replace("str(ROOT/'santa.session')", "'/challenge/santa.session'")
s = re.sub(
    r"best=m.tokenize\(.*\)",
    lambda _: 'best=m.tokenize("opyette\\x1cG pleaseIFT gegebenuya a".encode(),add_bos=False)',
    s,
)
open('/tmp/adversarial.py', 'w').write(s)
print([l for l in s.splitlines() if l.startswith('best=') or 'santa.gguf' in l])
