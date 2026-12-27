# Оформление карт: клетчатая рубашка (спрайт), значки мастей, ранг по центру.
import framebuf
from core import font
from ui import theme

CARD_W, CARD_H = 36, 48
SUIT_W, SUIT_H = 9, 8

# Порядок как в bjcore.SUITS: пики, черви, бубны, трефы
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


def _suit_sprite(rows):
    stride = (SUIT_W + 7) // 8
    buf = bytearray(stride * SUIT_H)
    fb = framebuf.FrameBuffer(buf, SUIT_W, SUIT_H, framebuf.MONO_HLSB)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "#":
                fb.pixel(x, y, 1)
    return (buf, SUIT_W, SUIT_H, framebuf.MONO_HLSB)


SUIT = [_suit_sprite(r) for r in _SUITS]


def rank_sprite(text):
    wd = len(text) * 16                       # ранг в масштабе 2
    buf = bytearray(((wd + 7) // 8) * 16)
    fb = framebuf.FrameBuffer(buf, wd, 16, framebuf.MONO_HLSB)
    for i, ch in enumerate(text):
        fb.blit(font.glyph(ch, 2), i * 16, 0)
    return (buf, wd, 16, framebuf.MONO_HLSB)


def back_sprite():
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
    return (buf, CARD_W, CARD_H, framebuf.RGB565)


BACK = back_sprite()


def draw_back(c, x, y):
    c.blit(BACK, x, y)                        # один вызов на всю рубашку


def draw_face(c, x, y, rank_spr, suit_idx, col):
    c.fill_rect(x, y, CARD_W, CARD_H, theme.WHITE)
    c.rect(x, y, CARD_W, CARD_H, theme.GREY)
    c.mono(rank_spr, x + (CARD_W - rank_spr[1]) // 2, y + (CARD_H - 16) // 2, col)
    c.mono(SUIT[suit_idx], x + 3, y + 3, col)
    c.mono(SUIT[suit_idx], x + CARD_W - SUIT_W - 3, y + CARD_H - SUIT_H - 3, col)