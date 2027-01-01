# Фасад хранения: JSON-файлы, атомарная запись, журнал append-only, деградация.
import json
import os


class Storage:
    def __init__(self, cfg, bus=None, sd_ok=False):
        self.bus = bus if (cfg.get("use_sd") and sd_ok) else None
        self.dir = cfg["sd_dir"] if self.bus else cfg["dir"]
        self.ok = True
        self._buf = []
        self.backend = "sd" if self.bus else "flash"
        try:
            self._io(lambda: os.mkdir(self.dir))
        except OSError:
            pass                            # каталог уже есть
        except Exception as e:
            print("storage: mkdir fail", e)
            self.ok = False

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
        if not self.ok:
            return False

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
            return self._io(work)
        except Exception as e:
            print("storage: save fail", name, e)
            self.ok = False
            return False

    def append(self, name, obj):
        self._buf.append((name, obj))
        if len(self._buf) >= 8:
            self.flush_journal()

    def flush_journal(self):
        if not self._buf:
            return
        buf = self._buf
        self._buf = []

        def work():
            for name, obj in buf:
                with open(self.dir + "/" + name + ".log", "a") as f:
                    f.write(json.dumps(obj) + "\n")
        try:
            self._io(work)
        except Exception as e:
            print("storage: journal fail", e)
            self.ok = False

    def wipe(self):
        def work():
            for n in ("settings", "profile", "stats", "loans"):
                try:
                    os.remove(self.path(n))
                except OSError:
                    pass
        self._io(work)

    def tail(self, name, limit=30, window=4096):
        """Последние limit целых записей журнала; файл целиком не читаем."""
        path = self.dir + "/" + name + ".log"

        def work():
            with open(path, "rb") as f:
                f.seek(0, 2)
                size = f.tell()
                start = size - window if size > window else 0
                f.seek(start)
                data = f.read(size - start)
            lines = data.split(b"\n")
            if start:
                lines = lines[1:]           # первая строка может быть обрезана
            out = []
            for ln in lines:
                if not ln.strip():
                    continue
                try:
                    out.append(json.loads(ln))
                except Exception:
                    pass                    # недописанная строка после сбоя питания
            return out[-limit:]
        try:
            return self._io(work)
        except Exception:
            return []