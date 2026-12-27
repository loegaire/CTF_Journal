import sys
from rapidocr_onnxruntime import RapidOCR

ocr = RapidOCR()
path = sys.argv[1] if len(sys.argv) > 1 else '/home/thinh/ctf/bypassctf/scratch/jackson_view.png'
res, _ = ocr(path)
if res:
    # sort by y then x
    items = []
    for box, txt, conf in res:
        xs = [p[0] for p in box]; ys = [p[1] for p in box]
        items.append((min(ys), min(xs), txt, float(conf), int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys))))
    items.sort()
    for it in items:
        print(f"y={it[5]:4d} x={it[4]:4d} ({it[6]}-{it[7]}) {it[2]!r} {it[3]:.2f}")
