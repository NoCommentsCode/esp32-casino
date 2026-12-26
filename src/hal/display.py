# ST7789 240x240, только запись. Байт-свап цветов делается в theme/ассетах, не здесь.
from machine import Pin, SPI, PWM
import time

_ROT = (0x00, 0x60, 0xC0, 0xA0)   # MADCTL для поворотов квадратной панели


class ST7789:
    def __init__(self, cfg, pins):
        self.w = cfg["width"]; self.h = cfg["height"]
        self.xs = cfg["xstart"]; self.ys = cfg["ystart"]
        self.cs = Pin(pins["cs"], Pin.OUT, value=1) if pins["cs"] >= 0 else None
        self.dc = Pin(pins["dc"], Pin.OUT, value=0)
        self.rst = Pin(pins["rst"], Pin.OUT, value=1)
        kw = {"baudrate": cfg["baudrate"], "polarity": 0, "phase": 0,
              "sck": Pin(pins["sck"]), "mosi": Pin(pins["mosi"])}
        if pins.get("miso", -1) >= 0:
            kw["miso"] = Pin(pins["miso"])
        self.spi = SPI(cfg["spi_id"], **kw)
        self.bl = PWM(Pin(pins["bl"]), freq=1000, duty_u16=0) if pins["bl"] >= 0 else None
        self._c = bytearray(1); self._w4 = bytearray(4)
        self.hard_reset(); self.init(cfg); self.backlight(cfg["backlight"])

    def hard_reset(self):
        self.rst(1); time.sleep_ms(20)
        self.rst(0); time.sleep_ms(20)
        self.rst(1); time.sleep_ms(150)

    def cmd(self, c, data=None):
        self._c[0] = c
        if self.cs: self.cs(0)
        self.dc(0); self.spi.write(self._c)
        if data is not None:
            self.dc(1); self.spi.write(data)
        if self.cs: self.cs(1)

    def init(self, cfg):
        self.cmd(0x01); time.sleep_ms(150)                  # SWRESET
        self.cmd(0x11); time.sleep_ms(120)                  # SLPOUT
        self.cmd(0x36, bytes([_ROT[cfg["rotation"] & 3]]))  # MADCTL
        self.cmd(0x3A, b"\x55")                             # COLMOD 16 бит
        self.cmd(0xB2, b"\x0c\x0c\x00\x33\x33")             # PORCTRL
        self.cmd(0xB7, b"\x35")                             # GCTRL
        self.cmd(0xBB, b"\x19")                             # VCOMS
        self.cmd(0xC0, b"\x2c")                             # LCMCTRL
        self.cmd(0xC2, b"\x01")                             # VDVVRHEN
        self.cmd(0xC3, b"\x12")                             # VRHS
        self.cmd(0xC4, b"\x20")                             # VDVS
        self.cmd(0xC6, b"\x0f")                             # 60 Hz
        self.cmd(0xD0, b"\xa4\xa1")                         # PWCTRL1
        self.cmd(0x21 if cfg["invert"] else 0x20)           # INVON / INVOFF
        self.cmd(0x13); time.sleep_ms(10)                   # NORON
        self.cmd(0x29); time.sleep_ms(20)                   # DISPON

    def backlight(self, percent):
        if self.bl:
            self.bl.duty_u16(int(65535 * max(0, min(100, percent)) / 100))

    def set_window(self, x0, y0, x1, y1):
        w4 = self._w4
        x0 += self.xs; x1 += self.xs; y0 += self.ys; y1 += self.ys
        w4[0] = x0 >> 8; w4[1] = x0 & 0xFF; w4[2] = x1 >> 8; w4[3] = x1 & 0xFF
        self.cmd(0x2A, w4)
        w4[0] = y0 >> 8; w4[1] = y0 & 0xFF; w4[2] = y1 >> 8; w4[3] = y1 & 0xFF
        self.cmd(0x2B, w4)

    def begin_ram(self, x0, y0, x1, y1):
        self.set_window(x0, y0, x1, y1)
        self.cmd(0x2C)                                      # RAMWR
        if self.cs: self.cs(0)
        self.dc(1)

    def push(self, mv):
        self.spi.write(mv)

    def end_ram(self):
        if self.cs: self.cs(1)

    def fill(self, col):
        self.begin_ram(0, 0, self.w - 1, self.h - 1)
        row = bytearray(self.w * 2)
        lo, hi = col & 0xFF, col >> 8      # было: hi, lo = col >> 8, col & 0xFF
        for i in range(0, len(row), 2):
            row[i] = lo; row[i + 1] = hi   # было: row[i] = hi; row[i+1] = lo
        for _ in range(self.h):
            self.push(row)
        self.end_ram()