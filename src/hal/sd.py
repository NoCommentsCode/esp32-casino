import os
from machine import Pin


def _driver():
    try:
        from hal.sdcard import SDCard
    except ImportError:
        from sdcard import SDCard
    return SDCard


class SD:
    def __init__(self, bus, cs_pin, mount="/sd"):
        self.bus = bus
        self.point = mount
        self.card = None
        self.sectors = 0
        self.cs = Pin(cs_pin, Pin.OUT, value=1)

    def mount(self):
        if self.card is not None:
            return True
        try:
            os.umount(self.point)       # снимаем挂载 от прошлого запуска
        except Exception:
            pass
        base = _driver()
        kw = self.bus.kw

        class Shared(base):
            def init_spi(self, baudrate):
                self.spi.init(baudrate=baudrate, phase=0, polarity=0, **kw)

        self.bus.sd()
        try:
            self.card = Shared(self.bus.spi, self.cs, self.bus.sd_baud)
            self.sectors = self.card.ioctl(4, 0)
            try:
                vfs = os.VfsFat
            except AttributeError:
                import vfs as _v
                vfs = _v.VfsFat
            os.mount(vfs(self.card), self.point)
            return True
        except Exception as e:
            print("sd: mount fail", e)
            self.card = None
            return False
        finally:
            self.bus.lcd()

    def unmount(self):
        if self.card is None:
            return
        try:
            os.umount(self.point)
        except Exception:
            pass
        self.card = None

    def size_mb(self):
        return self.sectors * 512 // (1024 * 1024)