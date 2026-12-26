# src/core/scene.py
class Scene:
    def on_enter(self, ctx):
        self.ctx = ctx
        ctx.redraw()

    def on_exit(self): pass
    def on_event(self, ev): pass
    def update(self, dt): pass

    def draw_static(self, c):
        """Только при полной перерисовке (вход в сцену / ctx.redraw())."""

    def draw(self, c):
        """Каждый кадр. Всё, что здесь тронуто, стирается — рисуй заново вместе с фоном."""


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
        # input / wallet / stats — M2/M3

    def goto(self, scene): self.app.pending = scene
    def redraw(self): self.renderer.redraw()
    def invalidate(self, x, y, w, h): self.renderer.invalidate(x, y, w, h)