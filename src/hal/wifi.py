import json
import os
import time
import network

CREDS = "/data/wifi.json"
MIN_KB = 55                  # минимум свободной кучи перед инициализацией


def load():
    try:
        with open(CREDS) as f:
            return json.load(f)
    except Exception:
        return None


def save(ssid, psk):
    try:
        os.mkdir("/data")
    except OSError:
        pass
    with open(CREDS, "w") as f:
        json.dump({"ssid": ssid, "psk": psk}, f)


def off():
    for iface in (network.STA_IF, network.AP_IF):
        try:
            network.WLAN(iface).active(False)
        except Exception:
            pass


def _enough():
    import gc
    gc.collect()
    kb = gc.mem_free() // 1024
    if kb < MIN_KB:
        raise OSError("low heap: %d KB, need %d" % (kb, MIN_KB))


def sta(cfg, timeout=15):
    _enough()
    off()
    w = network.WLAN(network.STA_IF)
    w.active(True)
    if not w.isconnected():
        w.connect(cfg["ssid"], cfg["psk"])
        t0 = time.ticks_ms()
        while not w.isconnected():
            if time.ticks_diff(time.ticks_ms(), t0) > timeout * 1000:
                off()
                return None
            time.sleep_ms(200)
    return w.ifconfig()[0]


def ap(ssid="CASINO-SETUP"):
    _enough()
    off()
    a = network.WLAN(network.AP_IF)
    a.active(True)
    try:
        a.config(essid=ssid, authmode=network.AUTH_OPEN)
    except Exception:
        a.config(essid=ssid)
    return a.ifconfig()[0]