# Общий цикл раунда для всех игр: PLAY -> SETTLE -> RESULT -> проверка порогов.
import config
from core.scene import Scene
from core.events import EV_CLICK, EV_LONG
from games.manifest import load
from ui import theme, widgets


class GameHost(Scene):
    def __init__(self, meta):
        self.meta = meta

    def on_enter(self, ctx):
        super().on_enter(ctx)
        w = ctx.wallet
        self.bet = w.bet
        w.place(self.bet)                     # ставка списывается сразу
        self.game = load(self.meta)(ctx)
        self.game.start(self.bet)
        self.phase = "play"
        self.t = 0
        ctx.buzzer.beep(700, 40, 0)

    def update(self, dt):
        if self.phase == "play":
            if self.game.update(dt):
                o = self.game.outcome
                self.ctx.wallet.settle(o)
                self.phase = "result"; self.t = 0
                if o.win:
                    self.ctx.buzzer.play(((1200, 60, 20), (1600, 90, 0)))
                else:
                    self.ctx.buzzer.beep(300, 120, 0)
        else:
            self.t += dt
            if self.t >= config.TIMING["result_ms"]:
                self._finish()

    def _finish(self):
        st = self.ctx.wallet.state()
        if st == "play":
            self.ctx.pop()                    # назад к ставке
        else:
            from scenes.gameover import GameOver
            self.ctx.goto(GameOver(st))

    def on_event(self, ev):
        if ev.kind == EV_CLICK:
            if self.phase == "play": self.game.skip()
            else: self._finish()
        elif ev.kind == EV_LONG and self.phase == "result":
            self._finish()

    def draw_static(self, c):
        c.fill(theme.BG)
        widgets.title(c, self.meta["title"])
        for x in (16, 88, 160):
            c.rect(x - 2, 74, 68, 92, theme.GOLD_D)

    def draw(self, c):
        w = self.ctx.wallet
        widgets.hud(c, w.balance, self.bet)
        self.game.draw(c)
        if self.phase == "result":
            o = self.game.outcome
            if o.win:
                c.text(120, 176, "+$%d" % o.net, theme.GREEN, scale=2, align="c")
            elif o.push:
                c.text(120, 176, "PUSH", theme.CYAN, scale=2, align="c")
            else:
                c.text(120, 176, "-$%d" % self.bet, theme.RED, scale=2, align="c")
            widgets.hints(c, "CLICK = CONTINUE")
        else:
            widgets.hints(c, "CLICK = SKIP SPIN")