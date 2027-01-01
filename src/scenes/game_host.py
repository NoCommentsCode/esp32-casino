import config
from core.scene import Scene
from core.events import EV_LEFT, EV_RIGHT, EV_CLICK, EV_LONG
from games.manifest import load
from ui import theme, widgets
import gc


class GameHost(Scene):
    def __init__(self, meta):
        self.meta = meta

    def on_enter(self, ctx):
        super().on_enter(ctx)
        self.game = load(self.meta)(ctx)
        self.phase = "ready"
        self.t = 0
        self.last = None
        self.bet = ctx.wallet.bet
        self._spin()

    def _spin(self):
        w = self.ctx.wallet
        bet = w.clamp(w.bet, self.meta["min"], self.meta["max"])
        if bet <= 0:
            from scenes.gameover import GameOver
            self.ctx.goto(GameOver("bust"))
            return
        w.bet = bet
        w.place(bet)
        self.bet = bet
        self.ctx.save_state()          # ставка списана — фиксируем
        gc.collect()
        self.game.start(bet)
        self.phase = "play"
        self.static = False
        self.t = 0
        self.ctx.buzzer.beep(700, 40, 0)
        self.ctx.redraw()

    def update(self, dt):
        self.t += dt
        if self.phase == "play":
            if self.game.update(dt):
                self._settle()
        elif self.phase == "over":
            if self.t >= config.TIMING["result_ms"]:
                from scenes.gameover import GameOver
                self.ctx.goto(GameOver(self.ctx.wallet.state()))
        elif self.phase == "ready" and self.t >= config.TIMING["result_ms"]:
            self.static = True

    def on_event(self, ev):
        w = self.ctx.wallet
        if self.ctx.cfg.FEATURES.get("log_events"):
            print("ev", ev.kind, "mod", ev.mod, "phase", self.phase,
                  "gstate", getattr(self.game, "state", "-"))
        if self.phase == "play":
            if getattr(self.game, "state", None) == "done" and self.game.outcome:
                self._settle()          # раунд закончен, а хост не заметил
            elif self.game.interactive:
                self.game.on_event(ev)
            elif ev.kind == EV_CLICK:
                self.game.skip()
            return
        if self.phase == "over":
            return
        picks = self.meta.get("pick")
        if ev.kind == EV_LEFT or ev.kind == EV_RIGHT:
            d = 1 if ev.kind == EV_RIGHT else -1
            if picks and not ev.mod:
                i = (self.ctx.pick.get(self.meta["id"], 0) + d) % len(picks)
                self.ctx.pick[self.meta["id"]] = i
                self.ctx.invalidate(0, 50, 240, 140)   # было: self.ctx.redraw()
            else:
                if picks:
                    w.bump_accel(d, self.meta["min"], self.meta["max"])
                else:
                    w.bump(d, ev.mod, self.meta["min"], self.meta["max"])
                self.ctx.invalidate(0, 0, 240, 24)
        elif ev.kind == EV_CLICK:
            self._spin()
        elif ev.kind == EV_LONG:
            self.ctx.pop()

    def _result_text(self, c, dim=False):
        o = self.last
        if o.win:
            c.text(120, 184, "+$%d" % o.net,
                   theme.GREEN_D if dim else theme.GREEN, scale=2, align="c")
        elif o.push:
            c.text(120, 184, "PUSH", theme.CYAN, scale=2, align="c")
        else:
            c.text(120, 184, "-$%d" % o.bet,
                   theme.RED_D if dim else theme.RED, scale=2, align="c")

    def _settle(self):
        o = self.game.outcome
        w = self.ctx.wallet
        w.settle(o)
        w.set_bet(w.bet, self.meta["min"], self.meta["max"])
        self.ctx.stats.record(self.meta["id"], o, w.balance)
        self.ctx.storage.append("rounds", {"g": self.meta["id"], "b": o.bet,
                                           "p": o.payout, "bal": w.balance})
        if self.ctx.cfg.FEATURES.get("log_events"):
            print("settle: dirty=%d journal=%d" %
                  (self.ctx.stats._dirty, len(self.ctx.storage._buf)))
        if self.ctx.cfg.ECONOMY["mode"] == "career":
            net = o.payout - o.bet
            rake = self.ctx.loan.rake(net)
            if rake:
                w.balance -= rake
                self.ctx.storage.append("loans",
                    {"k": "rake", "amt": rake, "debt": self.ctx.loan.debt})
            grown = self.ctx.loan.accrue(1)
            if grown:
                self.ctx.storage.append("loans",
                    {"k": "accr", "amt": grown, "debt": self.ctx.loan.debt})
        self.ctx.save_state()
        self.last = o
        self.t = 0
        if o.win:
            self.ctx.buzzer.play(((1200, 60, 20), (1600, 90, 0)))
        else:
            self.ctx.buzzer.beep(300, 120, 0)
        self.phase = "over" if w.state() != "play" else "ready"
        self.static = False
        self.ctx.redraw()

    def draw_static(self, c):
        c.fill(theme.BG)
        widgets.title(c, self.meta["title"])
        widgets.hud(c, self.ctx.wallet.balance, self.ctx.wallet.bet)
        self.game.draw_bg(c)
        if self.phase == "play":
            widgets.hints(c, self.game.hint_play)
        else:
            if self.last is not None:
                self.game.draw(c)
                self._result_text(c)
            if self.meta.get("pick"):
                widgets.hints(c, "ROTATE=PICK  HOLD=BET", "CLICK=SPIN   LONG=BACK")
            else:
                widgets.hints(c, "ROTATE=BET  CLICK=SPIN", "HOLD=FAST   LONG=BACK")

    def draw(self, c):
        if self.phase == "play":
            self.game.draw(c)
        elif self.last is not None and self.t < config.TIMING["result_ms"]:
            self._result_text(c, dim=((self.t // 150) & 1) == 1)

    def on_exit(self):
        self.ctx.persist()