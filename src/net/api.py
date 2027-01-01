import json
from hal import wifi

SETUP_PAGE = (
    "<!doctype html><meta charset=utf-8>"
    "<meta name=viewport content='width=device-width,initial-scale=1'>"
    "<title>CASINO SETUP</title>"
    "<style>body{background:#0A0618;color:#FFC828;font:16px system-ui;padding:24px}"
    "input{width:100%;padding:12px;margin:8px 0;background:#1C0E30;color:#fff;"
    "border:1px solid #FFC828;border-radius:8px;font-size:16px}"
    "button{width:100%;padding:14px;background:#FFC828;color:#0A0618;border:0;"
    "border-radius:8px;font-weight:700;font-size:16px}</style>"
    "<h1>CASINO</h1><p>Wi-Fi setup</p>"
    "<form method=POST action='/setup'>"
    "<input name=ssid placeholder='SSID' required>"
    "<input name=psk type=password placeholder='password'>"
    "<button>SAVE</button></form>"
    "<p style='color:#78788C;font-size:13px'>Then exit web mode on the device "
    "(long press) and open LOANS again.</p>"
)


def _json(obj):
    return "200 OK", "application/json", json.dumps(obj)


def state(ctx):
    s = ctx.stats
    d = s.data
    career = ctx.cfg.ECONOMY["mode"] == "career"
    ln = ctx.loan
    games = {}
    for gid, g in d["games"].items():
        games[gid] = {
            "rounds": g["rounds"], "wins": g["wins"],
            "rtp": round(g["payout"] / g["turnover"], 4) if g["turnover"] else 0,
            "best_win": g["best_win"],
        }
    return {
        "mode": ctx.cfg.ECONOMY["mode"],
        "balance": ctx.wallet.balance,
        "bet": ctx.wallet.bet,
        "peak": ctx.wallet.peak,
        "broke": ctx.wallet.balance < ctx.cfg.ECONOMY["bet_min"],
        "loan": {"principal": ln.principal if career else 0,
                 "debt": ln.debt if career else 0,
                 "cap": int(ln.principal * 2) if career else 0,
                 "rounds": ln.rounds if career else 0,
                 "max": 1000},
        "stats": {"rounds": d["rounds"], "wins": d["wins"], "losses": d["losses"],
                  "pushes": d["pushes"], "rtp": round(s.rtp(), 4),
                  "best_balance": d["best_balance"], "best_win": d["best_win"],
                  "best_streak": d["best_streak"], "streak": d["streak"]},
        "games": games,
    }


KINDS = ("take", "pay", "rake", "accr", "restr")


def history(ctx, limit=30):
    tot = dict.fromkeys(KINDS, 0)
    ev = []
    for e in ctx.storage.tail("loans", limit=limit):
        k = e.get("k")
        if k not in tot:
            continue                        # мусор в таблицу не пускаем
        tot[k] += e.get("amt", 0)
        ev.append(e)
    ev.reverse()                            # свежие сверху
    return {"events": ev, "totals": tot}


def handle(ctx, method, path, body, page, ap_mode):
    if ap_mode:
        if path == "/":
            return "200 OK", "text/html; charset=utf-8", SETUP_PAGE
        if path == "/setup" and method == "POST":
            from net.http import form
            f = form(body)
            if f.get("ssid"):
                wifi.save(f["ssid"], f.get("psk", ""))
                ctx.persist()
                return ("200 OK", "text/html; charset=utf-8",
                        "<meta charset=utf-8><body style='background:#0A0618;color:#FFC828;"
                        "font:18px system-ui;padding:24px'>Saved. Exit web mode on the device "
                        "(long press) and open LOANS again.")
            return "400 Bad Request", "text/plain", "ssid required"
        return "404 Not Found", "text/plain", "not found"

    if path == "/" or path.startswith("/index"):
        if page is None:
            return "500 Internal Server Error", "text/plain", "no /www/index.html"
        return "200 OK", "text/html; charset=utf-8", page
    if path == "/api/state":
        return _json(state(ctx))
    if path == "/api/history":
        return _json(history(ctx))
    if method != "POST":
        return "404 Not Found", "text/plain", "not found"
    if ctx.cfg.ECONOMY["mode"] != "career":
        return _json({"ok": False, "err": "ARCADE MODE"})

    try:
        arg = json.loads(body) if body else {}
    except Exception:
        arg = {}
    amt = int(arg.get("amount", 0))
    ln = ctx.loan
    w = ctx.wallet
    broke = w.balance < ctx.cfg.ECONOMY["bet_min"]

    if path == "/api/loan":
        if amt <= 0 or amt > 500:
            return _json({"ok": False, "err": "1..500"})
        if not ln.take(amt, topup=broke):
            return _json({"ok": False, "err": "LIMIT 1000" if ln.active() else "LOAN ACTIVE"})
        w.balance += amt
        ctx.storage.append("loans", {"k": "take", "amt": amt, "debt": ln.debt})
    elif path == "/api/pay":
        if w.balance <= 0:
            return _json({"ok": False, "err": "NO FUNDS"})
        if ln.debt <= 0:
            return _json({"ok": False, "err": "NO DEBT"})
        amt = min(amt, w.balance, ln.debt)
        if amt <= 0:
            return _json({"ok": False, "err": "AMOUNT?"})
        ln.pay(amt)
        w.balance -= amt
        ctx.storage.append("loans", {"k": "pay", "amt": amt, "debt": ln.debt})
    elif path == "/api/restructure":
        cut = ln.restructure()
        ctx.storage.append("loans", {"k": "restr", "amt": cut, "debt": ln.debt})
    else:
        return "404 Not Found", "text/plain", "not found"

    ctx.save_state()
    ctx.persist()
    return _json({"ok": True, "state": state(ctx)})