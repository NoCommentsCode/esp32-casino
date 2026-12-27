# games/base.py
class Outcome:
    __slots__ = ("bet", "payout", "win", "push", "detail")

    def __init__(self, bet, payout, win=None, push=None, detail=None):
        self.bet = bet
        self.payout = payout
        self.win = (payout > bet) if win is None else win
        self.push = (payout == bet) if push is None else push
        self.detail = detail or {}

    @property
    def net(self):
        return self.payout - self.bet


class Game:
    id = "base"; title = "BASE"; icon = None
    min_bet = 10; max_bet = 500
    interactive = False
    hint_play = "CLICK = SKIP"

    def __init__(self, ctx):
        self.ctx = ctx
        self.outcome = None

    def resolve(self, bet, rng): raise NotImplementedError
    def start(self, bet): self.outcome = self.resolve(bet, self.ctx.rng)
    def update(self, dt): return True
    def draw(self, c): pass
    def skip(self): pass
    def on_event(self, ev): pass
    def draw_bg(self, c): pass