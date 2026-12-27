# Run file on device. Примитивы с GC и без GC + разбор кадра рулетки.
import gc, time
from array import array
import config
from hal.display import ST7789
from hal.renderer import Renderer
from core.rng import Rng
from ui import theme

d = ST7789(config.DISPLAY, config.PINS)
r = Renderer(d, config.DISPLAY["bands"], theme.BG)
c = r.canvas
c.bind(r.fb, 60, r.buf, 240)


def timeit(fn, n):
    t = time.ticks_ms()
    for _ in range(n):
        fn()
    return 1000.0 * time.ticks_diff(time.ticks_ms(), t) / n


def bench(name, fn, n=200):
    gc.collect()
    on = timeit(fn, n)
    off = -1.0
    gc.collect()
    gc.disable()
    try:
        off = timeit(fn, max(10, n // 4))
    except MemoryError:
        off = -1.0
    finally:
        gc.enable()
        gc.collect()
    txt = ("%7.1f us" % off) if off >= 0 else " n/a (mem)"
    print("%-22s gc-on %7.1f us   gc-off %s" % (name, on, txt))


sq = array('h', [100, 70, 150, 95, 135, 165, 85, 150])
bench("poly fill quad", lambda: c.poly(sq, theme.RED, True))
bench("poly outline quad", lambda: c.poly(sq, theme.RED, False))
bench("fill_rect 40x40", lambda: c.fill_rect(100, 80, 40, 40, theme.RED))
bench("circle r20 fill", lambda: c.circle(120, 100, 20, theme.RED), 100)
bench("line 50px", lambda: c.line(80, 80, 130, 130, theme.RED))
bench("text 2 chars", lambda: c.text(100, 90, "10", theme.WHITE))

from games.roulette import Roulette, _RIM
from services.wallet import Wallet


class Buzz:
    def beep(self, *a, **k): pass
    def play(self, *a, **k): pass


class Ctx:
    def __init__(self):
        self.wallet = Wallet(config.ECONOMY)
        self.pick = {}
        self.rng = Rng(1)
        self.buzzer = Buzz()
        self.renderer = r
        self.canvas = c
    def redraw(self): pass
    def invalidate(self, *a): pass


bench("rim 24-gon FILL", lambda: c.poly(_RIM, theme.GOLD_D, True), 50)
bench("rim 24-gon OUTLINE", lambda: c.poly(_RIM, theme.GOLD_D, False), 50)

ctx = Ctx()
g = Roulette(ctx)
g.start(10)


class S:
    def draw_static(self, cc): g.draw_bg(cc)
    def draw(self, cc): g.draw(cc)


s = S()
bench("roulette draw_bg", lambda: g.draw_bg(c), 100)
bench("roulette draw", lambda: g.draw(c), 100)


def frame():
    r.redraw()
    r.render(s)


bench("full render 4 bands", frame, 30)

gc.collect()
t = time.ticks_ms()
for i in range(60):
    g.update(40)
    r.render(s)
print("spin frame avg %.1f ms" % (time.ticks_diff(time.ticks_ms(), t) / 60.0))
gc.collect()
t = time.ticks_ms(); gc.collect()
print("gc.collect() %d ms, free %d" % (time.ticks_diff(time.ticks_ms(), t), gc.mem_free()))