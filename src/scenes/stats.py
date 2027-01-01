from core.scene import Scene
from core.events import EV_CLICK, EV_LONG
from ui import theme, widgets


class StatsView(Scene):
    static = True

    def on_enter(self, ctx):
        super().on_enter(ctx)
        self.page = 0

    def on_event(self, ev):
        if ev.kind == EV_CLICK:
            self.page = (self.page + 1) % 3
            self.ctx.invalidate(0, 50, 240, 190)     # 50..240, вместе с подсказками
        elif ev.kind == EV_LONG:
            self.ctx.pop()

    def draw_static(self, c):
        c.fill(theme.BG)
        widgets.title(c, "STATISTICS")
        s = self.ctx.stats
        d = s.data
        y = 56
        if self.page == 0:
            rows = (
                ("ROUNDS", str(d["rounds"])),
                ("WIN RATE", "%.1f%%" % (100.0 * d["wins"] / d["rounds"]) if d["rounds"] else "0%"),
                ("RTP FACT", "%.3f" % s.rtp()),
                ("BEST BAL", "$%d" % d["best_balance"]),
                ("BEST WIN", "$%d" % d["best_win"]),
                ("BEST STREAK", str(d["best_streak"])),
                ("NOW STREAK", str(d["streak"])),
            )
        elif self.page == 1:
            rows = []
            for gid, g in d["games"].items():
                rtp = (g["payout"] / g["turnover"]) if g["turnover"] else 0.0
                rows.append((gid.upper()[:9], "%d/%.2f" % (g["rounds"], rtp)))
            if not rows:
                rows = (("NO DATA", ""),)
        else:
            rows = []
            for i, r in enumerate(self.ctx.board.rows):
                rows.append(("%d. %s" % (i + 1, r["n"]), "$%d" % r["v"]))
            if not rows:
                rows = (("EMPTY BOARD", ""),)
        for name, val in rows[:7]:
            c.text(16, y, name, theme.GREY)
            c.text(228, y, val, theme.GOLD, align="r")
            y += 20
        widgets.hints(c, "CLICK=PAGE %d/3" % (self.page + 1), "LONG=BACK")

    def draw(self, c):
        pass