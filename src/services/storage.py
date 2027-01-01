# Фасад хранения: JSON-файлы, атомарная запись, деградация при отсутствии носителя.
import json
import os


class Storage:
    def __init__(self, cfg):
        self.dir = cfg["sd_dir"] if cfg.get("use_sd") else cfg["dir"]
        self.ok = True
        try:
            os.mkdir(self.dir)
        except OSError:
            pass                            # каталог уже есть
        except Exception as e:
            print("storage: mkdir fail", e)
            self.ok = False

    def path(self, name):
        return self.dir + "/" + name + ".json"

    def load(self, name, default=None):
        try:
            with open(self.path(name)) as f:
                return json.load(f)
        except Exception:
            return {} if default is None else default

    def save(self, name, obj):
        if not self.ok:
            return False
        p = self.path(name)
        t = p + ".tmp"
        try:
            with open(t, "w") as f:
                json.dump(obj, f)
            try:
                os.remove(p)
            except OSError:
                pass
            os.rename(t, p)
            return True
        except Exception as e:
            print("storage: save fail", name, e)
            self.ok = False
            return False

    def wipe(self):
        for n in ("settings", "profile", "stats", "loans"):
            try:
                os.remove(self.path(n))
            except OSError:
                pass