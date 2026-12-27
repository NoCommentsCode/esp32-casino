# python tools/sim_rtp.py --game roulette --rounds 200000 --bet 100
import argparse, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))


class Rng:
    def __init__(self, seed):
        self._r = random.Random(seed)

    def pick_weighted(self, items, weights):
        x = self._r.random() * sum(weights)
        acc = 0
        for it, wt in zip(items, weights):
            acc += wt
            if x < acc:
                return it
        return items[-1]


ap = argparse.ArgumentParser()
ap.add_argument("--game", default="slots", choices=("slots", "roulette", "races"))
ap.add_argument("--rounds", type=int, default=200000)
ap.add_argument("--bet", type=int, default=100)
ap.add_argument("--seed", type=int, default=7)
a = ap.parse_args()
rng = Rng(a.seed)
total = hits = big = 0

if a.game == "slots":
    from games.slots import SYMBOLS, WEIGHTS, multiplier
    for _ in range(a.rounds):
        reels = [rng.pick_weighted(SYMBOLS, WEIGHTS) for _ in range(3)]
        m = multiplier(reels)
        total += int(a.bet * m); hits += m > 1; big += m >= 10
elif a.game == "roulette":
    from games.roulette import SECTORS, WEIGHTS
    for _ in range(a.rounds):
        m = SECTORS[rng.pick_weighted(range(12), WEIGHTS)]
        total += a.bet * m; hits += m > 1; big += m >= 5
else:
    from games.races import ODDS, WEIGHTS
    print("RTP по каждой лошади (ставка на неё):")
    for pick in range(6):
        tot = h = 0
        for _ in range(a.rounds):
            w = rng.pick_weighted(range(6), WEIGHTS)
            if w == pick:
                tot += int(a.bet * ODDS[pick]); h += 1
        print("  #%d x%-5s RTP %.4f  win %.4f" %
              (pick + 1, ODDS[pick], tot / (a.rounds * a.bet), h / a.rounds))
    sys.exit(0)

print("%s: RTP %.4f | win rate %.4f | big %.5f" %
      (a.game, total / (a.rounds * a.bet), hits / a.rounds, big / a.rounds))