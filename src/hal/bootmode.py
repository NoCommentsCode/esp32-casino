# Режимы загрузки: 0 заставка, 1 веб, 2 сразу главное меню.
import machine

NORMAL, WEB, MENU = 0, 1, 2


def go(nvs, mode):
    nvs.put_many((("bmode", mode),))
    machine.reset()