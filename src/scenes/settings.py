from core.scene import Scene
from core.events import EV_LEFT, EV_RIGHT, EV_CLICK, EV_LONG
from ui import theme, widgets

ROWS = ("MODE", "RESET PROGRESS", "WIFI QR")
Y0 = 70
ROWS_AREA = (0, 60, 240, 100)
HUD_AREA = (0, 0, 240, 24)


class Settings(Scene):
    static = True

    def on_enter(self, ctx):
        super().on_enter(ctx)
        if not hasattr(self, "i"):
            self.i = 0
        self.confirm = False

    def on_event(self, ev):
        if ev.kind == EV_RIGHT:
            self.i = (self.i + 1) % len(ROWS)
            self.confirm = False
            self.ctx.invalidate(*ROWS_AREA)
        elif ev.kind == EV_LEFT:
            self.i = (self.i - 1) % len(ROWS)
            self.confirm = False
            self.ctx.invalidate(*ROWS_AREA)
        elif ev.kind == EV_LONG:
            self.ctx.pop()
        elif ev.kind == EV_CLICK:
            if self.i == 0:
                cfg = self.ctx.cfg.ECONOMY
                cfg["mode"] = "career" if cfg["mode"] == "arcade" else "arcade"
                self.ctx.settings["mode"] = cfg["mode"]
                self.ctx.storage.save("settings", self.ctx.settings)
                self.ctx.wallet.reset()
                self.ctx.persist()
                if cfg["mode"] == "arcade":
                    self.ctx.loan.clear()
                self.ctx.save_state()
                self.ctx.invalidate(0, 0, 240, 24)
                self.ctx.invalidate(0, 60, 240, 100)
                self.ctx.save_state()
                self.ctx.invalidate(*HUD_AREA)      # баланс сброшен
                self.ctx.invalidate(*ROWS_AREA)     # значение MODE
            elif self.i == 1:
                if self.confirm:
                    self.ctx.reset_progress()
                    self.ctx.loan.clear()
                    self.ctx.save_state()
                    self.ctx.invalidate(0, 0, 240, 24)
                    self.ctx.invalidate(0, 60, 240, 100)
                    self.confirm = False
                    self.ctx.invalidate(*HUD_AREA)
                else:
                    self.confirm = True
                self.ctx.invalidate(*ROWS_AREA)     # CLICK <-> SURE?
            else:
                from scenes.qr import QR
                self.ctx.push(QR())

    def draw_static(self, c):
        c.fill(theme.BG)
        widgets.title(c, "SETTINGS")
        w = self.ctx.wallet
        widgets.hud(c, w.balance, w.bet)
        mode = self.ctx.cfg.ECONOMY["mode"].upper()
        vals = (mode, "SURE?" if self.confirm else "CLICK", "SHOW")
        for k, name in enumerate(ROWS):
            y = Y0 + k * 30
            sel = k == self.i
            if sel:
                c.fill_rect(8, y - 5, 224, 26, theme.PANEL)
                c.rect(8, y - 5, 224, 26, theme.GOLD_D)
            col = theme.GOLD if sel else theme.GREY
            c.text(16, y, name, col)
            c.text(228, y, vals[k],
                   theme.RED if (k == 1 and self.confirm) else theme.CYAN,
                   align="r")
        widgets.hints(c, "ROTATE=MOVE CLICK=DO", "LONG=BACK")

    def draw(self, c):
        pass