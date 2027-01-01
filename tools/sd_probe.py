# Run file on device. Карта + возврат шины к дисплею.
import gc, time, os
import config
from hal.display import ST7789
from hal.bus import Bus
from hal.sd import SD
from ui import theme

d = ST7789(config.DISPLAY, config.PINS)
d.fill(theme.CYAN)
print("1. lcd ok, free", gc.mem_free())

bus = Bus(d.spi, config.PINS, config.DISPLAY["baudrate"])
sd = SD(bus, config.PINS["sd_cs"])
t = time.ticks_ms()
ok = sd.mount()
print("2. mount", ok, "in", time.ticks_diff(time.ticks_ms(), t), "ms")
if not ok:
    raise SystemExit

try:
    print("3. size", sd.size_mb(), "MB, free", gc.mem_free())
    if "probe" not in os.listdir("/sd"):
        os.mkdir("/sd/probe")
    p = "/sd/probe/t.bin"
    blob = bytes(1024)
    t = time.ticks_ms()
    with open(p, "wb") as f:
        for _ in range(64):
            f.write(blob)
    dt = time.ticks_diff(time.ticks_ms(), t)
    print("4. write 64 KB in %d ms (%.1f KB/s)" % (dt, 64000.0 / max(1, dt)))

    t = time.ticks_ms()
    n = 0
    with open(p, "rb") as f:
        while True:
            chunk = f.read(1024)        # чанками, не целиком
            if not chunk:
                break
            n += len(chunk)
    print("   read %d bytes in %d ms" % (n, time.ticks_diff(time.ticks_ms(), t)))
    os.remove(p)

    d.fill(theme.RED)
    time.sleep_ms(300)
    d.fill(theme.GREEN)
    print("5. lcd после SD: цвета сменились — шина возвращается")

    worst = 0
    for i in range(20):
        t = time.ticks_ms()
        with open("/sd/probe/lat.bin", "wb") as f:
            f.write(blob)
        dt = time.ticks_diff(time.ticks_ms(), t)
        if dt > worst:
            worst = dt
    os.remove("/sd/probe/lat.bin")
    print("6. запись 1 KB: худшая из 20 = %d ms" % worst)
finally:
    sd.unmount()
    print("7. unmount, free", gc.mem_free())