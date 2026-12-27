import framebuf

_cache = {}


def glyph(ch, scale=1):
    key = ord(ch) * 16 + scale        # int-ключ вместо кортежа
    g = _cache.get(key)
    if g is not None:
        return g
    base = bytearray(8)
    src = framebuf.FrameBuffer(base, 8, 8, framebuf.MONO_HLSB)
    src.text(ch, 0, 0, 1)
    if scale <= 1:
        g = (base, 8, 8, framebuf.MONO_HLSB)
    else:
        side = 8 * scale
        buf = bytearray(((side + 7) // 8) * side)
        dst = framebuf.FrameBuffer(buf, side, side, framebuf.MONO_HLSB)
        for yy in range(8):
            for xx in range(8):
                if src.pixel(xx, yy):
                    dst.fill_rect(xx * scale, yy * scale, scale, scale, 1)
        g = (buf, side, side, framebuf.MONO_HLSB)
    if len(_cache) > 192:
        _cache.clear()
    _cache[key] = g
    return g


def width(s, scale=1, spacing=1):
    return len(s) * (8 + spacing) * scale - spacing * scale if s else 0