# Повёрнутые надписи: моно-спрайты 24x24, кэш по (текст, корзина угла).
# 6 надписей x 12 корзин = 72 спрайта по 72 байта = ~5 КБ. Цвет задаётся при отрисовке.
import math
import framebuf

BUCKETS = 12                  # шаг 30 градусов
SIZE = 24
HALF = SIZE // 2
_STRIDE = (SIZE + 7) // 8
_cache = {}


def _make(label, bucket):
    src = bytearray(_STRIDE * 8)
    sfb = framebuf.FrameBuffer(src, SIZE, 8, framebuf.MONO_HLSB)
    sfb.text(label, (SIZE - len(label) * 8) // 2, 0, 1)
    dst = bytearray(_STRIDE * SIZE)
    dfb = framebuf.FrameBuffer(dst, SIZE, SIZE, framebuf.MONO_HLSB)
    ang = math.radians(bucket * 360.0 / BUCKETS)
    ca = int(math.cos(ang) * 256)          # фиксированная точка: без float в цикле
    sa = int(math.sin(ang) * 256)
    for y in range(SIZE):
        dy = y - HALF
        for x in range(SIZE):
            dx = x - HALF
            sx = ((dx * ca + dy * sa) >> 8) + HALF
            sy = ((-dx * sa + dy * ca) >> 8) + 4
            if 0 <= sx < SIZE and 0 <= sy < 8:
                if sfb.pixel(sx, sy):
                    dfb.pixel(x, y, 1)
    return (dst, SIZE, SIZE, framebuf.MONO_HLSB)


def get(label, angle):
    b = int((angle % 360.0) / (360.0 / BUCKETS)) % BUCKETS
    key = (label, b)
    s = _cache.get(key)
    if s is None:
        s = _make(label, b)
        if len(_cache) > 200:
            _cache.clear()
        _cache[key] = s
    return s


def warm(labels):
    for lab in labels:
        for b in range(BUCKETS):
            get(lab, b * (360.0 / BUCKETS))