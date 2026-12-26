# События ввода. mod=True -> кнопка удерживается (быстрый шаг ставки).
EV_LEFT = 1
EV_RIGHT = 2
EV_CLICK = 3
EV_LONG = 4

NAMES = {EV_LEFT: "LEFT", EV_RIGHT: "RIGHT", EV_CLICK: "CLICK", EV_LONG: "LONG"}


class Event:
    __slots__ = ("kind", "mod")

    def __init__(self, kind, mod=False):
        self.kind = kind; self.mod = mod

    def __repr__(self):
        return "Event(%s%s)" % (NAMES.get(self.kind, self.kind), ", mod" if self.mod else "")