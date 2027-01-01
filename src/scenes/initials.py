from core.scene import Scene
from core.events import EV_LEFT, EV_RIGHT, EV_CLICK, EV_LONG
from ui import theme, widgets

CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-"
XS = (60, 104, 148)
AREA = (0, 100, 240, 60)


class Initials(Scene):
    static = True

    def __init__(self, value, game):
        self.value = value
        self.game = game

    def on_enter(self, ctx):
        super().on_enter(ctx)
        self.pos = 0
        self.idx = [0, 0, 0]

    def _name(self):
        return "".join(CHARS[i] for i in self.idx)

    def _done(self):
        from scenes.main_menu import MainMenu
        self.ctx.goto(MainMenu())

    def on_event(self, ev):
        if ev.kind == EV_RIGHT:
            self.idx[self.pos] = (self.idx[self.pos] + 1) % len(CHARS)
            self.ctx.invalidate(*AREA)
        elif ev.kind == EV_LEFT:
            self.idx[self.pos] = (self.idx[self.pos] - 1) % len(CHARS)
            self.ctx.invalidate(*AREA)
        elif ev.kind == EV_CLICK:
            if self.pos < 2:
                self.pos += 1
                self.ctx.invalidate(*AREA)
            else:
                self.ctx.board.add(self._name(), self.value, self.game)
                self.ctx.wallet.peak = self.ctx.wallet.balance
                self.ctx.save_state()
                self.ctx.persist()
                self._done()
        elif ev.kind == EV_LONG:
            if self.pos:
                self.pos -= 1
                self.ctx.invalidate(*AREA)
            else:
                self._done()            # отказ от записи

    def draw_static(self, c):
        c.fill(theme.BG)
        widgets.title(c, "NEW RECORD")
        c.text(120, 66, "$%d" % self.value, theme.GOLD, scale=2, align="c")
        for i in range(3):
            sel = i == self.pos
            c.text(XS[i], 110, CHARS[self.idx[i]],
                   theme.GOLD if sel else theme.GREY, scale=4, spacing=0)
            if sel:
                c.fill_rect(XS[i], 148, 32, 3, theme.GOLD)
        widgets.hints(c, "ROTATE=CHAR CLICK=NEXT", "LAST CLICK=SAVE LONG=SKIP")

    def draw(self, c):
        pass