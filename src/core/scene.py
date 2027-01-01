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

    def goto(self, scene): self.app.nav("goto", scene)   # заменить стек
    def push(self, scene): self.app.nav("push", scene)   # поверх текущей
    def pop(self): self.app.nav("pop", None)             # назад
    def redraw(self): self.renderer.redraw()
    def invalidate(self, x, y, w, h): self.renderer.invalidate(x, y, w, h)
    def persist(self):
        self.stats.flush()
        self.storage.flush_journal()
        if self.cfg.ECONOMY["mode"] == "career":
            self.storage.save("profile", {"balance": self.wallet.balance,
                                            "peak": self.wallet.peak})

    def reset_progress(self):
        self.stats.reset()
        self.wallet.reset()
        self.storage.wipe()
        self.storage.save("settings", self.settings)
        self.persist()