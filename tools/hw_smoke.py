# Run file on device. All output ASCII.
import gc, time
import config
from hal.display import ST7789
from hal.renderer import Renderer
from hal.encoder import Encoder
from core.events import NAMES
from ui import theme

gc.collect()
print("=== HW SMOKE v2 === free heap:", gc.mem_free())
d = ST7789(config.DISPLAY, config.PINS)
r = Renderer(d, config.DISPLAY["bands"], theme.BG)


class Bars:
    def draw_static(self, c):
        c.fill(theme.BG)
        cols = (("RED", theme.RED), ("GREEN", theme.GREEN), ("BLUE", theme.rgb(40, 80, 255)),
                ("GOLD", theme.GOLD), ("WHITE", theme.WHITE), ("CYAN", theme.CYAN))
        for i, (name, col) in enumerate(cols):
            y = 8 + i * 36
            c.fill_rect(8, y, 120, 30, col)
            c.text(136, y + 11, name, theme.WHITE)
    def draw(self, c): pass


r.redraw(); r.render(Bars())
print("bars via renderer: expect RED GREEN BLUE GOLD WHITE CYAN")
time.sleep_ms(2500)

for name, col in (("RED", theme.RED), ("GREEN", theme.GREEN), ("BLUE", theme.rgb(40, 80, 255))):
    t = time.ticks_ms(); d.fill(col)
    print("display.fill %-6s %d ms" % (name, time.ticks_diff(time.ticks_ms(), t)))
    time.sleep_ms(800)


class Bench:
    def __init__(self): self.t = 0
    def draw_static(self, c): pass
    def draw(self, c):
        c.fill(theme.BG)
        c.fill_rect((self.t // 4) % 200, 100, 40, 40, theme.GOLD)
        c.text(120, 20, "BENCH", theme.WHITE, scale=2, align="c")


b = Bench(); r.redraw()
total = 0; n = 120
for i in range(n):
    b.t += 16
    t = time.ticks_ms(); r.render(b); total += time.ticks_diff(time.ticks_ms(), t)
print("render avg %.2f ms/frame, bands=%d" % (total / n, config.DISPLAY["bands"]))

enc = Encoder(config.PINS, config.INPUT)
print("encoder idle A,B,SW =", enc.levels(), "(expect (1, 1, 1))")
print("TURN KNOB AND PRESS BUTTON FOR 15 SECONDS...")
t0 = time.ticks_ms(); cnt = 0
while time.ticks_diff(time.ticks_ms(), t0) < 15000:
    for ev in enc.poll():
        print("event:", NAMES[ev.kind], "mod:", ev.mod, "levels:", enc.levels())
        cnt += 1
    time.sleep_ms(5)
print("events:", cnt, "raw_edges:", enc.raw_edges)
print("=== DONE === free heap:", gc.mem_free())