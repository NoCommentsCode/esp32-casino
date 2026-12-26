from ui import theme
import math


def _star(c, cx, cy, r, col):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((int(cx + rr * math.cos(ang)), int(cy + rr * math.sin(ang))))
    for i in range(10):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % 10]
        c.line(x0, y0, x1, y1, col)
    c.circle(cx, cy, int(r * 0.35), col)


def draw(c, name, cx, cy, r=22):
    if name == "seven":
        c.text(cx, cy - r, "7", theme.RED, scale=5, align="c", spacing=0)
    elif name == "dollar":
        c.text(cx, cy - r, "$", theme.GREEN, scale=5, align="c", spacing=0)
    elif name == "star":
        _star(c, cx, cy, r, theme.GOLD)
    elif name == "cherry":
        c.line(cx - 8, cy - r + 4, cx - 6, cy + 4, theme.GREEN)
        c.line(cx + 8, cy - r + 4, cx + 7, cy + 6, theme.GREEN)
        c.circle(cx - 7, cy + 9, 8, theme.RED)
        c.circle(cx + 8, cy + 11, 7, theme.RED)
    elif name == "bell":
        c.circle(cx, cy - 2, r - 6, theme.GOLD)
        c.fill_rect(cx - r + 4, cy + 4, 2 * r - 8, 6, theme.GOLD)
        c.circle(cx, cy + 13, 4, theme.ORANGE)
    elif name == "banana":
        for i in range(7):
            ang = math.pi * (0.15 + 0.1 * i)
            x = int(cx + r * 0.9 * math.cos(ang))
            y = int(cy + r * 0.7 * math.sin(ang)) - 6
            c.circle(x, y, 5, theme.YELLOW)
    elif name == "lemon":
        for dy in range(-12, 13):
            dx = int((1 - (dy * dy) / 169.0) ** 0.5 * 20)
            c.hline(cx - dx, cy + dy, 2 * dx + 1, theme.YELLOW)
        c.line(cx - 22, cy, cx - 26, cy - 3, theme.ORANGE)