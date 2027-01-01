# Один SPI на дисплей и SD. Пины передаём явно при каждом init: иначе порт
# может сбросить их к дефолтным, и дисплей отвалится.
from machine import Pin


class Bus:
    def __init__(self, spi, pins, lcd_baud=40_000_000, sd_baud=1_320_000):
        self.spi = spi
        self.kw = {"sck": Pin(pins["sck"]),
                   "mosi": Pin(pins["mosi"]),
                   "miso": Pin(pins["miso"])}
        self.lcd_baud = lcd_baud
        self.sd_baud = sd_baud
        self.mode = "lcd"

    def _set(self, baud):
        self.spi.init(baudrate=baud, polarity=0, phase=0, **self.kw)

    def lcd(self):
        if self.mode != "lcd":
            self._set(self.lcd_baud)
            self.mode = "lcd"

    def sd(self):
        if self.mode != "sd":
            self._set(self.sd_baud)
            self.mode = "sd"