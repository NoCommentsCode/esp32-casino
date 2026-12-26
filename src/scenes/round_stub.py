# src/scenes/round_stub.py — ВРЕМЕННАЯ заглушка, в M3 заменяется на game_host.py
from core.scene import Scene
from core.events import EV_LONG, EV_CLICK
from ui import theme, widgets


class RoundStub(Scene):
    def __init__(self, meta):
        self.meta = meta

    def on_enter(self, ctx):
        super().on_enter(ctx)
        self.t = 0

    def update(self, dt):
        self.t += dt

    def on_event(self, ev):
        if ev.kind in (EV_LONG, EV_CLICK):
            self.ctx.pop()

    def draw_static(self, c):
        c.fill(theme.BG)
        widgets.title(c, self.meta["title"])

    def draw(self, c):
        w = self.ctx.wallet
        widgets.hud(c, w.balance, w.bet)
        c.text(120, 100, "ROUND LOGIC", theme.WHITE, scale=2, align="c")
        c.text(120, 124, "COMING IN M3", theme.GOLD, scale=2, align="c")
        if (self.t // 400) & 1:
            c.text(120, 160, "BET $%d READY" % w.bet, theme.CYAN, align="c")
        widgets.hints(c, "CLICK OR LONG = BACK")