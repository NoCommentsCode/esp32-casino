from games.base import Game, Outcome
from ui import theme
from ui.symbols import sprite, prepare

SYMBOLS = ("seven", "star", "dollar", "bell", "banana", "cherry", "lemon")
WEIGHTS = (2, 4, 5, 8, 12, 16, 20)
PAY3 = {"seven": 50, "star": 25, "dollar": 20, "bell": 15, "banana": 10, "cherry": 8, "lemon": 5}
PAY_PAIR = 1.3
PAY_2CHERRY = 2.5

WIN_X = (16, 88, 160)
WIN_Y = 64
WIN_W = 64
WIN_H = 112
CELL = 44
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
        prepare(SYMBOLS, CELL, theme.PANEL)                 # однократно, ~50-100 мс
        self.outcome = self.resolve(bet, self.ctx.rng)
        self.t = 0
        self.done = False
        self.pos = [0.0, 0.0, 0.0]
        self.dist = []
        for i, sym in enumerate(self.outcome.detail["reels"]):
            target = SYMBOLS.index(sym)
            base = 12 + i * 5
            self.dist.append(base + ((target - base) % 7))

    def update(self, dt):
        self.t += dt
        for i in range(3):
            u = min(1.0, self.t / STOP_MS[i])
            self.pos[i] = self.dist[i] * (1.0 - (1.0 - u) ** 3)
        self.done = self.t >= STOP_MS[2]
        return self.done

    def skip(self):
        self.t = STOP_MS[2]
        self.pos = [float(d) for d in self.dist]
        self.done = True

    def draw(self, c):
        cy = WIN_Y + WIN_H // 2
        for i in range(3):
            p = self.pos[i]
            k = int(p) % 7
            frac = p - int(p)
            x = WIN_X[i] + (WIN_W - CELL) // 2
            c.push_clip(WIN_X[i], WIN_Y, WIN_W, WIN_H)
            c.fill(theme.PANEL)                  # фон окна = фон спрайта
            for j in (-1, 0, 1, 2):
                y = int(cy + (j - frac) * CELL) - CELL // 2
                c.blit(sprite(SYMBOLS[(k + j) % 7], CELL, theme.PANEL), x, y)
            c.pop_clip()
        for x in WIN_X:
            c.rect(x - 2, WIN_Y - 2, WIN_W + 4, WIN_H + 4, theme.GOLD_D)
            c.rect(x - 1, WIN_Y - 1, WIN_W + 2, WIN_H + 2, theme.GOLD_D)

    def payline(self):
        return WIN_Y + WIN_H // 2


GAME = Slots