# Шрифт 8x8, шаг 9 px -> максимум 26 символов в строке (233 px).
from ui import theme

HUD_H = 22
HINT_Y = 216


def hud(c, balance, bet):
    c.fill_rect(0, 0, 240, HUD_H, theme.PANEL)
    c.hline(0, HUD_H, 240, theme.GOLD_D)
    c.text(6, 7, "BAL $%d" % balance, theme.GOLD)
    c.text(234, 7, "BET $%d" % bet, theme.CYAN, align="r")


def title(c, s, y=28):
    c.text(120, y, s, theme.WHITE, scale=2, align="c")


def hints(c, line1, line2=""):
    c.fill_rect(0, HINT_Y - 4, 240, 240 - HINT_Y + 4, theme.PANEL)
    c.text(120, HINT_Y, line1[:26], theme.GREY, align="c")
    if line2:
        c.text(120, HINT_Y + 11, line2[:26], theme.GREY, align="c")


def menu_list(c, items, index, y0=62, row_h=30):
    n = len(items)
    top = 0 if n <= 5 else max(0, min(index - 2, n - 5))
    for k in range(top, min(top + 5, n)):
        y = y0 + (k - top) * row_h
        sel = (k == index)
        ready = items[k].get("ready", True)
        if sel:
            c.fill_rect(8, y - 5, 224, 26, theme.PANEL)
            c.rect(8, y - 5, 224, 26, theme.GOLD_D)
            c.text(16, y, ">", theme.GOLD, scale=2)
        col = (theme.GOLD if sel else theme.GREY) if ready else theme.RED_D
        c.text(36, y, items[k]["title"], col, scale=2)
        if not ready:
            c.text(232, y + 4, "SOON", theme.RED_D, align="r")


def big_value(c, s, y=96, col=None):
    c.text(120, y, s, theme.GOLD if col is None else col, scale=4, align="c", spacing=0)