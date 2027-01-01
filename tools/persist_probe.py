# Run file on device. Раунды -> persist, как в игре, но с печатью каждого шага.
import config
from hal.display import ST7789
from hal.bus import Bus
from hal.sd import SD
from services.storage import Storage
from services.stats import Stats
from games.base import Outcome

d = ST7789(config.DISPLAY, config.PINS)
bus = Bus(d.spi, config.PINS, config.DISPLAY["baudrate"])
sd = SD(bus, config.PINS["sd_cs"])
ok = sd.mount()
cfg = dict(config.STORAGE)
cfg["debug"] = True
cfg["journal_buf"] = 4
st = Storage(cfg, bus, ok)
s = Stats(st, cfg["flush_every"])
print("1. backend", st.backend, "flush_every", s.flush_every, "dirty", s._dirty)

bal = 1000
for i in range(6):
    o = Outcome(100, 250 if i % 2 else 0)
    bal += o.payout - o.bet
    s.record("slots", o, bal)
    st.append("rounds", {"g": "slots", "b": o.bet, "p": o.payout, "bal": bal})
    print("   round %d: dirty=%d journal=%d" % (i + 1, s._dirty, len(st._buf)))

print("2. persist-like:")
print("   stats.flush ->", s.flush())
print("   journal flush ->", st.flush_journal())
print("3. reload check:")
s2 = Stats(st, cfg["flush_every"])
print("   rounds in file:", s2.data["rounds"], "best_win:", s2.data["best_win"])
import os
print("4. files:", os.listdir(st.dir))
sd.unmount()