import sys
from rapidocr_onnxruntime import RapidOCR
engine = RapidOCR()
for path in sys.argv[1:]:
    res, _ = engine(path)
    print("=====", path)
    if res:
        for item in res:
            print(item)
    else:
        print("(no text)")
