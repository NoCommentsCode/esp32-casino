# games/base.py
class Outcome:
    bet: int          # ставка
    payout: int       # сколько вернулось ВСЕГО (0 = проигрыш, bet = ничья)
    win: bool
    push: bool
    detail: dict      # {"reels": [...], "sector": 7, "cards": [...]} — для анимации/статистики

class Game:
    id: str; title: str; icon: str
    min_bet: int; max_bet: int
    interactive = False              # True только у блэкджека

    def __init__(self, ctx): ...
    def resolve(self, bet, rng) -> Outcome: ...   # ЧИСТАЯ логика, без железа
    def start(self, bet): ...                     # неинтерактивные: self.outcome = resolve(...)
    def update(self, dt) -> bool: ...             # True = анимация доиграна
    def draw(self, c): ...
    def skip(self): ...                           # мгновенно в финальное состояние
    def on_event(self, ev): ...                   # только interactive
    outcome = None                                # заполнен, когда раунд логически завершён