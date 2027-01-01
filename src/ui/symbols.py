# Символ рисуется вектором ОДИН раз в спрайт 44x44 (RGB565, key=TRANS),
# дальше только blit. 7 символов = ~27 КБ RAM, генерация ~50-100 мс однократно.
import math
import framebuf
from ui import theme

_cache = {}


def _vector(c, name, cx, cy, r):
    if name == "seven":
        c.text(cx, cy - r, "7", theme.RED, scale=4, align="c", spacing=0)
    elif name == "dollar":
        c.text(cx, cy - r, "$", theme.GREEN, scale=4, align="c", spacing=0)
    elif name == "star":
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((int(cx + rr * math.cos(ang)), int(cy + rr * math.sin(ang))))
        for i in range(10):
            x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % 10]
            c.line(x0, y0, x1, y1, theme.GOLD)
        c.circle(cx, cy, int(r * 0.35), theme.GOLD)
    elif name == "cherry":
        c.line(cx - 7, cy - r + 2, cx - 5, cy + 2, theme.GREEN)
        c.line(cx + 7, cy - r + 2, cx + 6, cy + 4, theme.GREEN)
        c.circle(cx - 6, cy + 8, 7, theme.RED)
        c.circle(cx + 7, cy + 10, 6, theme.RED)
    elif name == "bell":
        c.circle(cx, cy - 3, r - 7, theme.GOLD)
        c.fill_rect(cx - r + 5, cy + 3, 2 * r - 10, 5, theme.GOLD)
        c.circle(cx, cy + 11, 3, theme.ORANGE)
    elif name == "banana":
        for i in range(7):
            ang = math.pi * (0.15 + 0.1 * i)
            x = int(cx + r * 0.85 * math.cos(ang))
            y = int(cy + r * 0.6 * math.sin(ang)) - 5
            c.circle(x, y, 4, theme.YELLOW)
    elif name == "lemon":
        for dy in range(-10, 11):
            dx = int((1 - (dy * dy) / 121.0) ** 0.5 * (r - 3))
            c.hline(cx - dx, cy + dy, 2 * dx + 1, theme.YELLOW)
        c.line(cx - r + 1, cy, cx - r - 2, cy - 3, theme.ORANGE)


def sprite(name, size, bg=None):
    key = (name, size, bg)
    s = _cache.get(key)
    if s is not None:
        return s
    from hal.renderer import Canvas
    fill = theme.TRANS if bg is None else bg
    buf = bytearray(size * size * 2)
    fb = framebuf.FrameBuffer(buf, size, size, framebuf.RGB565)
    c = Canvas(size, size, size, fill)
    c.bind(fb, 0, buf, size)
    c.fill(fill)
    _vector(c, name, size // 2, size // 2, size // 2 - 4)
    s = (buf, size, size, framebuf.RGB565)
    _cache[key] = s
    return s


def prepare(names, size, bg=None):
    from services import mem
    need = len(names) * size * size * 2 + 6144
    mem.ensure(need)
    for n in names:
        try:
            sprite(n, size, bg)
        except MemoryError:
            mem.release_all()
            sprite(n, size, bg)


def release():
    _cache.clear()