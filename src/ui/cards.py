# Оформление карт. Спрайты строятся по требованию и умеют освобождаться.
import framebuf
from core import font
from ui import theme

CARD_W, CARD_H = 36, 48
SUIT_W, SUIT_H = 9, 8

_SUITS = (
    ("....#....",
     "...###...",
     "..#####..",
     ".#######.",
     "#########",
     ".##.#.##.",
     "....#....",
     "...###..."),
    (".##...##.",
     "####.####",
     "#########",
     "#########",
     ".#######.",
     "..#####..",
     "...###...",
     "....#...."),
    ("....#....",
     "...###...",
     "..#####..",
     ".#######.",
     ".#######.",
     "..#####..",
     "...###...",
     "....#...."),
    ("...###...",
     "..#####..",
     "#########",
     "#########",
     ".#######.",
     "..##.##..",
     "....#....",
     "...###..."),
)

_CACHE = {}


def release():
    _CACHE.clear()


def _suit_sprite(rows):
    stride = (SUIT_W + 7) // 8
    buf = bytearray(stride * SUIT_H)
    fb = framebuf.FrameBuffer(buf, SUIT_W, SUIT_H, framebuf.MONO_HLSB)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "#":
                fb.pixel(x, y, 1)
    return (buf, SUIT_W, SUIT_H, framebuf.MONO_HLSB)


def get_suit(i):
    key = ("s", i)
    s = _CACHE.get(key)
    if s is None:
        s = _suit_sprite(_SUITS[i])
        _CACHE[key] = s
    return s


def get_rank(text):
    key = ("r", text)
    s = _CACHE.get(key)
    if s is None:
        wd = len(text) * 16
        buf = bytearray(((wd + 7) // 8) * 16)
        fb = framebuf.FrameBuffer(buf, wd, 16, framebuf.MONO_HLSB)
        for i, ch in enumerate(text):
            fb.blit(font.glyph(ch, 2), i * 16, 0)
        s = (buf, wd, 16, framebuf.MONO_HLSB)
        _CACHE[key] = s
    return s


def get_back():
    s = _CACHE.get("b")
    if s is None:
        buf = bytearray(CARD_W * CARD_H * 2)
        fb = framebuf.FrameBuffer(buf, CARD_W, CARD_H, framebuf.RGB565)
        fb.fill(theme.PANEL)
        yy = 3
        while yy < CARD_H - 3:
            hh = 4 if CARD_H - 3 - yy >= 4 else CARD_H - 3 - yy
            xx = 3
            while xx < CARD_W - 3:
                ww = 4 if CARD_W - 3 - xx >= 4 else CARD_W - 3 - xx
                if ((xx // 4) + (yy // 4)) & 1:
                    fb.fill_rect(xx, yy, ww, hh, theme.RED_D)
                xx += 4
            yy += 4
        fb.rect(0, 0, CARD_W, CARD_H, theme.GOLD_D)
        fb.rect(1, 1, CARD_W - 2, CARD_H - 2, theme.GOLD)
        fb.rect(2, 2, CARD_W - 4, CARD_H - 4, theme.GOLD_D)
        s = (buf, CARD_W, CARD_H, framebuf.RGB565)
        _CACHE["b"] = s
    return s


def draw_back(c, x, y):
    c.blit(get_back(), x, y)


def draw_face(c, x, y, rank_text, suit_idx, col):
    c.fill_rect(x, y, CARD_W, CARD_H, theme.WHITE)
    c.rect(x, y, CARD_W, CARD_H, theme.GREY)
    rs = get_rank(rank_text)
    c.mono(rs, x + (CARD_W - rs[1]) // 2, y + (CARD_H - 16) // 2, col)
    su = get_suit(suit_idx)
    c.mono(su, x + 3, y + 3, col)
    c.mono(su, x + CARD_W - SUIT_W - 3, y + CARD_H - SUIT_H - 3, col)