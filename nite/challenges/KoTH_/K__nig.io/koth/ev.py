import pathlib
import sys

from cand_eval import evaluate, summarize


def main():
    binary = sys.argv[1]
    replay_dir = pathlib.Path(sys.argv[2])
    replays = sorted(replay_dir.glob('*.json'))
    print(binary, replay_dir, summarize(evaluate(binary, replays, workers=8)))


if __name__ == '__main__':
    main()
