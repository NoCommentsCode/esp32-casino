# Пароли — во внутренней flash, вне git. На SD не кладём.
import json
import os
import time
import network

CREDS = "/data/wifi.json"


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


def sta(cfg, timeout=15):
    w = network.WLAN(network.STA_IF)
    w.active(True)
    if not w.isconnected():
        w.connect(cfg["ssid"], cfg["psk"])
        t0 = time.ticks_ms()
        while not w.isconnected():
            if time.ticks_diff(time.ticks_ms(), t0) > timeout * 1000:
                w.active(False)
                return None
            time.sleep_ms(200)
    return w.ifconfig()[0]


def ap(ssid="CASINO-SETUP"):
    network.WLAN(network.STA_IF).active(False)
    a = network.WLAN(network.AP_IF)
    a.active(True)
    try:
        a.config(essid=ssid, authmode=network.AUTH_OPEN)
    except Exception:
        a.config(essid=ssid)
    return a.ifconfig()[0]


def off():
    for iface in (network.STA_IF, network.AP_IF):
        try:
            network.WLAN(iface).active(False)
        except Exception:
            pass