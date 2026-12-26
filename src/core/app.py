# src/core/app.py
import gc, sys, time, io
import config
from hal.display import ST7789
from hal.renderer import Renderer
from hal.buzzer import Buzzer
from core.assets import Assets
from core.rng import Rng
from core.scene import Ctx
from ui import theme


class _Crash:
    def __init__(self, lines): self.lines = lines
    def draw_static(self, c): pass
    def draw(self, c):
        c.fill(theme.BG)
        c.text(4, 4, "CRASH", theme.RED, scale=2)
        y = 26
        for ln in self.lines[:24]:
            c.text(4, y, ln[:29], theme.WHITE); y += 9


class App:
    def __init__(self):
        gc.collect()
        self.cfg = config
        self.display = ST7789(config.DISPLAY, config.PINS)
        self.renderer = Renderer(self.display, config.DISPLAY["bands"], theme.BG)
        self.assets = Assets()
        self.renderer.canvas.assets = self.assets
        a = config.AUDIO
        self.buzzer = Buzzer(config.PINS["buzzer"], a["enabled"], a["passive"], a["duty"])
        self.rng = Rng()
        self.ctx = Ctx(self)
        self.scene = None
        from scenes.splash import Splash
        self.pending = Splash()
        self.frame_ms = 1000 // config.TIMING["fps"]
        self._n = 0; self._acc = 0; self._worst = 0

    def _switch(self):
        nxt = self.pending; self.pending = None
        if self.scene is not None:
            self.scene.on_exit()
        self.scene = nxt
        gc.collect()
        self.scene.on_enter(self.ctx)
        self.renderer.redraw()

    def run(self):
        last = time.ticks_ms()
        try:
            while True:
                t0 = time.ticks_ms()
                dt = time.ticks_diff(t0, last); last = t0
                if self.pending is not None:
                    self._switch()
                self.buzzer.update(dt)
                self.scene.update(dt)
                self.renderer.render(self.scene)
                spent = time.ticks_diff(time.ticks_ms(), t0)
                if config.FEATURES["log_fps"]:
                    self._n += 1; self._acc += spent
                    if spent > self._worst: self._worst = spent
                    if self._n >= 50:
                        print("fps: avg %.1f ms, worst %d ms, bands %d, free %d" %
                              (self._acc / self._n, self._worst,
                               self.renderer.last_bands, gc.mem_free()))
                        self._n = 0; self._acc = 0; self._worst = 0
                time.sleep_ms(max(1, self.frame_ms - spent))
        except KeyboardInterrupt:
            self.buzzer.stop(); print("stopped by user")
        except Exception as e:
            self.buzzer.stop(); self.crash(e)

    def crash(self, e):
        buf = io.StringIO()
        sys.print_exception(e, buf)
        text = buf.getvalue()
        print(text)
        lines = []
        for ln in text.split("\n"):
            while len(ln) > 29:
                lines.append(ln[:29]); ln = ln[29:]
            lines.append(ln)
        self.scene = _Crash(lines)
        self.renderer.redraw()
        self.renderer.render(self.scene)
        while True:
            time.sleep_ms(500)