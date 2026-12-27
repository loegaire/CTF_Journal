"""Head-to-head self play: our bot in one seat against three copies of another."""

import dbgvm
from arena import Game


def run(bins, seed=0, max_tick=280):
    game = Game(seed)
    vms = []
    for index, binary in enumerate(bins):
        vm = dbgvm.VM(game, index)
        vm.load(str(binary))
        vms.append(vm)
    for _ in range(1, max_tick + 1):
        moves = [vm.step() if game.alive[i] else None
                 for i, vm in enumerate(vms)]
        if game.step(moves):
            break
    return game


def match(ours, theirs='bot_small.bin', seeds=20, seat=0):
    wins = 0
    land = []
    scores = []
    for seed in range(seeds):
        bins = [theirs] * 4
        bins[seat] = ours
        game = run(bins, seed=seed)
        winner = game.scores.index(max(game.scores))
        wins += winner == seat
        land.append(game.counts[seat])
        scores.append(game.scores[seat])
    return {
        'wins': f'{wins}/{seeds}',
        'mean_land': round(sum(land) / len(land)),
        'mean_score': round(sum(scores) / len(scores)),
    }
