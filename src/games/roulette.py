# Колесо фортуны: призы закрашены, нули — фон, цифры видны и в движении.
import math
from array import array
import framebuf
import config
from games.base import Game, Outcome
from ui import theme

SECTORS = (0, 2, 0, 1, 0, 3, 0, 2, 0, 5, 0, 10)
WEIGHTS = (9, 8, 9, 20, 9, 7, 9, 9, 8, 2, 9, 1)      # RTP 0.95
N = 12
STEP = 30
CX, CY, R = 120, 124, 54
R_LBL = 36
SPIN_MS = 2600
TURNS = 3

COL = {0: theme.GREY, 1: theme.CYAN, 2: theme.GREEN, 3: theme.GOLD,
       5: theme.ORANGE, 10: theme.RED}
FILL = {1: theme.dim(theme.CYAN, 0.45), 2: theme.dim(theme.GREEN, 0.45),
        3: theme.dim(theme.GOLD, 0.45), 5: theme.dim(theme.ORANGE, 0.45),
        10: theme.dim(theme.RED, 0.45)}

_SIN = array('h', [int(math.sin(math.radians(a)) * 1024) for a in range(360)])
_COS = array('h', [int(math.cos(math.radians(a)) * 1024) for a in range(360)])


def _ring(r, n):
    a = array('h', [0] * (2 * n))
    for k in range(n):
        t = k * 360 // n
        a[2 * k] = CX + (r * _COS[t] >> 10)
        a[2 * k + 1] = CY + (r * _SIN[t] >> 10)
    return a


def _label(text):
    w = len(text) * 8
    buf = bytearray(((w + 7) // 8) * 8)
    fb = framebuf.FrameBuffer(buf, w, 8, framebuf.MONO_HLSB)
    fb.text(text, 0, 0, 1)
    return (buf, w, 8, framebuf.MONO_HLSB)


_RIM = _ring(R, 24)
_HUB = _ring(11, 12)
_PTR = array('h', [CX - 6, CY - R - 18, CX + 6, CY - R - 18, CX, CY - R - 4])
_SEC = array('h', [0] * 8)
_LBL = {m: _label(str(m)) for m in (0, 1, 2, 3, 5, 10)}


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
        self.dist = TURNS * 360 + ((255 - STEP * self.outcome.detail["idx"]) % 360)
        self.rot = 0

    def update(self, dt):
        self.t += dt
        u = self.t * 1024 // SPIN_MS
        if u > 1024:
            u = 1024
        inv = 1024 - u
        e = 1024 - (inv * inv // 1024) * inv // 1024
        self.rot = self.dist * e // 1024
        self.done = u >= 1024
        return self.done

    def skip(self):
        self.t = SPIN_MS
        self.rot = self.dist
        self.done = True

    def _xy(self, ang, r):
        a = ang % 360
        return CX + (r * _COS[a] >> 10), CY + (r * _SIN[a] >> 10)

    def draw_bg(self, c):
        c.poly(_PTR, theme.GOLD, True)

    def draw(self, c):
        win = self.outcome.detail["idx"]
        zeros = config.FEATURES.get("wheel_zero_fill", False)
        for i in range(N):
            a0 = i * STEP + self.rot
            m = SECTORS[i]
            hot = self.done and i == win
            lx, ly = self._xy(a0 + STEP // 2, R_LBL)
            if m != 0 or zeros or hot:
                ex, ey = self._xy(a0, R - 1)
                mx, my = self._xy(a0 + STEP // 2, R - 1)
                nx, ny = self._xy(a0 + STEP, R - 1)
                _SEC[0] = CX; _SEC[1] = CY
                _SEC[2] = ex; _SEC[3] = ey
                _SEC[4] = mx; _SEC[5] = my
                _SEC[6] = nx; _SEC[7] = ny
                c.poly(_SEC, COL[m] if hot else FILL.get(m, theme.PANEL), True)
            spr = _LBL[m]
            col = theme.BG if hot else COL[m]
            c.mono(spr, lx - spr[1] // 2, ly - 4, col)
        c.poly(_RIM, theme.GOLD_D, False)
        c.poly(_HUB, theme.GOLD_D, True)
        if self.done:
            c.text(CX, CY - 4, str(SECTORS[win]), theme.BG, align="c")


GAME = Roulette