# Гонки: 6 лошадей, вероятности ~ 1/коэффициент -> RTP 0.907 на любую лошадь.
from games.base import Game, Outcome
from ui import theme

ODDS = (2.25, 3.9, 5.6, 9.0, 14.0, 25.0)
WEIGHTS = tuple(1.0 / o for o in ODDS)
N = 6
LANE_Y = (62, 81, 100, 119, 138, 157)
X0, X1 = 26, 206
WIN_MS = 2800
COL = (theme.RED, theme.GOLD, theme.GREEN, theme.CYAN, theme.ORANGE, theme.WHITE)


class Races(Game):
    id, title, icon = "races", "RACES", "horse"
    min_bet, max_bet = 10, 300

    def _pick(self):
        return self.ctx.pick.get(self.id, 0)

    def resolve(self, bet, rng):
        winner = rng.pick_weighted(range(N), WEIGHTS)
        p = self._pick()
        payout = int(bet * ODDS[p]) if p == winner else 0
        return Outcome(bet, payout, detail={"winner": winner, "pick": p, "odds": ODDS[p]})

    def start(self, bet):
        self.outcome = self.resolve(bet, self.ctx.rng)
        w = self.outcome.detail["winner"]
        self.t = 0
        self.done = False
        self.dur = []
        for i in range(N):
            if i == w:
                self.dur.append(WIN_MS)
            else:
                self.dur.append(WIN_MS + 120 + 90 * ((i * 5 + w * 3) % 5))
        self.total = max(self.dur)
        self.pos = [0.0] * N

    def update(self, dt):
        self.t += dt
        for i in range(N):
            u = self.t * 1024 // self.dur[i]
            if u > 1024:
                u = 1024
            self.pos[i] = (u * u // 1024) * (3072 - 2 * u) // 1024   # 0..1024
        self.done = self.t >= self.total
        return self.done

    def skip(self):
        self.t = self.total
        self.pos = [1024] * N
        self.done = True

    def draw_bg(self, c):
        for i in range(N):
            y = LANE_Y[i]
            c.hline(X0 - 6, y + 12, X1 - X0 + 16, theme.PANEL)
            c.text(8, y + 2, str(i + 1), theme.GREY)
        for k in range(9):                              # финишная черта
            c.vline(X1 + 6, 60 + k * 13, 6, theme.WHITE)

    def draw(self, c):
        p = self._pick()
        w = self.outcome.detail["winner"]
        for i in range(N):
            y = LANE_Y[i]
            x = X0 + self.pos[i] * (X1 - X0) // 1024
            bob = 1 if (not self.done and ((self.t // 110) + i) % 2 == 0) else 0
            if i == p:
                c.rect(X0 - 4, y - 2, X1 - X0 + 12, 15, theme.GOLD_D)   # твоя лошадь
            c.fill_rect(x, y + bob, 14, 10, COL[i])
            c.text(x + 3, y + 1 + bob, str(i + 1), theme.BG, bg=COL[i])
        if self.done:
            c.text(120, 172, "WINNER #%d" % (w + 1), COL[w], align="c")


GAME = Races