# Освобождение кэшей: постепенное, от мелкого к крупному.
import gc


def _clear(mod, attr):
    try:
        m = __import__(mod)
        for part in mod.split(".")[1:]:
            m = getattr(m, part)
        getattr(m, attr).clear()
    except Exception:
        pass


def free_kb():
    gc.collect()
    return gc.mem_free() // 1024


def release_all():
    _clear("ui.symbols", "_cache")
    _clear("core.font", "_cache")
    _clear("hal.renderer", "_pals")
    _clear("hal.renderer", "_spans")
    try:
        from ui import cards
        cards.release()
    except Exception:
        pass
    gc.collect()
    gc.collect()
    return gc.mem_free() // 1024


def ensure(nbytes):
    """Гарантирует nbytes свободной кучи, при нужде вычищая кэши."""
    gc.collect()
    if gc.mem_free() >= nbytes:
        return True
    _clear("core.font", "_cache")
    _clear("hal.renderer", "_pals")
    _clear("hal.renderer", "_spans")
    gc.collect()
    if gc.mem_free() >= nbytes:
        return True
    release_all()
    return gc.mem_free() >= nbytes