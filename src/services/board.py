SIZE = 5


class Board:
    def __init__(self, storage):
        self.st = storage
        rows = storage.load("board", [])
        self.rows = rows if isinstance(rows, list) else []

    def qualifies(self, value):
        if value <= 0:
            return False
        if len(self.rows) < SIZE:
            return not any(r["v"] == value for r in self.rows)
        return value > self.rows[-1]["v"]

    def add(self, name, value, game):
        self.rows.append({"n": name, "v": int(value), "g": game})
        self.rows.sort(key=lambda r: -r["v"])
        del self.rows[SIZE:]
        self.st.save("board", self.rows)

    def reset(self):
        self.rows = []
        self.st.save("board", self.rows)