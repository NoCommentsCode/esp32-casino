# Колода, подсчёт очков, правило дилера, выплаты. Без железа и без кадров.
RANKS = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")
SUITS = ("S", "H", "D", "C")          # пики/черви/бубны/трефы


def new_deck(rng):
    d = list(range(52))
    for i in range(51, 0, -1):
        j = rng.randint(0, i)
        d[i], d[j] = d[j], d[i]
    return d


def rank(card): return card % 13
def suit(card): return card // 13


def total(cards):
    t = 0
    aces = 0
    for c in cards:
        r = rank(c)
        if r == 0:
            t += 11; aces += 1
        elif r >= 10:
            t += 10
        else:
            t += r + 1
    while t > 21 and aces:
        t -= 10; aces -= 1
    return t


def is_bj(cards):
    return len(cards) == 2 and total(cards) == 21


def payout(bet, player, dealer, doubled=False):
    pt, dt = total(player), total(dealer)
    pbj, dbj = is_bj(player), is_bj(dealer)
    stake = bet * 2 if doubled else bet
    if pbj and dbj:
        return stake, "PUSH"
    if pbj:
        return int(stake * 2.5), "BLACKJACK"
    if dbj:
        return 0, "DEALER BJ"
    if pt > 21:
        return 0, "BUST"
    if dt > 21:
        return stake * 2, "DEALER BUST"
    if pt > dt:
        return stake * 2, "WIN"
    if pt < dt:
        return 0, "LOSE"
    return stake, "PUSH"