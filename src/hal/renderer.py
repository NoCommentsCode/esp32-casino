# Один буфер 240x(240/bands). Кадр: рисуем только «грязные» полосы.
# Горячие примитивы помечены @micropython.native (проверено на ESP32-C3).
import framebuf
import micropython
from array import array
from core import font


def union(a, b):
    if a is None: return b
    if b is None: return a
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


def inter(a, b):
    if a is None or b is None: return None
    r = (max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3]))
    return r if r[0] < r[2] and r[1] < r[3] else None


_pals = {}


def _palette(fg, bg):
    d = _pals.get(fg)
    if d is None:
        d = {}
        _pals[fg] = d
    k = -1 if bg is None else bg
    p = d.get(k)
    if p is None:
        p = framebuf.FrameBuffer(bytearray(4), 2, 1, framebuf.RGB565)
        p.pixel(0, 0, 0 if bg is None else bg)
        p.pixel(1, 0, fg)
        d[k] = p
    return p


_spans = {}


def _circle_spans(r):
    s = _spans.get(r)
    if s is None:
        s = tuple(int((r * r - dy * dy) ** 0.5) for dy in range(-r, r + 1))
        if len(_spans) > 12:
            _spans.clear()
        _spans[r] = s
    return s


_PA = array('h', [0] * 64)
_PB = array('h', [0] * 64)


def _clip_half(src, n, dst, bound, ge):
    k = 0
    for i in range(n):
        x1 = src[2 * i]; y1 = src[2 * i + 1]
        j = (i + 1) % n
        x2 = src[2 * j]; y2 = src[2 * j + 1]
        in1 = (y1 >= bound) if ge else (y1 <= bound)
        in2 = (y2 >= bound) if ge else (y2 <= bound)
        if in1:
            dst[k] = x1; dst[k + 1] = y1; k += 2
        if in1 != in2:
            dst[k] = x1 + (x2 - x1) * (bound - y1) // (y2 - y1)
            dst[k + 1] = bound; k += 2
    return k // 2


class Canvas:
    def __init__(self, w, h, bh, bg=0):
        self.w, self.h, self.bh, self.bg = w, h, bh, bg
        self.fb = None; self.buf = None; self.stride = w
        self.ox = 0; self.oy = 0; self.band_oy = 0
        self.vw = w; self.vh = bh
        self.assets = None
        self._stack = []; self._views = {}
        self.cx0 = 0; self.cy0 = 0; self.cx1 = w; self.cy1 = h
        self.tx0 = 0; self.ty0 = 0; self.tx1 = 0; self.ty1 = 0

    def bind(self, fb, oy, buf, stride):
        self.fb = fb; self.buf = buf; self.stride = stride
        self.ox = 0; self.oy = oy; self.band_oy = oy
        self.vw = self.w; self.vh = self.bh
        self.cx0 = 0; self.cy0 = 0; self.cx1 = self.w; self.cy1 = self.h
        self.tx0 = 0; self.ty0 = 0; self.tx1 = 0; self.ty1 = 0
        self._stack = []

    def push_clip(self, x, y, wd, ht):
        self._stack.append((self.fb, self.ox, self.oy, self.vw, self.vh,
                            self.cx0, self.cy0, self.cx1, self.cy1))
        x0 = max(x, self.ox); y0 = max(y, self.oy)
        x1 = min(x + wd, self.ox + self.vw); y1 = min(y + ht, self.oy + self.vh)
        if x1 <= x0 or y1 <= y0:
            self.vw = 0; self.vh = 0
            self.cx0 = self.cy0 = self.cx1 = self.cy1 = 0
            return
        key = (self.band_oy, x0, y0, x1, y1)
        v = self._views.get(key)
        if v is None:
            off = ((y0 - self.band_oy) * self.stride + x0) * 2
            v = framebuf.FrameBuffer(memoryview(self.buf)[off:], x1 - x0, y1 - y0,
                                     framebuf.RGB565, self.stride)
            if len(self._views) > 24:
                self._views.clear()
            self._views[key] = v
        self.fb = v; self.ox = x0; self.oy = y0; self.vw = x1 - x0; self.vh = y1 - y0
        self.cx0 = x0; self.cy0 = y0; self.cx1 = x1; self.cy1 = y1

    def pop_clip(self):
        if self._stack:
            (self.fb, self.ox, self.oy, self.vw, self.vh,
             self.cx0, self.cy0, self.cx1, self.cy1) = self._stack.pop()

    @micropython.native
    def _touch(self, x0, y0, x1, y1):
        if x0 < self.cx0: x0 = self.cx0
        if y0 < self.cy0: y0 = self.cy0
        if x1 > self.cx1: x1 = self.cx1
        if y1 > self.cy1: y1 = self.cy1
        if x1 <= x0 or y1 <= y0:
            return
        if self.tx1 <= self.tx0:
            self.tx0 = x0; self.ty0 = y0; self.tx1 = x1; self.ty1 = y1
        else:
            if x0 < self.tx0: self.tx0 = x0
            if y0 < self.ty0: self.ty0 = y0
            if x1 > self.tx1: self.tx1 = x1
            if y1 > self.ty1: self.ty1 = y1

    @property
    def t(self):
        if self.tx1 <= self.tx0:
            return None
        return (self.tx0, self.ty0, self.tx1, self.ty1)

    @t.setter
    def t(self, v):
        self.tx0 = 0; self.ty0 = 0; self.tx1 = 0; self.ty1 = 0

    @micropython.native
    def _vis(self, y0, y1):
        if self.vw <= 0 or self.vh <= 0:
            return False
        return y1 > self.oy and y0 < self.oy + self.vh

    @micropython.native
    def fill(self, col=None):
        if self.vw <= 0 or self.vh <= 0:
            return
        self.fb.fill(self.bg if col is None else col)
        self._touch(self.ox, self.oy, self.ox + self.vw, self.oy + self.vh)

    @micropython.native
    def pixel(self, x, y, col):
        self._touch(x, y, x + 1, y + 1)
        if self._vis(y, y + 1):
            self.fb.pixel(x - self.ox, y - self.oy, col)

    @micropython.native
    def hline(self, x, y, n, col):
        self._touch(x, y, x + n, y + 1)
        if self._vis(y, y + 1):
            self.fb.hline(x - self.ox, y - self.oy, n, col)

    @micropython.native
    def vline(self, x, y, n, col):
        self._touch(x, y, x + 1, y + n)
        if self._vis(y, y + n):
            self.fb.vline(x - self.ox, y - self.oy, n, col)

    @micropython.native
    def line(self, x0, y0, x1, y1, col):
        ya = y0 if y0 < y1 else y1
        yb = (y1 if y0 < y1 else y0) + 1
        xa = x0 if x0 < x1 else x1
        xb = (x1 if x0 < x1 else x0) + 1
        self._touch(xa, ya, xb, yb)
        if self._vis(ya, yb):
            self.fb.line(x0 - self.ox, y0 - self.oy, x1 - self.ox, y1 - self.oy, col)

    @micropython.native
    def rect(self, x, y, wd, ht, col):
        self._touch(x, y, x + wd, y + ht)
        if self._vis(y, y + ht):
            self.fb.rect(x - self.ox, y - self.oy, wd, ht, col)

    @micropython.native
    def fill_rect(self, x, y, wd, ht, col):
        self._touch(x, y, x + wd, y + ht)
        if self._vis(y, y + ht):
            self.fb.fill_rect(x - self.ox, y - self.oy, wd, ht, col)

    @micropython.native
    def circle(self, x, y, r, col, fill=True):
        self._touch(x - r, y - r, x + r + 1, y + r + 1)
        if not self._vis(y - r, y + r + 1):
            return
        spans = _circle_spans(r)
        yy = y - r
        if fill:
            for dx in spans:
                self.hline(x - dx, yy, 2 * dx + 1, col)
                yy += 1
        else:
            for dx in spans:
                self.pixel(x - dx, yy, col)
                self.pixel(x + dx, yy, col)
                yy += 1

    @micropython.native
    def poly(self, coords, col, fill=True):
        n = len(coords) // 2
        x0 = x1 = coords[0]; y0 = y1 = coords[1]
        for i in range(2, len(coords), 2):
            x = coords[i]; y = coords[i + 1]
            if x < x0: x0 = x
            elif x > x1: x1 = x
            if y < y0: y0 = y
            elif y > y1: y1 = y
        self._touch(x0, y0, x1 + 1, y1 + 1)
        if not self._vis(y0, y1 + 1):
            return
        if fill and (y0 < self.cy0 or y1 >= self.cy1):
            for i in range(2 * n):
                _PA[i] = coords[i]
            m = _clip_half(_PA, n, _PB, self.cy0, True)
            if m < 3:
                return
            m = _clip_half(_PB, m, _PA, self.cy1 - 1, False)
            if m < 3:
                return
            self.fb.poly(-self.ox, -self.oy, memoryview(_PA)[:2 * m], col, True)
        else:
            self.fb.poly(-self.ox, -self.oy, coords, col, fill)

    @micropython.native
    def blit(self, img, x, y, key=-1):
        if img is None:
            return
        self._touch(x, y, x + img[1], y + img[2])
        if self._vis(y, y + img[2]):
            self.fb.blit(img, x - self.ox, y - self.oy, key)

    @micropython.native
    def mono(self, img, x, y, col):
        self._touch(x, y, x + img[1], y + img[2])
        if self._vis(y, y + img[2]):
            self.fb.blit(img, x - self.ox, y - self.oy, 0, _palette(col, None))

    def mono_scaled(self, img, x, y, col, scale):
        buf, wd, ht, _fmt = img
        stride = (wd + 7) // 8
        self._touch(x, y, x + wd * scale, y + ht * scale)
        if not self._vis(y, y + ht * scale):
            return
        for row in range(ht):
            base = row * stride
            run = 0
            for cx in range(wd + 1):
                on = 0
                if cx < wd:
                    on = (buf[base + (cx >> 3)] >> (7 - (cx & 7))) & 1
                if on:
                    run += 1
                elif run:
                    self.fill_rect(x + (cx - run) * scale, y + row * scale,
                                   run * scale, scale, col)
                    run = 0

    def sprite(self, name, x, y, key=None):
        if self.assets is None:
            return
        from ui import theme
        self.blit(self.assets.get(name), x, y, theme.TRANS if key is None else key)

    @micropython.native
    def text(self, x, y, s, col, scale=1, align="l", bg=None, spacing=1):
        wd = font.width(s, scale, spacing)
        if align == "c": x -= wd // 2
        elif align == "r": x -= wd
        x0 = x
        self._touch(x0, y, x0 + wd, y + 8 * scale)
        if not self._vis(y, y + 8 * scale):
            return wd
        pal = _palette(col, bg)
        key = 0 if bg is None else -1
        step = (8 + spacing) * scale
        for ch in s:
            if ch != " ":
                self.fb.blit(font.glyph(ch, scale), x - self.ox, y - self.oy, key, pal)
            x += step
        return wd

    def drop_views(self):
        self._views.clear()


class Renderer:
    def __init__(self, display, bands=4, bg=0):
        self.d = display
        self.n = max(1, bands)
        self.bh = display.h // self.n
        self.buf = bytearray(display.w * self.bh * 2)
        self.fb = framebuf.FrameBuffer(self.buf, display.w, self.bh, framebuf.RGB565)
        self.mv = memoryview(self.buf)
        self.canvas = Canvas(display.w, display.h, self.bh, bg)
        self.bg = bg
        self.dirty = None; self.pending = None; self.full = True
        self.last_bands = 0

    def invalidate(self, x, y, wd, ht):
        self.pending = union(self.pending, (x, y, x + wd, y + ht))

    def redraw(self):
        self.full = True

    def _band(self, i):
        return (0, i * self.bh, self.d.w, (i + 1) * self.bh)

    def _paint(self, scene, i):
        self.fb.fill(self.bg)
        c = self.canvas
        c.bind(self.fb, i * self.bh, self.buf, self.d.w)
        scene.draw_static(c)
        c.t = None
        scene.draw(c)
        return c.t

    def render(self, scene):
        if self.full:
            self.full = False
            self.pending = None
            touch = None
            for i in range(self.n):
                touch = union(touch, self._paint(scene, i))
                self._send(self._band(i), i * self.bh)
            self.dirty = touch; self.last_bands = self.n
            return
        dirty = union(self.dirty, self.pending)
        self.pending = None
        if dirty is None and scene.static:
            self.dirty = None
            self.last_bands = 0
            return
        self.pending = None
        todo = [i for i in range(self.n) if inter(dirty, self._band(i))]
        first = todo[0] if todo else 0
        touch = self._paint(scene, first)
        area = union(dirty, touch)
        sent = 0
        a = inter(area, self._band(first))
        if a:
            self._send(a, first * self.bh); sent += 1
        for i in range(self.n):
            if i == first:
                continue
            a = inter(area, self._band(i))
            if a:
                self._paint(scene, i)
                self._send(a, i * self.bh); sent += 1
        self.dirty = touch; self.last_bands = sent

    def _send(self, area, oy):
        x0, y0, x1, y1 = area
        w = self.d.w
        self.d.begin_ram(x0, y0, x1 - 1, y1 - 1)
        if x0 == 0 and x1 == w:
            self.d.push(self.mv[(y0 - oy) * w * 2:(y1 - oy) * w * 2])
        else:
            for yy in range(y0 - oy, y1 - oy):
                self.d.push(self.mv[(yy * w + x0) * 2:(yy * w + x1) * 2])
        self.d.end_ram()