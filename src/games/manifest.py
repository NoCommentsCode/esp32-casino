GAMES = (
    {"id": "slots",     "title": "SLOTS",     "module": "slots",     "icon": "slots", "min": 10, "max": 500, "ready": True},
    {"id": "roulette",  "title": "ROULETTE",  "module": "roulette",  "icon": "wheel", "min": 10, "max": 300, "ready": False},
    {"id": "races",     "title": "RACES",     "module": "races",     "icon": "horse", "min": 10, "max": 300, "ready": False},
    {"id": "blackjack", "title": "BLACKJACK", "module": "blackjack", "icon": "card",  "min": 10, "max": 500, "ready": False},
)


def load(meta):
    name = "games." + meta["module"]
    m = __import__(name)
    for part in name.split(".")[1:]:
        m = getattr(m, part)
    return m.GAME          # каждая игра экспортирует GAME = класс