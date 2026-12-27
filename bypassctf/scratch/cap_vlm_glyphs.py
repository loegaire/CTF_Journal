from PIL import Image
import subprocess
im = Image.open('/home/thinh/ctf/bypassctf/scratch/s3cap.png')
segs = [(12, 31), (36, 55), (60, 79), (84, 103), (108, 127), (132, 151)]
for k, (a, b) in enumerate(segs):
    crop = im.crop((a - 2, 8, b + 3, 42))
    crop = crop.resize((crop.width * 8, crop.height * 8), Image.LANCZOS)
    fn = f'/home/thinh/ctf/bypassctf/scratch/cap_g{k}.png'
    crop.save(fn)
    r = subprocess.run(['python3', '/home/thinh/ctf/bypassctf/scratch/vlm_ask.py', 'qwen2.5vl:3b',
                        'This image shows ONE character from a captcha. Reply with just that single character.',
                        fn], capture_output=True, text=True, timeout=120)
    out = [l.strip() for l in r.stdout.splitlines() if l.strip() and not l.startswith('==')]
    print("glyph", k, "->", out[:2])
