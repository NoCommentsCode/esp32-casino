# Run file on device. Проверяет именно слой Storage, а не сырые файлы.
import os, gc
import config
from hal.display import ST7789
from hal.bus import Bus
from hal.sd import SD
from services.storage import Storage

d = ST7789(config.DISPLAY, config.PINS)
bus = Bus(d.spi, config.PINS, config.DISPLAY["baudrate"])
sd = SD(bus, config.PINS["sd_cs"])
ok = sd.mount()
print("1. mount:", ok)

cfg = dict(config.STORAGE)
cfg["debug"] = True
st = Storage(cfg, bus, ok)
print("2. backend:", st.backend, "dir:", st.dir, "ok:", st.ok, "err:", st.last_err)

print("3. save simple:", st.save("probe", {"a": 1}))
print("   last_err:", st.last_err)
print("4. load back:", st.load("probe"))

print("5. append x3")
for i in range(3):
    st.append("probe", {"i": i})
print("   flush:", st.flush_journal(), "err:", st.last_err)

print("6. save big (stats-like):", st.save("probe2", {"games": {"slots": {"rounds": 3}}, "x": list(range(50))}))
print("   last_err:", st.last_err)

print("7. listdir:")
try:
    print("   ", os.listdir(st.dir))
except Exception as e:
    print("    fail", e)

print("8. raw write test:")
try:
    bus.sd()
    with open(st.dir + "/raw.txt", "w") as f:
        f.write("hello")
    bus.lcd()
    print("   raw ok")
except Exception as e:
    bus.lcd()
    print("   raw FAIL", e)

print("9. listdir again:", os.listdir(st.dir))
d.fill(theme_color := 0x001F)
print("10. lcd after storage ok, free", gc.mem_free())
sd.unmount()