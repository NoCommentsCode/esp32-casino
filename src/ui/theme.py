# src/ui/theme.py — цвета в порядке байтов дисплея (framebuf LE, ST7789 BE).
def rgb(r, g, b):
    v = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
    return ((v & 0xFF) << 8) | (v >> 8)


def dim(c, f):
    v = ((c & 0xFF) << 8) | (c >> 8)
    r = int(((v >> 11) & 0x1F) * f); g = int(((v >> 5) & 0x3F) * f); b = int((v & 0x1F) * f)
    v = (r << 11) | (g << 5) | b
    return ((v & 0xFF) << 8) | (v >> 8)


BG     = rgb(10, 6, 24)
PANEL  = rgb(28, 14, 48)
GOLD   = rgb(255, 200, 40)
GOLD_D = dim(GOLD, 0.35)
RED    = rgb(235, 45, 70)
RED_D  = dim(RED, 0.35)
YELLOW = rgb(250, 230, 60)
ORANGE = rgb(255, 140, 30)
WHITE  = rgb(255, 255, 255)
GREY   = rgb(120, 120, 140)
GREEN  = rgb(60, 220, 120)
GREEN_D = dim(GREEN, 0.35)
CYAN   = rgb(80, 220, 255)
TRANS  = rgb(255, 0, 255)     # key-цвет спрайтов
FONT_SPACING = 1