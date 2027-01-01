from core.scene import Scene
from core.events import EV_LONG, EV_CLICK
from ui import theme, widgets

AREA_Y, AREA_H = 26, 164          # поле под код: строки 26..190


class QR(Scene):
    static = True
    
    def on_enter(self, ctx):
        super().on_enter(ctx)
        if not hasattr(self, "which"):
            self.which = "wifi"

    def on_event(self, ev):
        if ev.kind == EV_CLICK:
            self.which = "web" if self.which == "wifi" else "wifi"
            self.ctx.redraw()
        elif ev.kind == EV_LONG:
            self.ctx.pop()

    def draw_static(self, c):
        c.fill(theme.BG)
        img = self.ctx.assets.mono(self.which)
        if img is None:
            c.text(120, 90, "NO QR ASSET", theme.RED, scale=2, align="c")
            c.text(120, 124, "RUN tools/make_qr.py", theme.GREY, align="c")
        else:
            wd = img[1]
            scale = AREA_H // wd
            if scale < 1:
                scale = 1
            px = wd * scale
            x = (240 - px) // 2
            y = AREA_Y + (AREA_H - px) // 2
            c.fill_rect(x - 6, y - 6, px + 12, px + 12, theme.WHITE)
            if scale == 1:
                c.mono(img, x, y, theme.BG)
            else:
                c.mono_scaled(img, x, y, theme.BG, scale)
        cap = "WIFI: CASINO-SETUP" if self.which == "wifi" else "http://casino.local"
        c.text(120, 200, cap, theme.GOLD, align="c")
        widgets.hints(c, "CLICK=SWITCH LONG=BACK")

    def draw(self, c):
        pass                      # экран статичный: рисуем один раз, кадры не тратим