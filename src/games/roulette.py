# Колесо фортуны: 12 секторов, взвешенные вероятности -> RTP 0.95.
import math
from games.base import Game, Outcome
from ui import theme

SECTORS = (0, 2, 0, 1, 0, 3, 0, 2, 0, 5, 0, 10)
WEIGHTS = (9, 8, 9, 20, 9, 7, 9, 9, 8, 2, 9, 1)      # сумма 100
N = 12
STEP = 360.0 / N
CX, CY, R = 120, 118, 56
R_LBL = 40
SPIN_MS = 2600
TURNS = 3
COL = {0: theme.GREY, 1: theme.CYAN, 2: theme.GREEN, 3: theme.GOLD,
       5: theme.ORANGE, 10: theme.RED}


class Roulette(Game):
    id, title, icon = "roulette", "ROULETTE", "wheel"
    min_bet, max_bet = 10, 300

    def resolve(self, bet, rng):
        idx = rng.pick_weighted(range(N), WEIGHTS)
        m = SECTORS[idx]
        return Outcome(bet, bet * m, detail={"idx": idx, "mult": m})

    def start(self, bet):
        self.outcome = self.resolve(bet, self.ctx.rng)
        self.t = 0
        self.done = False
        # указатель сверху = 270 градусов; центр сектора i = i*30 + 15
        target = (255.0 - STEP * self.outcome.detail["idx"]) % 360.0
        self.dist = TURNS * 360.0 + target
        self.rot = 0.0

    def update(self, dt):
        self.t += dt
        u = min(1.0, self.t / SPIN_MS)
        self.rot = self.dist * (1.0 - (1.0 - u) ** 3)     # ease-out cubic
        self.done = u >= 1.0
        return self.done

    def skip(self):
        self.t = SPIN_MS
        self.rot = self.dist
        self.done = True

    def _xy(self, ang, r):
        a = math.radians(ang)
        return int(CX + r * math.cos(a)), int(CY + r * math.sin(a))

    def draw_bg(self, c):
        prev = None
        for k in range(25):                 # обод 24-гранником: 24 отрезка вместо ~250 пикселей
            p = self._xy(k * 15.0, R)
            if prev is not None:
                c.line(prev[0], prev[1], p[0], p[1], theme.GOLD_D)
            prev = p
        c.circle(CX, CY, 12, theme.GOLD_D)              # ступица
        for k in range(6):                              # указатель сверху внутри обода
            c.hline(CX - k, CY - R + 2 + k, 2 * k + 1, theme.GOLD)

    def draw(self, c):
        win = self.outcome.detail["idx"]
        for i in range(N):
            a = i * STEP + self.rot
            x0, y0 = self._xy(a, 14)
            x1, y1 = self._xy(a, R - 2)
            c.line(x0, y0, x1, y1, theme.GREY)          # граница сектора
            x, y = self._xy(a + STEP / 2, R_LBL)
            m = SECTORS[i]
            hot = self.done and i == win
            col = theme.WHITE if hot else COL[m]
            c.fill_rect(x - 9, y - 6, 19, 13, col)
            c.text(x, y - 4, str(m), theme.BG, align="c", bg=col)
        if self.done:
            c.text(CX, CY - 4, str(SECTORS[win]), theme.WHITE, align="c")


GAME = Roulette