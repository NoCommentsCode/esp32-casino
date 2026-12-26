class Wallet:
    def __init__(self, cfg):
        self.start = cfg["start"]; self.goal = cfg["goal"]
        self.bet_min = cfg["bet_min"]; self.bet_max = cfg["bet_max"]
        self.step = cfg["bet_step"]; self.step_fast = cfg["bet_step_fast"]
        self.balance = self.start
        self.bet = cfg["bet_default"]
        self.peak = self.start
        self.rounds = 0

    def reset(self):
        self.balance = self.start; self.peak = self.start; self.rounds = 0
        self.bet = self.clamp(self.bet)

    def clamp(self, bet, gmin=None, gmax=None):
        lo = max(self.bet_min, gmin or 0)
        hi = min(self.bet_max, gmax or self.bet_max, self.balance)
        if hi < lo:
            return max(0, hi)            # баланс меньше минимума -> ва-банк
        return max(lo, min(hi, bet))

    def bump(self, direction, fast=False, gmin=None, gmax=None):
        s = self.step_fast if fast else self.step
        self.bet = self.clamp(self.bet + direction * s, gmin, gmax)
        return self.bet

    def set_bet(self, bet, gmin=None, gmax=None):
        self.bet = self.clamp(bet, gmin, gmax)
        return self.bet

    def place(self, bet):
        if bet <= 0 or bet > self.balance:
            return False
        self.balance -= bet; self.rounds += 1
        return True

    def settle(self, outcome):
        self.balance += outcome.payout
        if self.balance > self.peak: self.peak = self.balance

    def state(self):
        if self.balance <= 0: return "bust"
        if self.balance >= self.goal: return "goal"
        return "play"