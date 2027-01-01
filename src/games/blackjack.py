# Блэкджек: одна колода на раунд, дилер добирает до 17, BJ 3:2, DOUBLE на первых двух картах.
import framebuf
from games.base import Game, Outcome
from games.bjcore import new_deck, rank, suit, total, is_bj, payout, RANKS
from core.events import EV_LEFT, EV_RIGHT, EV_CLICK
from ui import theme, cards

CARD_W, CARD_H = cards.CARD_W, cards.CARD_H
STEP_X, X0 = 28, 26
FIELD_W = 206                                  # от X0 до правого края поля
DEALER_Y, PLAYER_Y, ACT_Y = 54, 112, 172
DEAL_MS, DEALER_MS = 160, 380
ACTIONS = ("HIT", "STAND", "DOUBLE")
ACT_X = (48, 88, 144)


def _mono(text):
    wd = len(text) * 8
    buf = bytearray(((wd + 7) // 8) * 8)
    fb = framebuf.FrameBuffer(buf, wd, 8, framebuf.MONO_HLSB)
    fb.text(text, 0, 0, 1)
    return (buf, wd, 8, framebuf.MONO_HLSB)


_RANK = [cards.rank_sprite(r) for r in RANKS]
_ACT = [_mono(a) for a in ACTIONS]


def _step(n):
    if n <= 1:
        return STEP_X
    s = (FIELD_W - CARD_W) // (n - 1)
    return STEP_X if s >= STEP_X else s        # длинная рука — веер плотнее


class Blackjack(Game):
    id, title, icon = "blackjack", "BLACKJACK", "card"
    min_bet, max_bet = 10, 500
    interactive = True
    hint_play = "ROTATE=CHOOSE CLICK=OK"

    def start(self, bet):
        self.bet0 = bet
        self.doubled = False
        self.deck = new_deck(self.ctx.rng)
        self.di = 0
        self.player = []
        self.dealer = []
        self.hidden = True
        self.state = "deal"
        self.step = 0
        self.timer = 0
        self.act = 0
        self.why = ""
        self.outcome = None

    def _can_double(self):
        return (len(self.player) == 2 and not self.doubled
                and self.ctx.wallet.balance >= self.bet0)

    def _finish(self):
        self.hidden = False
        stake = self.bet0 * 2 if self.doubled else self.bet0
        pay, why = payout(self.bet0, self.player, self.dealer, self.doubled)
        self.why = why
        self.outcome = Outcome(stake, pay, detail={
            "why": why, "p": total(self.player), "d": total(self.dealer)})
        self.state = "done"

    def update(self, dt):
        st = self.state
        if st == "deal":
            self.timer += dt
            if self.timer >= DEAL_MS:
                self.timer = 0
                k = self.step; self.step += 1
                c = self.deck[self.di]; self.di += 1
                if k & 1:
                    self.dealer.append(c)
                else:
                    self.player.append(c)
                if self.step >= 4:
                    if is_bj(self.player) or is_bj(self.dealer):
                        self._finish()
                    else:
                        self.state = "player"
        elif st == "hit":
            self.timer += dt
            if self.timer >= DEAL_MS:
                self.timer = 0
                t = total(self.player)
                if t > 21:
                    self._finish()
                elif t == 21 or self.doubled:
                    self.hidden = False
                    self.state = "dealer"
                else:
                    self.state = "player"
        elif st == "dealer":
            self.timer += dt
            if self.timer >= DEALER_MS:
                self.timer = 0
                if total(self.dealer) < 17:
                    self.dealer.append(self.deck[self.di]); self.di += 1
                else:
                    self._finish()
        return self.state == "done"

    def on_event(self, ev):
        if self.state != "player":
            return
        n = 3 if self._can_double() else 2
        if self.act >= n:
            self.act = 0
        if ev.kind == EV_RIGHT:
            self.act = (self.act + 1) % n
        elif ev.kind == EV_LEFT:
            self.act = (self.act - 1) % n
        elif ev.kind == EV_CLICK:
            a = self.act
            if a == 2:
                if not self.ctx.wallet.place(self.bet0):
                    return
                self.doubled = True
                self.ctx.save_state()
            if a == 1:
                self.hidden = False
                self.state = "dealer"
                self.timer = DEALER_MS
            else:
                self.player.append(self.deck[self.di]); self.di += 1
                self.state = "hit"
                self.timer = 0
            self.act = 0

    def skip(self):
        pass                        # решения игрока пропускать нельзя
    
    def _card(self, c, card, x, y, face):
        if not face:
            cards.draw_back(c, x, y)
            return
        s = suit(card)
        col = theme.RED if s == 1 or s == 2 else theme.BG
        cards.draw_face(c, x, y, _RANK[rank(card)], s, col)

    def draw_bg(self, c):
        c.text(4, DEALER_Y + 4, "D", theme.GREY)
        c.text(4, PLAYER_Y + 4, "P", theme.GREY)

    def draw(self, c):
        n = len(self.dealer)
        st = _step(n)
        for i, card in enumerate(self.dealer):
            self._card(c, card, X0 + i * st, DEALER_Y, not (self.hidden and i == 1))
        n = len(self.player)
        st = _step(n)
        for i, card in enumerate(self.player):
            self._card(c, card, X0 + i * st, PLAYER_Y, True)
        dt = "?" if self.hidden else str(total(self.dealer))
        c.text(4, DEALER_Y + 18, dt, theme.GREY)
        c.text(4, PLAYER_Y + 18, str(total(self.player)), theme.GOLD)
        if self.state == "player":
            n = 3 if self._can_double() else 2
            for i in range(3):
                spr = _ACT[i]
                ok = i < n
                sel = ok and i == self.act
                col = theme.GOLD if sel else (theme.GREY if ok else theme.RED_D)
                if sel:
                    c.fill_rect(ACT_X[i] - 4, ACT_Y - 3, spr[1] + 8, 14, theme.PANEL)
                c.mono(spr, ACT_X[i], ACT_Y, col)
        elif self.state == "done":
            c.text(120, ACT_Y, self.why, theme.CYAN, align="c")


GAME = Blackjack