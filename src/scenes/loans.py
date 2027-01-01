from core.scene import Scene
from core.events import EV_LONG
from ui import theme, widgets


class Loans(Scene):
    static = True
    
    def on_enter(self, ctx):
        super().on_enter(ctx)
        self.t = 0

    def update(self, dt):
        self.t += dt

    def on_event(self, ev):
        if ev.kind == EV_LONG:
            self.ctx.pop()

    def draw_static(self, c):
        c.fill(theme.BG)
        widgets.title(c, "LOANS")

    def draw(self, c):
        career = self.ctx.cfg.ECONOMY["mode"] == "career"
        if career:
            c.text(120, 80, "DEBT $0", theme.GOLD, scale=2, align="c")
            c.text(120, 112, "WEB UI COMING IN M7", theme.CYAN, align="c")
            c.text(120, 132, "RATE 2% PER ROUND", theme.GREY, align="c")
            c.text(120, 148, "CAP 2x PRINCIPAL", theme.GREY, align="c")
        else:
            c.text(120, 90, "ARCADE MODE", theme.WHITE, scale=2, align="c")
            c.text(120, 124, "LOANS ARE OFF", theme.GREY, align="c")
            c.text(120, 144, "SWITCH TO CAREER", theme.GREY, align="c")
        widgets.hints(c, "LONG=BACK")