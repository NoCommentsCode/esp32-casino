import gc
import machine
from core.scene import Scene
from core.events import EV_LONG, EV_CLICK
from ui import theme, widgets
from services import mem


class Web(Scene):
    static = True

    def on_enter(self, ctx):
        super().on_enter(ctx)
        ctx.persist()
        ctx.assets.clear()
        self.free = mem.release_all()
        self.stage = 0                  # 0 лоадер, 1 подключение, 2 работа, 3 ошибка
        self.ip = None
        self.ap_mode = False
        self.srv = None
        self.hits = 0
        self.err = None
        self.page = None

    def update(self, dt):
        if self.stage == 0:
            self.stage = 1
            self.ctx.redraw()           # кадр с лоадером уходит до блокировки
            return
        if self.stage == 1:
            self._start()
            self.ctx.redraw()
            return
        if self.stage == 2 and self.srv is not None:
            if self.srv.poll(self._handle):
                self.hits += 1
                self.ctx.invalidate(0, 150, 240, 30)

    def _start(self):
        from hal import wifi
        from net.http import Server
        from net import api
        self.api = api
        try:
            creds = wifi.load()
            self.ap_mode = creds is None
            self.ip = wifi.ap() if self.ap_mode else wifi.sta(creds)
            if self.ip is None:
                self.ap_mode = True
                self.ip = wifi.ap()
            try:
                with open("/www/index.html", "rb") as f:
                    self.page = f.read()
            except Exception as e:
                print("web: no page", e)
            self.srv = Server(80)
            self.stage = 2
            print("web:", self.ip, "ap" if self.ap_mode else "sta",
                  "free", gc.mem_free())
        except Exception as e:
            self.err = str(e)[:24]
            self.stage = 3
            wifi.off()
            gc.collect()
            print("web: start fail", e)

    def _handle(self, method, path, body):
        return self.api.handle(self.ctx, method, path, body, self.page, self.ap_mode)

    def on_event(self, ev):
        if ev.kind == EV_LONG:
            self.ctx.pop()
        elif ev.kind == EV_CLICK and self.stage == 3:
            self._reboot()

    def _reboot(self):
        self.ctx.persist()
        self.ctx.nvs.put_many((("warm", 1),))
        if self.srv is not None:
            self.srv.close()
        from hal import wifi
        wifi.off()
        machine.reset()

    def on_exit(self):
        if self.srv is not None:
            self.srv.close()
            self.srv = None
        from hal import wifi
        wifi.off()
        gc.collect()
        self._reboot()                  # ровная куча вместо фрагментации

    def draw_static(self, c):
        c.fill(theme.BG)
        widgets.title(c, "WEB MODE")
        if self.stage <= 1:
            c.text(120, 90, "STARTING WIFI", theme.GOLD, scale=2, align="c")
            c.text(120, 124, "PLEASE WAIT...", theme.CYAN, align="c")
            c.text(120, 144, "FREE %d KB" % self.free, theme.GREY, align="c")
            widgets.hints(c, "LONG PRESS = CANCEL")
            return
        if self.stage == 3:
            c.text(120, 90, "WIFI FAILED", theme.RED, scale=2, align="c")
            c.text(120, 124, self.err or "UNKNOWN", theme.GREY, align="c")
            c.text(120, 148, "CLICK = REBOOT", theme.GOLD, align="c")
            widgets.hints(c, "LONG PRESS = BACK")
            return
        if self.ap_mode:
            c.text(120, 66, "WIFI: CASINO-SETUP", theme.CYAN, align="c")
            c.text(120, 84, "OPEN 192.168.4.1", theme.GREY, align="c")
        else:
            c.text(120, 66, "OPEN IN BROWSER", theme.GREY, align="c")
        c.text(120, 104, self.ip or "-", theme.GOLD, scale=2, align="c")
        c.text(120, 132, "GAME PAUSED", theme.GREY, align="c")
        widgets.hints(c, "LONG PRESS = EXIT")

    def draw(self, c):
        if self.stage == 2:
            c.text(120, 158, "REQUESTS: %d" % self.hits, theme.CYAN, align="c")