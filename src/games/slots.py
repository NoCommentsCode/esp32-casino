# games/slots.py
from games.base import Game, Outcome

SYMBOLS = ("seven","star","dollar","bell","banana","cherry","lemon")
WEIGHTS = (2,      4,     5,       8,     12,      16,      20)
PAY3 = {"seven":50,"star":25,"dollar":20,"bell":15,"banana":10,"cherry":8,"lemon":5}

class Slots(Game):
    id, title, icon = "slots", "SLOTS", "slots"
    min_bet, max_bet = 10, 500

    def resolve(self, bet, rng):
        reels = [rng.pick_weighted(SYMBOLS, WEIGHTS) for _ in range(3)]
        m = 0.0
        if reels[0] == reels[1] == reels[2]: m = PAY3[reels[0]]
        elif reels.count("cherry") == 2:     m = 2.0
        elif reels[0] == reels[1] or reels[1] == reels[2]: m = 1.2
        payout = int(bet * m)
        return Outcome(bet, payout, payout > bet, payout == bet, {"reels": reels})

    def start(self, bet):
        self.outcome = self.resolve(bet, self.ctx.rng)
        self.anim = ReelSpin(self.outcome.detail["reels"])   # только «показ»

    def update(self, dt): return self.anim.update(dt)
    def draw(self, c):    self.anim.draw(c)
    def skip(self):       self.anim.finish()