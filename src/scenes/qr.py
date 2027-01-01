from core.scene import Scene
from core.events import EV_LONG, EV_CLICK
from ui import theme, widgets


class QR(Scene):
    def on_enter(self, ctx):
        super().on_enter(ctx)
        self.which = "wifi"

    def on_event(self, ev):
        if ev.kind == EV_CLICK:
            self.which = "web" if self.which == "wifi" else "wifi"
            self.ctx.redraw()
        elif ev.kind == EV_LONG:
            self.ctx.pop()

    def draw_static(self, c):
        c.fill(theme.BG)

    def draw(self, c):
        img = self.ctx.assets.mono(self.which)
        if img is None:
            c.text(120, 100, "NO QR ASSET", theme.RED, scale=2, align="c")
            c.text(120, 130, "RUN tools/make_qr.py", theme.GREY, align="c")
        else:
            scale = 2 if img[1] <= 60 else 1
            w = img[1] * scale
            x = (240 - w) // 2
            y = 40
            c.fill_rect(x - 4, y - 4, w + 8, w + 8, theme.WHITE)
            if scale == 1:
                c.mono(img, x, y, theme.BG)
            else:
                c.blit(img, x, y)           # масштаб 2 рисуем через палитру ниже
        title = "WIFI: CASINO-SETUP" if self.which == "wifi" else "http://casino.local"
        c.text(120, 190, title, theme.GOLD, align="c")
        widgets.hints(c, "CLICK=SWITCH LONG=BACK")