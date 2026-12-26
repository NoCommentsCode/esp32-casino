# src/hal/buzzer.py — неблокирующий бузер, update(dt) вызывает App.
from machine import Pin, PWM


class Buzzer:
    def __init__(self, pin, enabled=True, passive=True, duty=512):
        self.enabled = enabled and pin >= 0
        self.passive = passive; self.duty = duty
        self.pwm = None; self.queue = []; self.left = 0
        if self.enabled:
            self.pwm = PWM(Pin(pin), freq=2000, duty_u16=0)

    def _on(self, freq):
        if not self.pwm: return
        if self.passive:
            self.pwm.freq(int(freq)); self.pwm.duty_u16(self.duty)
        else:
            self.pwm.duty_u16(32768)

    def _off(self):
        if self.pwm: self.pwm.duty_u16(0)

    def beep(self, freq=1200, ms=60, gap=20):
        if self.enabled:
            self.queue.append((freq, ms)); self.queue.append((0, gap))

    def play(self, notes):
        for n in notes:
            self.beep(*n)

    def stop(self):
        self.queue = []; self.left = 0; self._off()

    def update(self, dt):
        if not self.enabled: return
        self.left -= dt
        while self.left <= 0:
            if not self.queue:
                self._off(); self.left = 50; return
            freq, ms = self.queue.pop(0)
            if freq: self._on(freq)
            else: self._off()
            self.left += ms