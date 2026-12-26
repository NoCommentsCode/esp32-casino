import time
import config
from hal.encoder import Encoder
from core.events import NAMES

enc = Encoder(config.PINS, config.INPUT)
print("idle:", enc.levels())
print("30 s: short click / hold 1 s / hold+rotate. LONG must appear at press_ms ~700-750.")
t0 = time.ticks_ms()
while time.ticks_diff(time.ticks_ms(), t0) < 30000:
    for ev in enc.poll():
        print("%6d ms  %-6s mod=%d  press_ms=%d" %
              (time.ticks_diff(time.ticks_ms(), t0), NAMES[ev.kind], ev.mod, enc.press_ms()))
    time.sleep_ms(5)