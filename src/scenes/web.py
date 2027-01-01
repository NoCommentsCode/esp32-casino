import gc
from core.scene import Scene
from core.events import EV_LONG
from ui import theme, widgets


class Web(Scene):
    static = True

    def on_enter(self, ctx):
        super().on_enter(ctx)
        ctx.persist()
        ctx.assets.clear()
        gc.collect()
        from hal import wifi
        from net.http import Server
        from net import api
        self.api = api
        creds = wifi.load()
        self.ap_mode = creds is None
        self.ip = wifi.ap() if self.ap_mode else wifi.sta(creds)
        if self.ip is None:
            self.ap_mode = True
            self.ip = wifi.ap()
        self.page = None
        try:
            with open("/www/index.html", "rb") as f:
                self.page = f.read()
        except Exception as e:
            print("web: no page", e)
        self.srv = Server(80)
        self.hits = 0
        print("web:", self.ip, "ap" if self.ap_mode else "sta", "free", gc.mem_free())

    def update(self, dt):
        if self.srv.poll(self._handle):
            self.hits += 1
            self.ctx.invalidate(0, 150, 240, 30)

    def _handle(self, method, path, body):
        return self.api.handle(self.ctx, method, path, body, self.page, self.ap_mode)

    def on_event(self, ev):
        if ev.kind == EV_LONG:
            self.ctx.pop()

    def on_exit(self):
        self.srv.close()
        from hal import wifi
        wifi.off()
        gc.collect()

    def draw_static(self, c):
        c.fill(theme.BG)
        widgets.title(c, "WEB MODE")
        if self.ap_mode:
            c.text(120, 66, "WIFI: CASINO-SETUP", theme.CYAN, align="c")
            c.text(120, 84, "OPEN 192.168.4.1", theme.GREY, align="c")
        else:
            c.text(120, 66, "OPEN IN BROWSER", theme.GREY, align="c")
        c.text(120, 104, self.ip or "-", theme.GOLD, scale=2, align="c")
        c.text(120, 132, "GAME PAUSED", theme.GREY, align="c")
        widgets.hints(c, "LONG PRESS = EXIT")

    def draw(self, c):
        c.text(120, 158, "REQUESTS: %d" % self.hits, theme.CYAN, align="c")