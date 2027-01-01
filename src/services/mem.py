# Освобождение всех известных кэшей перед тяжёлыми операциями (WiFi).
import gc


def free_kb():
    gc.collect()
    return gc.mem_free() // 1024


def release_all():
    for mod, attr in (("ui.symbols", "_cache"),
                      ("core.font", "_cache"),
                      ("hal.renderer", "_pals"),
                      ("hal.renderer", "_spans")):
        try:
            m = __import__(mod)
            for part in mod.split(".")[1:]:
                m = getattr(m, part)
            getattr(m, attr).clear()
        except Exception:
            pass
    try:
        from hal.renderer import Canvas
        Canvas._views = {}
    except Exception:
        pass
    
    try:
        from ui import cards
        cards.release()
    except Exception:
        pass
    gc.collect()
    return gc.mem_free() // 1024