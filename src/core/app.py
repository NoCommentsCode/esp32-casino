import gc, sys, time, io
import config
from hal.display import ST7789
from hal.renderer import Renderer
from hal.buzzer import Buzzer
from hal.encoder import Encoder
from core.assets import Assets
from core.rng import Rng
from core.scene import Ctx
from core.events import EV_CLICK
from services.wallet import Wallet
from ui import theme


class _Crash:
    def __init__(self, lines): self.lines = lines
    def draw_static(self, c):
        c.fill(theme.BG)
        c.text(4, 4, "CRASH", theme.RED, scale=2)
    def draw(self, c):
        y = 26
        for ln in self.lines[:22]:
            c.text(4, y, ln[:26], theme.WHITE); y += 9


class App:
    def __init__(self):
        gc.collect()
        self.cfg = config
        self.display = ST7789(config.DISPLAY, config.PINS)
        from hal.bus import Bus
        from hal.sd import SD
        from hal.nvs import NVS
        from services.storage import Storage
        from services.stats import Stats

        self.nvs = NVS()
        self.bus = None
        self.sd = None
        sd_ok = False
        if config.STORAGE.get("use_sd") and config.PINS.get("miso", -1) >= 0:
            self.bus = Bus(self.display.spi, config.PINS,
                           config.DISPLAY["baudrate"])
            self.sd = SD(self.bus, config.PINS["sd_cs"])
            sd_ok = self.sd.mount()
            if sd_ok:
                print("sd: %d MB" % self.sd.size_mb())
        self.storage = Storage(config.STORAGE, self.bus, sd_ok)
        print("storage:", self.storage.backend)
        self.renderer = Renderer(self.display, config.DISPLAY["bands"], theme.BG)
        self.assets = Assets()
        self.renderer.canvas.assets = self.assets
        a = config.AUDIO
        self.buzzer = Buzzer(config.PINS["buzzer"], a["enabled"], a["passive"], a["duty"])
        self.rng = Rng()
        from services.storage import Storage
        from services.stats import Stats
        self.storage = Storage(config.STORAGE)
        self.settings = self.storage.load("settings", {"mode": config.ECONOMY["mode"]})
        config.ECONOMY["mode"] = self.settings.get("mode", "arcade")
        self.wallet = Wallet(config.ECONOMY)
        if config.ECONOMY["mode"] == "career":
            prof = self.storage.load("profile", {})
            self.wallet.balance = self.nvs.get("bal", prof.get("balance", self.wallet.start))
            self.wallet.peak = self.nvs.get("peak", prof.get("peak", self.wallet.balance))
        self.stats = Stats(self.storage, config.STORAGE["flush_every"], self.nvs)
        from services.board import Board
        self.board = Board(self.storage)
        self.input = Encoder(config.PINS, config.INPUT)
        self.ctx = Ctx(self)
        self.stack = []
        from hal.bootmode import NORMAL, WEB, MENU
        bmode = self.nvs.get("bmode", NORMAL)
        if bmode == WEB:
            from scenes.web import Web
            self._nav = [("goto", Web())]
        elif bmode == MENU:
            self.nvs.put_many((("bmode", NORMAL),))
            from scenes.main_menu import MainMenu
            self._nav = [("goto", MainMenu())]
        else:
            from scenes.splash import Splash
            self._nav = [("goto", Splash())]
        self.frame_ms = 1000 // config.TIMING["fps"]
        self._n = 0; self._acc = 0; self._worst = 0; self._bands = 0

    @property
    def top(self):
        return self.stack[-1]

    def nav(self, op, arg):
        self._nav.append((op, arg))

    def _apply_nav(self):
        if not self._nav:
            return
        old = self.stack[-1] if self.stack else None
        while self._nav:
            op, arg = self._nav.pop(0)
            if op == "goto": self.stack = [arg]
            elif op == "push": self.stack.append(arg)
            elif op == "pop":
                if len(self.stack) > 1:
                    self.stack.pop()
                else:
                    from scenes.main_menu import MainMenu
                    self.stack = [MainMenu()]
        new = self.stack[-1]
        if old is not None and old is not new:
            old.on_exit()
        gc.collect()
        new.on_enter(self.ctx)
        self.renderer.redraw()

    def run(self):
        last = time.ticks_ms()
        try:
            while True:
                t0 = time.ticks_ms()
                dt = time.ticks_diff(t0, last); last = t0
                self._apply_nav()
                for ev in self.input.poll():
                    if config.AUDIO["ui_ticks"] and ev.kind == EV_CLICK:
                        self.buzzer.beep(1500, 20, 0)
                    self.top.on_event(ev)
                    if self._nav:
                        break
                self._apply_nav()
                self.buzzer.update(dt)
                self.top.update(dt)
                self._apply_nav()
                self.renderer.render(self.top)
                spent = time.ticks_diff(time.ticks_ms(), t0)
                if config.FEATURES["log_fps"]:
                    self._n += 1; self._acc += spent
                    self._bands += self.renderer.last_bands
                    if spent > self._worst: self._worst = spent
                    if self._n >= 50:
                        print("fps: avg %.1f ms, worst %d ms, bands/frame %.1f, free %d" %
                                (self._acc / self._n, self._worst,
                                self._bands / self._n, gc.mem_free()))
                        self._n = 0; self._acc = 0; self._worst = 0; self._bands = 0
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
            while len(ln) > 26:
                lines.append(ln[:26]); ln = ln[26:]
            lines.append(ln)
        self.stack = [_Crash(lines)]
        self.renderer.redraw()
        self.renderer.render(self.top)
        while True:
            time.sleep_ms(500)