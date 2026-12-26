# src/ui/bulbs.py — лампочки по периметру (44 шт.), «бегущий огонь».
from ui import theme


class Bulbs:
    def __init__(self, w=240, h=240, margin=8, nx=12, ny=12, r=3):
        self.r = r
        sx = (w - 2 * margin) / (nx - 1)
        sy = (h - 2 * margin) / (ny - 1)
        pts = []
        for i in range(nx):
            pts.append((int(margin + i * sx), margin))
        for i in range(1, ny - 1):
            pts.append((w - margin, int(margin + i * sy)))
        for i in range(nx):
            pts.append((int(w - margin - i * sx), h - margin))
        for i in range(1, ny - 1):
            pts.append((margin, int(h - margin - i * sy)))
        self.pts = pts

    def draw(self, c, t, tail=3, period=90, mode="chase"):
        phase = (t // period) % tail
        for i, (x, y) in enumerate(self.pts):
            on = ((t // period) & 1) == 0 if mode == "all" else (i % tail) == phase
            if on:
                c.circle(x, y, self.r, theme.GOLD if (i % 2) else theme.WHITE)
                c.pixel(x, y, theme.WHITE)
            else:
                c.circle(x, y, self.r, theme.GOLD_D)