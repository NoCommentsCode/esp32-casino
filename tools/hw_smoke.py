# tools/hw_smoke.py — запускать НА ПЛАТЕ: Pymakr -> правый клик по файлу -> Run file on device
import gc, time
import config
from machine import Pin
from hal.display import ST7789
from hal.renderer import Renderer
from hal.buzzer import Buzzer
from ui import theme

gc.collect()
print("=== HW SMOKE === free heap:", gc.mem_free())

d = ST7789(config.DISPLAY, config.PINS)
for name, col in (("RED", theme.RED), ("GREEN", theme.GREEN),
                  ("BLUE", theme.rgb(40, 80, 255)), ("WHITE", theme.WHITE), ("BG", theme.BG)):
    t = time.ticks_ms(); d.fill(col)
    print("fill %-6s %d ms" % (name, time.ticks_diff(time.ticks_ms(), t)))
    time.sleep_ms(350)


class Bench:
    def __init__(self): self.t = 0
    def draw_static(self, c): pass
    def draw(self, c):
        c.fill(theme.BG)
        c.fill_rect((self.t // 4) % 200, 100, 40, 40, theme.GOLD)
        c.text(120, 20, "BENCH", theme.WHITE, scale=2, align="c")


r = Renderer(d, config.DISPLAY["bands"], theme.BG)
b = Bench(); r.redraw()
total = 0; n = 120
for i in range(n):
    b.t += 16
    t = time.ticks_ms(); r.render(b); total += time.ticks_diff(time.ticks_ms(), t)
print("render: avg %.2f ms/frame, bands=%d" % (total / n, config.DISPLAY["bands"]))

bz = Buzzer(config.PINS["buzzer"], config.AUDIO["enabled"],
            config.AUDIO["passive"], config.AUDIO["duty"])
bz.play(((1000, 80, 40), (1500, 80, 40), (2000, 120, 0)))
for _ in range(30):
    bz.update(16); time.sleep_ms(16)

a = Pin(config.PINS["enc_a"], Pin.IN, Pin.PULL_UP)
bb = Pin(config.PINS["enc_b"], Pin.IN, Pin.PULL_UP)
sw = Pin(config.PINS["enc_sw"], Pin.IN, Pin.PULL_UP)
print("крути энкодер и жми кнопку 8 секунд...")
last = (a.value(), bb.value()); changes = 0; presses = 0
t0 = time.ticks_ms()
while time.ticks_diff(time.ticks_ms(), t0) < 8000:
    cur = (a.value(), bb.value())
    if cur != last: changes += 1; last = cur
    if sw.value() == 0: presses += 1
    time.sleep_ms(2)
print("encoder: переходов %d, отсчётов нажатия %d" % (changes, presses))
print("=== DONE === free heap:", gc.mem_free())