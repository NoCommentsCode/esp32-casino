# src/core/rng.py — сид от аппаратного шума + выбор по весам (тестируется на ПК).
import random, os


class Rng:
    def __init__(self, seed=None):
        if seed is None:
            seed = int.from_bytes(os.urandom(4), "little")
        if hasattr(random, "Random"):
            self._r = random.Random(seed)
        else:
            random.seed(seed); self._r = random

    def randint(self, a, b): return self._r.randint(a, b)
    def random(self): return self._r.random()

    def pick_weighted(self, items, weights):
        x = self._r.random() * sum(weights)
        acc = 0
        for it, wt in zip(items, weights):
            acc += wt
            if x < acc:
                return it
        return items[-1]