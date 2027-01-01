# pip install qrcode
# python tools/make_qr.py --text "WIFI:S:CASINO-SETUP;T:nopass;;" --name wifi
# python tools/make_qr.py --text "http://casino.local/" --name web
import argparse, os, struct
import qrcode

ap = argparse.ArgumentParser()
ap.add_argument("--text", required=True)
ap.add_argument("--name", required=True)
ap.add_argument("--target", type=int, default=164)   # размер картинки на экране
ap.add_argument("--out", default="src/assets/qr")
a = ap.parse_args()

q = qrcode.QRCode(version=None, box_size=1, border=4,
                  error_correction=qrcode.constants.ERROR_CORRECT_L)
q.add_data(a.text)
q.make(fit=True)
m = q.get_matrix()
n = len(m)
scale = max(1, a.target // n)
N = n * scale
stride = (N + 7) // 8
buf = bytearray(stride * N)
for y in range(n):
    for x in range(n):
        if m[y][x]:
            for dy in range(scale):
                base = (y * scale + dy) * stride
                for dx in range(scale):
                    X = x * scale + dx
                    buf[base + (X >> 3)] |= 0x80 >> (X & 7)

os.makedirs(a.out, exist_ok=True)
p = os.path.join(a.out, a.name + ".m1")
with open(p, "wb") as f:
    f.write(b"M1" + struct.pack("<HH", N, N))
    f.write(buf)
print("%s: %d модулей x%d = %dx%d px, %d байт" % (p, n, scale, N, N, len(buf) + 6))