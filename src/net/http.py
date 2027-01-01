import socket
import time

HEAD_BUDGET = 400          # мс на заголовки: preconnect не должен вешать цикл
BODY_BUDGET = 400
TICK = 0.02                # короткий recv, чтобы успевать проверять дедлайн


def read_request(cl):
    cl.settimeout(TICK)
    t0 = time.ticks_ms()
    buf = b""
    while b"\r\n\r\n" not in buf:
        if time.ticks_diff(time.ticks_ms(), t0) > HEAD_BUDGET:
            return None                     # молчащий клиент — отпускаем
        try:
            chunk = cl.recv(256)
        except OSError:
            continue                        # EAGAIN
        if not chunk:
            return None
        buf += chunk
        if len(buf) > 2048:
            return None
    head, _, body = buf.partition(b"\r\n\r\n")
    lines = head.split(b"\r\n")
    parts = lines[0].split(b" ")
    if len(parts) < 2:
        return None
    method = parts[0].decode()
    path = parts[1].decode()
    clen = 0
    for ln in lines[1:]:
        if ln.lower().startswith(b"content-length:"):
            try:
                clen = int(ln.split(b":")[1])
            except Exception:
                clen = 0
    if clen > 4096:
        return None
    t1 = time.ticks_ms()
    while len(body) < clen:
        if time.ticks_diff(time.ticks_ms(), t1) > BODY_BUDGET:
            return None
        try:
            chunk = cl.recv(min(512, clen - len(body)))
        except OSError:
            continue
        if not chunk:
            break
        body += chunk
    return method, path, body


def respond(cl, status, ctype, body):
    if isinstance(body, str):
        body = body.encode()
    hdr = ("HTTP/1.1 %s\r\nContent-Type: %s\r\nContent-Length: %d\r\n"
           "Connection: close\r\nCache-Control: no-store\r\n\r\n"
           % (status, ctype, len(body)))
    cl.write(hdr.encode())
    mv = memoryview(body)
    for i in range(0, len(body), 1024):
        cl.write(mv[i:i + 1024])


def unquote(s):
    s = s.replace("+", " ")
    out = ""
    i = 0
    while i < len(s):
        if s[i] == "%" and i + 2 < len(s):
            try:
                out += chr(int(s[i + 1:i + 3], 16))
                i += 3
                continue
            except Exception:
                pass
        out += s[i]
        i += 1
    return out


def form(body):
    d = {}
    for pair in body.decode().split("&"):
        if "=" in pair:
            k, v = pair.split("=", 1)
            d[unquote(k)] = unquote(v)
    return d


class Server:
    def __init__(self, port=80):
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("0.0.0.0", port))
        self.sock.listen(2)
        self.sock.setblocking(False)

    def poll(self, handler):
        try:
            cl, addr = self.sock.accept()
        except OSError:
            return False
        try:
            req = read_request(cl)
            if req:
                status, ctype, body = handler(*req)
                respond(cl, status, ctype, body)
        except Exception as e:
            print("http:", e)
        finally:
            try:
                cl.close()
            except Exception:
                pass
        return True

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass