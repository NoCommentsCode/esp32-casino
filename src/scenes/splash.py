# src/scenes/splash.py — CASINO + бегущие лампочки. Всё в draw(): это заодно бенчмарк рендера.
import config
from core.scene import Scene
from ui import theme
from ui.bulbs import Bulbs
from core.events import EV_CLICK


class Splash(Scene):
    def on_enter(self, ctx):
        super().on_enter(ctx)
        self.t = 0
        self.bulbs = Bulbs()
        ctx.buzzer.play(((880, 70, 30), (1175, 70, 30), (1568, 160, 0)))

    def update(self, dt):
        self.t += dt
        #if self.t >= config.TIMING["splash_ms"]:
        #    self.ctx.goto(Splash())      # M1: цикл. В M2 здесь будет Menu()

    def draw(self, c):
        c.fill(theme.BG)
        self.bulbs.draw(c, self.t)
        c.rect(16, 16, 208, 208, theme.GOLD_D)
        c.rect(18, 18, 204, 204, theme.RED_D)
        c.text(122, 86, "CASINO", theme.RED_D, scale=4, align="c", spacing=0)
        c.text(120, 84, "CASINO", theme.GOLD, scale=4, align="c", spacing=0)
        c.text(120, 128, "TOY EDITION", theme.CYAN, align="c")
        c.text(120, 146, "$1000 -> $10000", theme.GREY, align="c")
        p = self.t / config.TIMING["splash_ms"]
        c.rect(60, 176, 120, 8, theme.GREY)
        c.fill_rect(62, 178, int(116 * min(1.0, p)), 4, theme.GOLD)
        c.text(120, 196, "CLICK TO SKIP", theme.GREY, align="c")

    # добавить методы и убрать «зацикливание»
    def _next(self):
        from scenes.menu import Menu
        self.ctx.goto(Menu())

    def on_event(self, ev):
        if ev.kind == EV_CLICK:      # + импорт EV_CLICK сверху
            self._next()

    def update(self, dt):
        self.t += dt
        if self.t >= config.TIMING["splash_ms"]:
            self._next()