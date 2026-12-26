# python tools/sim_rtp.py --rounds 200000 --bet 100 --sessions 300
import argparse, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from games.slots import SYMBOLS, WEIGHTS, multiplier


class Rng:
    def __init__(self, seed): self._r = random.Random(seed)
    def pick_weighted(self, items, weights):
        x = self._r.random() * sum(weights); acc = 0
        for it, wt in zip(items, weights):
            acc += wt
            if x < acc: return it
        return items[-1]


ap = argparse.ArgumentParser()
ap.add_argument("--rounds", type=int, default=200000)
ap.add_argument("--bet", type=int, default=100)
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--sessions", type=int, default=300)
a = ap.parse_args()
rng = Rng(a.seed)

total = hits = big = 0
for _ in range(a.rounds):
    reels = [rng.pick_weighted(SYMBOLS, WEIGHTS) for _ in range(3)]
    m = multiplier(reels)
    total += int(a.bet * m); hits += m > 1; big += m >= 10
print("RTP %.4f | win rate %.3f | x10+ %.5f" %
      (total / (a.rounds * a.bet), hits / a.rounds, big / a.rounds))

goal = bust = 0; rl = []
for _ in range(a.sessions):
    bal = 1000; r = 0
    while 0 < bal < 10000 and r < 5000:
        bet = min(10, bal); bal -= bet
        reels = [rng.pick_weighted(SYMBOLS, WEIGHTS) for _ in range(3)]
        bal += int(bet * multiplier(reels)); r += 1
    goal += bal >= 10000; bust += bal <= 0; rl.append(r)
print("sessions: goal %.3f | bust %.3f | avg rounds %d" %
      (goal / a.sessions, bust / a.sessions, sum(rl) / len(rl)))