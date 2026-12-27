import time

class Wallet:
    def __init__(self, cfg):
        self.start = cfg["start"]; self.goal = cfg["goal"]
        self.bet_min = cfg["bet_min"]; self.bet_max = cfg["bet_max"]
        self.step = cfg["bet_step"]; self.step_fast = cfg["bet_step_fast"]
        self.balance = self.start
        self.bet = cfg["bet_default"]
        self.peak = self.start
        self.rounds = 0
        self._acc_n = 0
        self._acc_dir = 0
        self._acc_t = 0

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

    def bump_accel(self, d, gmin=None, gmax=None):
        """Медленно крутишь -> шаг 10; продолжаешь -> 50; ещё быстрее -> 100."""
        now = time.ticks_ms()
        if d != self._acc_dir or time.ticks_diff(now, self._acc_t) > 500:
            self._acc_n = 0
        self._acc_dir = d
        self._acc_t = now
        self._acc_n += 1
        s = self.step if self._acc_n <= 4 else (50 if self._acc_n <= 10 else self.step_fast)
        self.bet = self.clamp(self.bet + d * s, gmin, gmax)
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