DEF = {
    "rounds": 0, "wins": 0, "losses": 0, "pushes": 0,
    "turnover": 0, "payout": 0,
    "best_balance": 0, "best_win": 0, "best_streak": 0, "streak": 0,
    "games": {},
}

def _blank():
    d = dict(DEF)
    d["games"] = {}
    return d

class Stats:
    def __init__(self, storage, flush_every=10, nvs=None):
        self.st = storage
        self.flush_every = flush_every
        self.data = storage.load("stats", None) or _blank()
        for k in DEF:
            if k not in self.data:
                self.data[k] = {} if k == "games" else 0
        if nvs is not None and nvs.ok:
            for key, field in (("bbal", "best_balance"),
                               ("bwin", "best_win"),
                               ("bstr", "best_streak")):
                v = nvs.get(key, 0)
                if v > self.data[field]:
                    self.data[field] = v
        self._dirty = 0

    def record(self, game_id, o, balance):
        d = self.data
        d["rounds"] += 1
        d["turnover"] += o.bet
        d["payout"] += o.payout
        net = o.payout - o.bet
        if o.win:
            d["wins"] += 1
            d["streak"] += 1
            if d["streak"] > d["best_streak"]:
                d["best_streak"] = d["streak"]
            if net > d["best_win"]:
                d["best_win"] = net
        elif o.push:
            d["pushes"] += 1                # ничья серию не рвёт
        else:
            d["losses"] += 1
            d["streak"] = 0
        if balance > d["best_balance"]:
            d["best_balance"] = balance
        g = d["games"].get(game_id)
        if g is None:
            g = {"rounds": 0, "wins": 0, "turnover": 0, "payout": 0, "best_win": 0}
            d["games"][game_id] = g
        g["rounds"] += 1
        g["turnover"] += o.bet
        g["payout"] += o.payout
        if o.win:
            g["wins"] += 1
            if net > g["best_win"]:
                g["best_win"] = net
        self._dirty += 1
        if self._dirty >= self.flush_every:
            self.flush()

    def flush(self):
        if self._dirty:
            if self.st.save("stats", self.data):
                self._dirty = 0
                return True
            return False
        return True

    def reset(self):
        self.data = _blank()
        self._dirty = 0
        self.st.save("stats", self.data)

    def rtp(self):
        t = self.data["turnover"]
        return (self.data["payout"] / t) if t else 0.0