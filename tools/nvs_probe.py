# Run file on device. Есть ли NVS на этой прошивке и сколько стоит запись.
import time
from hal.nvs import NVS

n = NVS("probe")
print("nvs available:", n.ok)
if n.ok:
    worst = 0
    total = 0
    for i in range(50):
        t = time.ticks_ms()
        ok = n.put_many((("bal", 1000 + i), ("peak", 2000),
                         ("bbal", 2000), ("bwin", 500), ("bstr", 3)))
        dt = time.ticks_diff(time.ticks_ms(), t)
        total += dt
        if dt > worst:
            worst = dt
        if not ok:
            break
    print("5 keys + commit: avg %.1f ms, worst %d ms" % (total / 50.0, worst))
    print("read back bal =", n.get("bal"))
    n.erase(("bal", "peak", "bbal", "bwin", "bstr"))
    print("erased, bal =", n.get("bal", -1))