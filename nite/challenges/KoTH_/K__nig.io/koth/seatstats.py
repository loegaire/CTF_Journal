import collections
import pathlib

from cand_eval import evaluate


def main():
    duel = sorted(pathlib.Path('duel529').glob('*.json'))
    for binary in ('bot_route3.bin', 'bot_small.bin'):
        results = evaluate(binary, duel, workers=8)
        wins = collections.Counter()
        games = collections.Counter()
        land = collections.defaultdict(list)
        alive = collections.defaultdict(int)
        for row in results:
            seat = row['seat']
            games[seat] += 1
            land[seat].append(row['land'])
            alive[seat] += 1 if row['alive'] else 0
            if row['score'] == max(row['all_scores']):
                wins[seat] += 1
        print(binary)
        for seat in range(4):
            print(f'  seat {seat}: wins {wins[seat]}/{games[seat]} '
                  f'land {round(sum(land[seat]) / len(land[seat]))} alive {alive[seat]}')


if __name__ == '__main__':
    main()
