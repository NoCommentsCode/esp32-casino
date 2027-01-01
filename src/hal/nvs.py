# Мелкое критичное состояние: баланс, рекорды. Быстро, wear-leveling, вне шины SD.
try:
    import esp32
    _HAVE = hasattr(esp32, "NVS")
except ImportError:
    _HAVE = False


class NVS:
    def __init__(self, ns="casino"):
        self.ok = _HAVE
        self.n = None
        if self.ok:
            try:
                self.n = esp32.NVS(ns)
            except Exception as e:
                print("nvs: init fail", e)
                self.ok = False

    def get(self, key, default=0):
        if not self.ok:
            return default
        try:
            return self.n.get_i32(key)
        except OSError:
            return default                  # ключа ещё нет
        except Exception as e:
            print("nvs: get fail", key, e)
            return default

    def put_many(self, items):
        if not self.ok:
            return False
        try:
            for k, v in items:
                self.n.set_i32(k, int(v))
            self.n.commit()                 # один коммит на вызов
            return True
        except Exception as e:
            print("nvs: put fail", e)
            self.ok = False
            return False

    def erase(self, keys):
        if not self.ok:
            return
        try:
            for k in keys:
                try:
                    self.n.erase_key(k)
                except OSError:
                    pass
            self.n.commit()
        except Exception as e:
            print("nvs: erase fail", e)