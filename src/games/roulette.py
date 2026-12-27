# Колесо фортуны: 12 закрашенных секторов (framebuf.poly), указатель над колесом.
import math
from array import array
from games.base import Game, Outcome
from ui import theme, rottext
import config

SECTORS = (0, 2, 0, 1, 0, 3, 0, 2, 0, 5, 0, 10)
WEIGHTS = (9, 8, 9, 20, 9, 7, 9, 9, 8, 2, 9, 1)      # сумма 100 -> RTP 0.95
N = 12
STEP = 360.0 / N
CX, CY, R = 120, 124, 54      # колесо: строки 70..178
R_LBL = 36
SPIN_MS = 2600
TURNS = 3

COL = {0: theme.GREY, 1: theme.CYAN, 2: theme.GREEN, 3: theme.GOLD,
       5: theme.ORANGE, 10: theme.RED}
FILL = {0: theme.PANEL,
        1: theme.dim(theme.CYAN, 0.45), 2: theme.dim(theme.GREEN, 0.45),
        3: theme.dim(theme.GOLD, 0.45), 5: theme.dim(theme.ORANGE, 0.45),
        10: theme.dim(theme.RED, 0.45)}


def _ring(r, n):
    a = array('h', [0] * (2 * n))
    for k in range(n):
        t = math.radians(k * 360.0 / n)
        a[2 * k] = int(CX + r * math.cos(t))
        a[2 * k + 1] = int(CY + r * math.sin(t))
    return a


_RIM = _ring(R, 24)                                   # считаем один раз при импорте
_HUB = _ring(11, 12)
_PTR = array('h', [CX - 6, CY - R - 18, CX + 6, CY - R - 18, CX, CY - R - 4])
_SEC = array('h', [0] * 8)                            # переиспользуется, без аллокаций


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
        target = (255.0 - STEP * self.outcome.detail["idx"]) % 360.0
        self.dist = TURNS * 360.0 + target
        self.rot = 0.0
        if config.FEATURES.get("rot_text", True):
            rottext.warm(("0", "1", "2", "3", "5", "10"))

    def update(self, dt):
        self.t += dt
        u = min(1.0, self.t / SPIN_MS)
        self.rot = self.dist * (1.0 - (1.0 - u) ** 3)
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
        c.poly(_RIM, theme.GOLD_D)              # обод
        c.poly(_HUB, theme.GOLD_D, True)        # ступица
        c.poly(_PTR, theme.GOLD, True)          # указатель НАД колесом, остриём вниз

    def draw(self, c):
        win = self.outcome.detail["idx"]
        for i in range(N):
            a0 = i * STEP + self.rot
            x0, y0 = self._xy(a0, R - 1)
            xm, ym = self._xy(a0 + STEP / 2, R - 1)
            x1, y1 = self._xy(a0 + STEP, R - 1)
            _SEC[0] = CX; _SEC[1] = CY
            _SEC[2] = x0; _SEC[3] = y0
            _SEC[4] = xm; _SEC[5] = ym
            _SEC[6] = x1; _SEC[7] = y1
            m = SECTORS[i]
            hot = self.done and i == win
            c.poly(_SEC, COL[m] if hot else FILL[m], True)
            x, y = self._xy(a0 + STEP / 2, R_LBL)
            col = theme.BG if hot else COL[m]
            if config.FEATURES.get("rot_text", True):
                c.mono(rottext.get(str(m), a0 + STEP / 2 + 90.0),
                        x - rottext.HALF, y - rottext.HALF, col)
            else:
                c.text(x, y - 4, str(m), col, align="c")
        if self.done:
            c.text(CX, CY - 4, str(SECTORS[win]), theme.BG, align="c")


GAME = Roulette