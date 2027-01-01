# src/core/assets.py — .rgb: b"R5" + w:u16le + h:u16le + fmt:u8 + flags:u8, далее пиксели BE
import framebuf, struct


class Assets:
    def __init__(self, path="/assets/sprites", budget=24 * 1024):
        self.path = path; self.budget = budget
        self.cache = {}; self.order = []; self.used = 0; self.miss = set()

    def get(self, name):
        hit = self.cache.get(name)
        if hit is not None:
            self.order.remove(name); self.order.append(name)
            return hit[0]
        if name in self.miss:
            return None
        try:
            with open(self.path + "/" + name + ".rgb", "rb") as f:
                head = f.read(8)
                if len(head) != 8 or head[:2] != b"R5":
                    raise ValueError("bad header")
                wd, ht, fmt, _fl = struct.unpack("<HHBB", head[2:])
                data = f.read(wd * ht * 2)
            img = (data, wd, ht, framebuf.RGB565)
            self.cache[name] = (img, len(data))
            self.order.append(name); self.used += len(data)
            while self.used > self.budget and len(self.order) > 1:
                old = self.order.pop(0)
                self.used -= self.cache.pop(old)[1]
            return img
        except Exception as e:
            print("assets: нет", name, e)
            self.miss.add(name)
            return None

    def clear(self):
        self.cache.clear(); self.order = []; self.used = 0

    def mono(self, name):
        key = ("m1", name)
        hit = self.cache.get(key)
        if hit is not None:
            return hit[0]
        try:
            with open("/assets/qr/" + name + ".m1", "rb") as f:
                head = f.read(6)
                if head[:2] != b"M1":
                    raise ValueError("bad header")
                wd, ht = struct.unpack("<HH", head[2:])
                data = f.read(((wd + 7) // 8) * ht)
            img = (data, wd, ht, framebuf.MONO_HLSB)
            self.cache[key] = (img, len(data))
            return img
        except Exception as e:
            print("assets: нет", name, e)
            return None