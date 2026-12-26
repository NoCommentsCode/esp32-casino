# Логика (resolve) отделена от показа: тот же resolve() крутится на ПК в sim_rtp.py.
from games.base import Game, Outcome
from ui import theme
from ui.symbols import draw as draw_symbol

SYMBOLS = ("seven", "star", "dollar", "bell", "banana", "cherry", "lemon")
WEIGHTS = (2, 4, 5, 8, 12, 16, 20)
PAY3 = {"seven": 50, "star": 25, "dollar": 20, "bell": 15, "banana": 10, "cherry": 8, "lemon": 5}
PAY_PAIR = 1.3          # соседняя пара
PAY_2CHERRY = 2.5       # две вишни в любой позиции

WIN_X = (16, 88, 160)
WIN_Y = 76
WIN_W = 64
WIN_H = 88
STOP_MS = (900, 1250, 1600)


def multiplier(reels):
    if reels[0] == reels[1] == reels[2]:
        return PAY3[reels[0]]
    if reels.count("cherry") == 2:
        return PAY_2CHERRY
    if reels[0] == reels[1] or reels[1] == reels[2]:
        return PAY_PAIR
    return 0.0


class Slots(Game):
    id, title, icon = "slots", "SLOTS", "slots"
    min_bet, max_bet = 10, 500

    def resolve(self, bet, rng):
        reels = [rng.pick_weighted(SYMBOLS, WEIGHTS) for _ in range(3)]
        m = multiplier(reels)
        return Outcome(bet, int(bet * m), detail={"reels": reels, "mult": m})

    def start(self, bet):
        self.outcome = self.resolve(bet, self.ctx.rng)   # исход известен сразу
        self.t = 0
        self.done = False
        self.pos = [0.0, 0.0, 0.0]
        self.dist = []
        for i, sym in enumerate(self.outcome.detail["reels"]):
            target = SYMBOLS.index(sym)
            base = 12 + i * 5
            self.dist.append(base + ((target - base) % 7))   # финиш точно на target

    def update(self, dt):
        self.t += dt
        for i in range(3):
            u = min(1.0, self.t / STOP_MS[i])
            self.pos[i] = self.dist[i] * (1.0 - (1.0 - u) ** 3)   # ease-out cubic
        self.done = self.t >= STOP_MS[2]
        return self.done

    def skip(self):
        self.t = STOP_MS[2]
        self.pos = [float(d) for d in self.dist]
        self.done = True

    def draw(self, c):
        for i in range(3):
            p = self.pos[i]
            k = int(p) % 7
            y = WIN_Y - int((p - int(p)) * WIN_H)
            c.push_clip(WIN_X[i], WIN_Y, WIN_W, WIN_H)
            cx = WIN_X[i] + WIN_W // 2
            draw_symbol(c, SYMBOLS[k], cx, y + WIN_H // 2)
            draw_symbol(c, SYMBOLS[(k + 1) % 7], cx, y + WIN_H + WIN_H // 2)
            c.pop_clip()


GAME = Slots