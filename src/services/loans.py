# Долговая модель: рост за раунды с мягким потолком. Без железа и без времени.
RATE = 0.02          # скорость начисления за раунд
CAP = 2.0            # потолок долга в долях от тела
RAKE = 0.03          # доля чистого выигрыша, уходящая в погашение
RESTRUCTURE_AT = 1.5 # выше этого долга новый займ не выдаётся
MAX_PRINCIPAL = 1000


class Loan:
    def __init__(self, principal=0, debt=0, rounds=0):
        self.principal = principal
        self.debt = debt
        self.rounds = rounds

    def active(self):
        return self.debt > 0

    def take(self, amount):
        if self.active():
            return False
        self.principal = amount
        self.debt = amount
        self.rounds = 0
        return True

    def accrue(self, rounds=1):
        if not self.active():
            return 0
        cap = CAP * self.principal
        before = self.debt
        for _ in range(rounds):
            self.debt += RATE * self.principal * (1.0 - self.debt / cap)
            self.rounds += 1
        self.debt = int(min(self.debt, cap))
        return self.debt - before

    def rake(self, net_win):
        if not self.active() or net_win <= 0:
            return 0
        amt = min(int(net_win * RAKE), self.debt)
        self.debt -= amt
        self._clean()
        return amt

    def pay(self, amount):
        amt = min(amount, self.debt)
        self.debt -= amt
        self._clean()
        return amt

    def restructure(self):
        if not self.active():
            return 0
        cut = self.debt - self.principal
        self.debt = self.principal
        return cut

    def _clean(self):
        if self.debt <= 0:
            self.debt = 0
            self.principal = 0
            self.rounds = 0

    def can_take(self):
        return not self.active() or self.debt <= RESTRUCTURE_AT * self.principal

    def clear(self):
        self.principal = 0
        self.debt = 0
        self.rounds = 0

    def take(self, amount, topup=False):
        if self.active() and not topup:
            return False
        if self.principal + amount > MAX_PRINCIPAL:
            return False
        self.principal += amount
        self.debt += amount
        if not topup:
            self.rounds = 0
        return True