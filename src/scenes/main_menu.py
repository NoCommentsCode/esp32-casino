from core.scene import Scene
from core.events import EV_LEFT, EV_RIGHT, EV_CLICK
from ui import theme, widgets
from hal import bootmode

ITEMS = (
    {"id": "play", "title": "PLAY"},
    {"id": "settings", "title": "SETTINGS"},
    {"id": "loans", "title": "LOANS"},
    {"id": "stats", "title": "STATISTICS"},
)
LIST_AREA = (0, 50, 240, 130)


class MainMenu(Scene):
    static = True

    def on_enter(self, ctx):
        super().on_enter(ctx)
        if not hasattr(self, "i"):
            self.i = 0
        ctx.persist()
        ctx.save_state()

    def on_event(self, ev):
        if ev.kind == EV_RIGHT:
            self.i = (self.i + 1) % len(ITEMS)
            self.ctx.invalidate(*LIST_AREA)
        elif ev.kind == EV_LEFT:
            self.i = (self.i - 1) % len(ITEMS)
            self.ctx.invalidate(*LIST_AREA)
        elif ev.kind == EV_CLICK:
            key = ITEMS[self.i]["id"]
            if key == "play":
                from scenes.menu import Menu
                self.ctx.push(Menu())
            elif key == "settings":
                from scenes.settings import Settings
                self.ctx.push(Settings())
            elif key == "loans":
                self.ctx.persist()
                self.ctx.save_state()
                bootmode.go(self.ctx.nvs, bootmode.WEB)
            else:
                from scenes.stats import StatsView
                self.ctx.push(StatsView())

    def draw_static(self, c):
        c.fill(theme.BG)
        widgets.title(c, "CASINO")
        w = self.ctx.wallet
        widgets.hud(c, w.balance, w.bet)
        widgets.menu_list(c, ITEMS, self.i)
        widgets.hints(c, "ROTATE=MOVE CLICK=OPEN",
                      "MODE: " + self.ctx.cfg.ECONOMY["mode"].upper())

    def draw(self, c):
        pass