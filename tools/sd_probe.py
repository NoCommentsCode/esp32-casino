# Run file on device. Проверяет карту и возврат шины к дисплею.
import gc, time, os
import config
from machine import Pin
from hal.display import ST7789
from hal.bus import Bus
from hal.sd import SD
from ui import theme

d = ST7789(config.DISPLAY, config.PINS)
d.fill(theme.BLUE if hasattr(theme, "BLUE") else theme.CYAN)
print("1. lcd ok, free", gc.mem_free())

bus = Bus(d.spi, config.PINS, config.DISPLAY["baudrate"])
sd = SD(bus, config.PINS["sd_cs"])
t = time.ticks_ms()
ok = sd.mount()
print("2. mount", ok, "in", time.ticks_diff(time.ticks_ms(), t), "ms")
if not ok:
    print("   проверь питание, CS, длину проводов; см. заметку про GPIO9")
    raise SystemExit

print("3. size", sd.size_mb(), "MB")
os.mkdir("/sd/probe") if "probe" not in os.listdir("/sd") else None
p = "/sd/probe/t.bin"
blob = bytes(1024)
t = time.ticks_ms()
with open(p, "wb") as f:
    for _ in range(64):
        f.write(blob)
dt = time.ticks_diff(time.ticks_ms(), t)
print("4. write 64 KB in %d ms (%.1f KB/s)" % (dt, 64000.0 / max(1, dt)))
t = time.ticks_ms()
with open(p, "rb") as f:
    n = len(f.read())
print("   read %d bytes in %d ms" % (n, time.ticks_diff(time.ticks_ms(), t)))
os.remove(p)

d.fill(theme.RED)
time.sleep_ms(400)
d.fill(theme.GREEN)
print("5. lcd после SD — если цвета сменились, шина возвращается корректно")

t = time.ticks_ms()
with open("/sd/probe/lat.bin", "wb") as f:
    f.write(blob)
print("6. одиночная запись 1 KB: %d ms" % time.ticks_diff(time.ticks_ms(), t))
os.remove("/sd/probe/lat.bin")
sd.unmount()
print("7. unmount ok, free", gc.mem_free())