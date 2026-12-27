from core.scene import Scene
from core.events import EV_LEFT, EV_RIGHT, EV_CLICK, EV_LONG
from ui import theme, widgets


class Bet(Scene):
    def __init__(self, meta):
        self.meta = meta

    def on_enter(self, ctx):
        super().on_enter(ctx)
        ctx.wallet.set_bet(ctx.wallet.bet, self.meta["min"], self.meta["max"])

    def on_event(self, ev):
        w = self.ctx.wallet; mn = self.meta["min"]; mx = self.meta["max"]
        picks = self.meta.get("pick")
        if ev.kind == EV_RIGHT or ev.kind == EV_LEFT:
            d = 1 if ev.kind == EV_RIGHT else -1
            if picks and not ev.mod:
                i = (self.ctx.pick.get(self.meta["id"], 0) + d) % len(picks)
                self.ctx.pick[self.meta["id"]] = i
            else:
                if picks:
                    w.bump_accel(d, mn, mx)
                else:
                    w.bump(d, ev.mod, mn, mx)
        elif ev.kind == EV_CLICK:
            if w.bet > 0:
                if self.meta.get("ready"):
                    from scenes.game_host import GameHost
                    self.ctx.push(GameHost(self.meta))
                else:
                    from scenes.round_stub import RoundStub
                    self.ctx.push(RoundStub(self.meta))
        elif ev.kind == EV_LONG:
            self.ctx.pop()

    def draw_static(self, c):
        c.fill(theme.BG)
        widgets.title(c, self.meta["title"])

    def draw(self, c):
        w = self.ctx.wallet
        widgets.hud(c, w.balance, w.bet)
        widgets.big_value(c, "$%d" % w.bet)
        picks = self.meta.get("pick")
        if picks:
            i = self.ctx.pick.get(self.meta["id"], 0)
            c.text(120, 142, picks[i], theme.GOLD, scale=2, align="c")
            c.text(120, 166, "ROTATE=PICK  HOLD=BET", theme.GREY, align="c")
            widgets.hints(c, "CLICK=PLAY  LONG=BACK")
        else:
            hi = min(self.meta["max"], w.balance)
            c.text(120, 146, "MIN $%d  MAX $%d" % (self.meta["min"], hi), theme.GREY, align="c")
            if self.ctx.input.held:
                c.text(120, 166, "FAST STEP $100", theme.GOLD, align="c")
            else:
                c.text(120, 166, "STEP $10", theme.GREY, align="c")
            widgets.hints(c, "ROTATE=BET  HOLD=FAST", "CLICK=PLAY  LONG=BACK")