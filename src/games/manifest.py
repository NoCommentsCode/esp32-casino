GAMES = (
    {"id": "slots", "title": "SLOTS", "module": "slots", "icon": "slots",
     "min": 10, "max": 500, "ready": True},
    {"id": "roulette", "title": "ROULETTE", "module": "roulette", "icon": "wheel",
     "min": 10, "max": 300, "ready": True},
    {"id": "races", "title": "RACES", "module": "races", "icon": "horse",
     "min": 10, "max": 300, "ready": True,
     "pick": ("#1 x2.25", "#2 x3.9", "#3 x5.6", "#4 x9", "#5 x14", "#6 x25")},
    {"id": "blackjack", "title": "BLACKJACK", "module": "blackjack", "icon": "card",
     "min": 10, "max": 500, "ready": False},
)


def load(meta):
    name = "games." + meta["module"]
    m = __import__(name)
    for part in name.split(".")[1:]:
        m = getattr(m, part)
    return m.GAME