# Колесо предрендерится один раз в GS4-спрайт (5 КБ), за кадр двигается только стрелка.
import math
import framebuf
from games.base import Game, Outcome
from ui import theme

SECTORS = (0, 2, 0, 1, 0, 3, 0, 2, 0, 5, 0, 10)
WEIGHTS = (9, 8, 9, 20, 9, 7, 9, 9, 8, 2, 9, 1)      # сумма 100 -> RTP 0.95
N = 12
STEP = 30.0
CX, CY, R = 120, 120, 50
R_LBL = 34
SPIN_MS = 2600
TURNS = 3

PAL = (theme.BG, theme.GREY, theme.CYAN, theme.GREEN, theme.GOLD,
       theme.ORANGE, theme.RED, theme.GOLD_D, theme.PANEL)
IDX = {0: 1, 1: 2, 2: 3, 3: 4, 5: 5, 10: 6}
_wheel = None


def _xy(ang, r):
    a = math.radians(ang)
    return int(CX + r * math.cos(a)), int(CY + r * math.sin(a))


def wheel():
    global _wheel
    if _wheel is not None:
        return _wheel
    from hal.renderer import Canvas
    size = 2 * R
    buf = bytearray(size * size // 2)                  # GS4_HMSB: 4 бита на пиксель
    fb = framebuf.FrameBuffer(buf, size, size, framebuf.GS4_HMSB)
    c = Canvas(size, size, size, 0)
    c.bind(fb, 0, buf, size)
    c.fill(0)
    for i in range(N):                                 # веер линий = залитый сектор
        col = IDX[SECTORS[i]]
        for k in range(31):
            a = math.radians(i * STEP + k)
            c.line(R, R, int(R + (R - 1) * math.cos(a)), int(R + (R - 1) * math.sin(a)), col)
    c.circle(R, R, R - 1, 7, fill=False)               # обод
    pal = framebuf.FrameBuffer(bytearray(32), 16, 1, framebuf.RGB565)
    for i, v in enumerate(PAL):
        pal.pixel(i, 0, v)
    _wheel = ((buf, size, size, framebuf.GS4_HMSB), pal)
    return _wheel


POS = tuple(_xy(i * STEP + STEP / 2, R_LBL) for i in range(N))


class Roulette(Game):
    id, title, icon = "roulette", "ROULETTE", "wheel"
    min_bet, max_bet = 10, 300

    def resolve(self, bet, rng):
        idx = rng.pick_weighted(range(N), WEIGHTS)
        m = SECTORS[idx]
        return Outcome(bet, bet * m, detail={"idx": idx, "mult": m})

    def start(self, bet):
        wheel()                                        # однократно ~50-100 мс
        self.outcome = self.resolve(bet, self.ctx.rng)
        self.t = 0
        self.done = False
        target = (STEP * self.outcome.detail["idx"] - 255.0) % 360.0
        self.dist = TURNS * 360.0 + target
        self.rot = 0.0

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

    def draw_bg(self, c):
        img, pal = wheel()
        c.blit(img, CX - R, CY - R, -1, pal)
        for i in range(N):
            x, y = POS[i]
            m = SECTORS[i]
            c.text(x, y - 4, str(m), theme.WHITE if m == 0 else theme.BG, align="c")
        c.circle(CX, CY, 11, theme.PANEL)
        if self.done:
            c.text(CX, CY - 4, str(SECTORS[self.outcome.detail["idx"]]), theme.GOLD, align="c")

    def draw(self, c):
        a = self.rot + 270.0                           # при rot=0 стрелка сверху
        x0, y0 = _xy(a, R + 9)                         # снаружи обода
        x1, y1 = _xy(a, R + 1)                         # остриё к центру
        c.line(x0, y0, x1, y1, theme.GOLD)
        dx = 1 if abs(y1 - y0) > abs(x1 - x0) else 0
        dy = 0 if dx else 1
        c.line(x0 + dx, y0 + dy, x1 + dx, y1 + dy, theme.GOLD)
        c.circle(x0, y0, 3, theme.GOLD)


GAME = Roulette