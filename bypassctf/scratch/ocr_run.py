from rapidocr_onnxruntime import RapidOCR
import sys
engine = RapidOCR()
for path in sys.argv[1:]:
    res, _ = engine(path)
    print("==", path)
    if res:
        for item in res:
            print("  ", repr(item[1]), "conf", round(float(item[2]),2))
    else:
        print("   no text")
