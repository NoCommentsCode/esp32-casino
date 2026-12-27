# python tools/sim_bj.py --hands 50000 --double-on 11
import argparse, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from games.bjcore import new_deck, total, is_bj, payout


class Rng:
    def __init__(self, seed): self._r = random.Random(seed)
    def randint(self, a, b): return self._r.randint(a, b)


ap = argparse.ArgumentParser()
ap.add_argument("--hands", type=int, default=50000)
ap.add_argument("--bet", type=int, default=100)
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--stand", type=int, default=17)
ap.add_argument("--double-on", type=int, default=0)
a = ap.parse_args()
rng = Rng(a.seed)
paid = staked = 0
why = {}
for _ in range(a.hands):
    d = new_deck(rng); i = 0
    p = [d[i], d[i + 1]]; dl = [d[i + 2], d[i + 3]]; i += 4
    doubled = False
    if not (is_bj(p) or is_bj(dl)):
        if a.double_on and total(p) == a.double_on:
            doubled = True
            p.append(d[i]); i += 1
        if total(p) <= 21:
            while total(p) < a.stand:
                p.append(d[i]); i += 1
            if total(p) <= 21:
                while total(dl) < 17:
                    dl.append(d[i]); i += 1
    pay, reason = payout(a.bet, p, dl, doubled)
    paid += pay
    staked += a.bet * (2 if doubled else 1)
    why[reason] = why.get(reason, 0) + 1
print("RTP %.4f (от суммы ставок), доходность %.4f (от базовой ставки)" %
      (paid / staked, paid / (a.hands * a.bet)))
for k in sorted(why, key=lambda k: -why[k]):
    print("  %-12s %.4f" % (k, why[k] / a.hands))