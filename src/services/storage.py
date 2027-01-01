# Фасад хранения: JSON-файлы, атомарная запись, журнал append-only, деградация.
import json
import os


class Storage:
    def __init__(self, cfg, bus=None, sd_ok=False):
        self.bus = bus if (cfg.get("use_sd") and sd_ok) else None
        self.dir = cfg["sd_dir"] if self.bus else cfg["dir"]
        self.backend = "sd" if self.bus else "flash"
        self.journal_buf = cfg.get("journal_buf", 64)
        self.debug = cfg.get("debug", False)
        self.ok = True
        self.last_err = None
        self._buf = []
        try:
            self._io(lambda: os.mkdir(self.dir))
        except OSError:
            pass                            # каталог уже есть
        except Exception as e:
            self.last_err = "mkdir: %s" % e
            self.ok = False
            print("storage: mkdir fail", e)

    def _io(self, fn):
        if self.bus is None:
            return fn()
        self.bus.sd()
        try:
            return fn()
        finally:
            self.bus.lcd()

    def path(self, name):
        return self.dir + "/" + name + ".json"

    def load(self, name, default=None):
        def work():
            with open(self.path(name)) as f:
                return json.load(f)
        try:
            return self._io(work)
        except Exception:
            return {} if default is None else default

    def save(self, name, obj):
        def work():
            p = self.path(name)
            t = p + ".tmp"
            with open(t, "w") as f:
                json.dump(obj, f)
            try:
                os.remove(p)
            except OSError:
                pass
            os.rename(t, p)
            return True
        try:
            r = self._io(work)
            if self.debug:
                print("storage: save", name, "ok")
            return r
        except Exception as e:
            self.last_err = "%s: %s" % (name, e)
            print("storage: save FAIL", name, e)
            return False                    # ok не трогаем: пробуем снова

    def append(self, name, obj):
        self._buf.append((name, obj))
        if len(self._buf) >= self.journal_buf:
            self.flush_journal()

    def flush_journal(self):
        if not self._buf:
            return True
        buf = self._buf
        self._buf = []

        def work():
            for name, obj in buf:
                p = self.dir + "/" + name + ".log"
                try:
                    if os.stat(p)[6] > 65536:
                        try:
                            os.remove(p + ".1")
                        except OSError:
                            pass
                        os.rename(p, p + ".1")
                except OSError:
                    pass
                with open(p, "a") as f:
                    f.write(json.dumps(obj) + "\n")
            return True
        try:
            r = self._io(work)
            if self.debug:
                print("storage: journal", len(buf), "ok")
            return r
        except Exception as e:
            self.last_err = "journal: %s" % e
            print("storage: journal FAIL", e)
            self._buf = buf + self._buf     # не теряем события
            return False

    def wipe(self):
        def work():
            for n in ("settings", "profile", "stats", "loans", "board"):
                try:
                    os.remove(self.path(n))
                except OSError:
                    pass
        try:
            self._io(work)
        except Exception as e:
            print("storage: wipe fail", e)