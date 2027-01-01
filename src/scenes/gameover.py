from core.scene import Scene
from core.events import EV_CLICK
from ui import theme, widgets
from ui.bulbs import Bulbs


class GameOver(Scene):
    def __init__(self, kind):
        self.kind = kind

    def on_enter(self, ctx):
        super().on_enter(ctx)
        self.t = 0
        self.bulbs = Bulbs()
        self.career = ctx.cfg.ECONOMY["mode"] == "career"
        if self.kind == "goal":
            ctx.buzzer.play(((880, 80, 20), (1175, 80, 20), (1568, 80, 20), (2093, 200, 0)))
        else:
            ctx.buzzer.play(((400, 150, 30), (300, 150, 30), (200, 300, 0)))

    def update(self, dt):
        self.t += dt

    def on_event(self, ev):
        if ev.kind == EV_CLICK and self.t > 600:
            ctx = self.ctx
            peak = ctx.wallet.peak              # читаем ДО сброса
            if not self.career:
                ctx.wallet.reset()
                ctx.loan.clear()
            ctx.save_state()
            ctx.persist()
            if peak > ctx.cfg.ECONOMY["start"] and ctx.board.qualifies(peak):
                from scenes.initials import Initials
                ctx.goto(Initials(peak, self.kind))
            else:
                from scenes.main_menu import MainMenu
                ctx.goto(MainMenu())

    def draw_static(self, c):
        c.fill(theme.BG)

    def draw(self, c):
        w = self.ctx.wallet
        self.bulbs.draw(c, self.t, mode="all" if self.kind == "goal" else "chase")
        if self.kind == "goal":
            c.text(120, 80, "WIN", theme.GOLD, scale=6, align="c", spacing=0)
            c.text(120, 140, "$%d REACHED" % w.balance, theme.GREEN, align="c")
        else:
            c.text(120, 84, "LOOSER", theme.RED, scale=4, align="c", spacing=0)
            if self.career:
                c.text(120, 128, "DEBT $%d" % self.ctx.loan.debt, theme.GOLD, align="c")
                c.text(120, 146, "TAKE A LOAN IN WEB UI", theme.GREY, align="c")
            else:
                c.text(120, 132, "BALANCE $0", theme.GREY, align="c")
        c.text(120, 164, "PEAK $%d  ROUNDS %d" % (w.peak, w.rounds), theme.GREY, align="c")
        widgets.hints(c, "CLICK = MAIN MENU")