import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from services.storage import Storage
from services.stats import Stats
from games.base import Outcome

d = tempfile.mkdtemp()
st = Storage({"dir": d, "use_sd": False})
s = Stats(st, flush_every=3)
bal = 1000
for i, pay in enumerate((250, 0, 100, 0, 0, 500)):
    o = Outcome(100, pay)
    bal += pay - 100
    s.record("slots", o, bal)
s.flush()
print(s.data["rounds"], s.data["best_win"], s.data["best_streak"], s.data["best_balance"])
s2 = Stats(st)
print("после перезагрузки:", s2.data["rounds"], s2.data["best_win"])
assert s2.data["rounds"] == 6 and s2.data["best_win"] == 400
assert s2.data["best_streak"] == 1
print("OK")