# KY-040: квадратура на IRQ (в IRQ только целые числа), кнопка опросом с антидребезгом.
from machine import Pin
import time
from core.events import Event, EV_LEFT, EV_RIGHT, EV_CLICK, EV_LONG

_TBL = (0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0)


class Encoder:
    def __init__(self, pins, cfg):
        self.a = Pin(pins["enc_a"], Pin.IN, Pin.PULL_UP)
        self.b = Pin(pins["enc_b"], Pin.IN, Pin.PULL_UP)
        self.sw = Pin(pins["enc_sw"], Pin.IN, Pin.PULL_UP)
        self.invert = cfg.get("invert_dir", False)
        self.long_ms = cfg.get("long_ms", 700)
        self.debounce = cfg.get("debounce_ms", 3)
        self.per_detent = cfg.get("enc_steps", 4)
        self._state = (self.a.value() << 1) | self.b.value()
        self._acc = 0
        self._steps = 0
        self.held = False
        self._sw_last = self.sw.value()
        self._raw = self._sw_last
        self._raw_t = time.ticks_ms()
        self._press_t = self._raw_t
        self._long_done = False
        self._mod_used = False
        self.raw_edges = 0
        self.a.irq(trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING, handler=self._irq)
        self.b.irq(trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING, handler=self._irq)
        self.accel = cfg.get("accel", 3)

    def _irq(self, pin):
        s = (self.a.value() << 1) | self.b.value()
        d = _TBL[(self._state << 2) | s]
        self._state = s
        self.raw_edges += 1
        if d:
            self._acc += d
            if self._acc >= self.per_detent:
                self._acc = 0
                if self._steps < 32: self._steps += 1
            elif self._acc <= -self.per_detent:
                self._acc = 0
                if self._steps > -32: self._steps -= 1

    def levels(self):
        return (self.a.value(), self.b.value(), self.sw.value())

    def press_ms(self):
        return time.ticks_diff(time.ticks_ms(), self._press_t) if self._sw_last == 0 else 0

    def poll(self):
        evs = []
        fast = abs(self._steps) >= self.accel
        while self._steps:
            if self._steps > 0:
                self._steps -= 1; d = 1
            else:
                self._steps += 1; d = -1
            if self.invert: d = -d
            if self.held: self._mod_used = True
            evs.append(Event(EV_RIGHT if d > 0 else EV_LEFT, self.held, fast))
        v = self.sw.value()
        now = time.ticks_ms()
        if v != self._raw:
            self._raw = v; self._raw_t = now
            self.held = (v == 0)                  # модификатор доступен сразу
            if v == 0 and self._sw_last == 1:     # новое нажатие, а не дребезг
                self._press_t = now
                self._long_done = False
                self._mod_used = False
        elif v != self._sw_last and time.ticks_diff(now, self._raw_t) >= self.debounce:
            self._sw_last = v
            if v == 0:
                self.held = True
            else:
                self.held = False
                if not self._long_done and not self._mod_used:
                    evs.append(Event(EV_CLICK))
        if (self._sw_last == 0 and self.held and not self._long_done
                and not self._mod_used
                and time.ticks_diff(now, self._press_t) >= self.long_ms):
            self._long_done = True
            evs.append(Event(EV_LONG, True))
        return evs