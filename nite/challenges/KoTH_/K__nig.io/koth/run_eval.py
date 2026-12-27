import json
import pathlib
import sys

from cand_eval import evaluate, summarize


def main():
    binp = sys.argv[1]
    sets = sys.argv[2:]
    for s in sets:
        p = pathlib.Path(s)
        if p.is_dir():
            reps = sorted(p.glob('*.json'))
        else:
            reps = [pathlib.Path(x.strip()) for x in p.read_text().split() if x.strip()]
        res = evaluate(binp, reps, workers=8)
        sm = summarize(res)
        print(f"{binp} {s}: {json.dumps(sm)}", flush=True)

if __name__ == '__main__':
    main()
