class Scene:
    static = False        # True: draw() ничего не рисует и не меняет область
    def on_enter(self, ctx):
        self.ctx = ctx
        ctx.redraw()

    def on_exit(self): pass
    def on_event(self, ev): pass
    def update(self, dt): pass
    def draw_static(self, c): pass
    def draw(self, c): pass


class Ctx:
    def __init__(self, app):
        self.app = app
        self.cfg = app.cfg
        self.display = app.display
        self.renderer = app.renderer
        self.canvas = app.renderer.canvas
        self.assets = app.assets
        self.buzzer = app.buzzer
        self.rng = app.rng
        self.input = app.input
        self.wallet = app.wallet
        self.pick = {}
        self.storage = app.storage
        self.stats = app.stats
        self.settings = app.settings
        self.nvs = app.nvs
        self._saved = {}
        from services.loans import Loan
        self.loan = Loan(app.nvs.get("prin", 0), app.nvs.get("debt", 0),
                            app.nvs.get("lrounds", 0))
        from services.board import Board
        self.board = app.board

    def goto(self, scene): self.app.nav("goto", scene)   # заменить стек
    def push(self, scene): self.app.nav("push", scene)   # поверх текущей
    def pop(self): self.app.nav("pop", None)             # назад
    def redraw(self): self.renderer.redraw()
    def invalidate(self, x, y, w, h): self.renderer.invalidate(x, y, w, h)
    def persist(self):
        if self.cfg.STORAGE.get("debug"):
            print("persist: dirty=%d every=%d journal=%d" %
                  (self.stats._dirty, self.stats.flush_every,
                   len(self.storage._buf)))
        self.stats.flush()
        self.storage.flush_journal()
        if self.cfg.ECONOMY["mode"] == "career":
            self.storage.save("profile", {"balance": self.wallet.balance,
                                          "peak": self.wallet.peak})

    def save_state(self):
        w = self.wallet
        d = self.stats.data
        cur = {"bal": w.balance, "peak": w.peak,
               "bbal": d["best_balance"], "bwin": d["best_win"],
               "bstr": d["best_streak"],
               "debt": self.loan.debt, "prin": self.loan.principal,
               "lrounds": self.loan.rounds}
        # пишем только изменившееся: баланс каждый раунд, рекорды редко
        items = tuple((k, v) for k, v in cur.items() if self._saved.get(k) != v)
        if not items:
            return
        if self.nvs.put_many(items):
            self._saved = cur
        else:
            # NVS недоступен — сразу на SD, ценой заминки
            self.storage.save("profile", cur)
            self._saved = cur

    def reset_progress(self):
        self.stats.reset()
        self.board.reset()
        self.wallet.reset()
        self.storage.wipe()
        self.nvs.erase(("bal", "peak", "bbal", "bwin", "bstr",
                        "debt", "prin", "lrounds"))
        self.loan.clear()
        self._saved = {}
        self.storage.save("settings", self.settings)
        self.save_state()
        self.persist()

    def reboot(self, mode):
        self.persist()
        self.save_state()
        if getattr(self.app, "sd", None) is not None:
            self.app.sd.unmount()
        from hal import bootmode
        bootmode.go(self.nvs, mode)