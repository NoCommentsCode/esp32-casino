# Run file on device. Меряет примитивы и разбор кадра рулетки.
import gc, time
from array import array
import config
from hal.display import ST7789
from hal.renderer import Renderer
from ui import theme

d = ST7789(config.DISPLAY, config.PINS)
r = Renderer(d, config.DISPLAY["bands"], theme.BG)
c = r.canvas
c.bind(r.fb, 60, r.buf, 240)


def bench(name, fn, n=200):
    gc.collect()
    t = time.ticks_ms()
    for _ in range(n):
        fn()
    dt = time.ticks_diff(time.ticks_ms(), t)
    print("%-24s %7.1f us/op" % (name, 1000.0 * dt / n))


sq = array('h', [100, 70, 150, 95, 135, 165, 85, 150])
bench("poly fill quad", lambda: c.poly(sq, theme.RED, True))
bench("poly outline quad", lambda: c.poly(sq, theme.RED, False))
bench("fill_rect 40x40", lambda: c.fill_rect(100, 80, 40, 40, theme.RED))
bench("circle r20 fill", lambda: c.circle(120, 100, 20, theme.RED))
bench("line 50px", lambda: c.line(80, 80, 130, 130, theme.RED))
bench("text 2 chars", lambda: c.text(100, 90, "10", theme.WHITE))

from ui import rottext
rottext.warm(("0", "1", "2", "3", "5", "10"))
spr = rottext.get("10", 90)
bench("mono blit 24x24", lambda: c.mono(spr, 100, 90, theme.WHITE))

from games.roulette import Roulette
from services.wallet import Wallet


class Ctx:
    def __init__(self):
        self.wallet = Wallet(config.ECONOMY); self.pick = {}
        self.rng = None
        self.renderer = r; self.canvas = c
        self.buzzer = self
    def beep(self, *a, **k): pass
    def play(self, *a, **k): pass
    def redraw(self): pass
    def invalidate(self, *a): pass


import random
class Rng:
    def __init__(self): self._r = random.Random(1)
    def pick_weighted(self, items, weights):
        x = self._r.random() * sum(weights); acc = 0
        for it, wt in zip(items, weights):
            acc += wt
            if x < acc: return it
        return items[-1]

ctx = Ctx(); ctx.rng = Rng()
g = Roulette(ctx); g.start(10)


class S:
    def draw_static(self, cc): g.draw_bg(cc)
    def draw(self, cc): g.draw(cc)


s = S()
bench("roulette draw_bg", lambda: g.draw_bg(c), 100)
bench("roulette draw", lambda: g.draw(c), 100)
r.redraw()
bench("full render (4 bands)", lambda: (r.redraw(), r.render(s)), 30)
t = time.ticks_ms()
for i in range(60):
    g.update(40); r.render(s)
print("spin frame avg %.1f ms" % (time.ticks_diff(time.ticks_ms(), t) / 60.0))
gc.collect()
t = time.ticks_ms(); gc.collect()
print("gc.collect() %d ms, free %d" % (time.ticks_diff(time.ticks_ms(), t), gc.mem_free()))