# core/scene.py
class Scene:
    def on_enter(self, ctx): ...
    def on_exit(self): ...
    def on_event(self, ev): ...          # ev.kind, ev.mod (удержание)
    def update(self, dt_ms): ...
    def draw(self, c): ...               # c = Canvas, глобальные координаты 0..239

# ctx (SceneCtx) — единственный «шлюз» к системе:
#   ctx.canvas / ctx.display, ctx.input, ctx.wallet, ctx.stats,
#   ctx.rng, ctx.assets, ctx.cfg,
#   ctx.goto(scene), ctx.push(scene), ctx.pop(), ctx.load_game(id)