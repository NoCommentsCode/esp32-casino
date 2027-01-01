# python tools/make_qr.py --text "WIFI:S:CASINO-SETUP;T:nopass;;" --name wifi
# python tools/make_qr.py --text "http://casino.local/" --name web
import argparse, os, struct
import qrcode

ap = argparse.ArgumentParser()
ap.add_argument("--text", required=True)
ap.add_argument("--name", required=True)
ap.add_argument("--out", default="src/assets/qr")
a = ap.parse_args()

q = qrcode.QRCode(version=None, box_size=1, border=2,
                  error_correction=qrcode.constants.ERROR_CORRECT_L)
q.add_data(a.text)
q.make(fit=True)
m = q.get_matrix()
n = len(m)
stride = (n + 7) // 8
buf = bytearray(stride * n)
for y, row in enumerate(m):
    for x, on in enumerate(row):
        if on:
            buf[y * stride + (x >> 3)] |= 0x80 >> (x & 7)
os.makedirs(a.out, exist_ok=True)
p = os.path.join(a.out, a.name + ".m1")
with open(p, "wb") as f:
    f.write(b"M1" + struct.pack("<HH", n, n))
    f.write(buf)
print("%s: %dx%d, %d bytes" % (p, n, n, len(buf) + 6))