from core.scene import Scene
from core.events import EV_LEFT, EV_RIGHT, EV_CLICK, EV_LONG
from games.manifest import GAMES
from ui import theme, widgets


class Menu(Scene):
    def on_enter(self, ctx):
        super().on_enter(ctx)
        if not hasattr(self, "i"):
            self.i = 0

    def on_event(self, ev):
        w = self.ctx.wallet
        if ev.kind == EV_RIGHT:
            if ev.mod:
                w.bump(1, True)
            else:
                self.i = (self.i + 1) % len(GAMES)
        elif ev.kind == EV_LEFT:
            if ev.mod:
                w.bump(-1, True)
            else:
                self.i = (self.i - 1) % len(GAMES)
        elif ev.kind == EV_CLICK:
            from scenes.bet import Bet
            self.ctx.push(Bet(GAMES[self.i]))
        elif ev.kind == EV_LONG:
            self.ctx.pop()

    def draw_static(self, c):
        c.fill(theme.BG)
        widgets.title(c, "SELECT GAME")

    def draw(self, c):
        w = self.ctx.wallet
        widgets.hud(c, w.balance, w.bet)
        widgets.menu_list(c, GAMES, self.i)
        widgets.hints(c, "ROTATE=MOVE CLICK=OPEN", "HOLD+ROT=BET LONG=BACK")