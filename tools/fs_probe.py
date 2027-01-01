# Run file on device. Показывает файлы хранилища и хвост журналов.
import os
import config
from hal.display import ST7789
from hal.bus import Bus
from hal.sd import SD

d = ST7789(config.DISPLAY, config.PINS)
bus = Bus(d.spi, config.PINS, config.DISPLAY["baudrate"])
sd = SD(bus, config.PINS["sd_cs"])
print("mount:", sd.mount())
base = config.STORAGE["sd_dir"] if sd.card else config.STORAGE["dir"]
print("dir:", base)
try:
    print("files:", os.listdir(base))
except Exception as e:
    print("listdir fail", e)

for name in ("board.json", "stats.json", "settings.json", "profile.json",
             "rounds.log", "loans.log"):
    p = base + "/" + name
    try:
        size = os.stat(p)[6]
    except OSError:
        print("%-14s MISSING" % name)
        continue
    print("%-14s %d bytes" % (name, size))
    try:
        with open(p) as f:
            if name.endswith(".json"):
                print("   ", f.read(400))
            else:
                n = 0
                while True:
                    chunk = f.read(1024)
                    if not chunk:
                        break
                    n += chunk.count("\n")
                f.seek(size - 400 if size > 400 else 0)
                tail = f.read().split("\n")
                print("    lines:", n)
                for ln in tail[-3:]:
                    if ln:
                        print("   ", ln[:120])
    except Exception as e:
        print("    read fail", e)

sd.unmount()
print("done")