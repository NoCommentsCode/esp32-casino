# tools/convert_assets.py — на ПК: PNG -> .rgb (RGB565 BE). Нужен Pillow.
# python tools/convert_assets.py "assets_src/*.png" --out src/assets/sprites --size 48
import argparse, glob, os, struct
from PIL import Image


def convert(src, dst, size=None, key=(255, 0, 255)):
    im = Image.open(src).convert("RGBA")
    if size:
        im = im.resize((size, size), Image.LANCZOS)
    w, h = im.size
    out = bytearray(w * h * 2)
    i = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = im.getpixel((x, y))
            if a < 128:
                r, g, b = key
            v = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
            out[i] = v >> 8; out[i + 1] = v & 0xFF
            i += 2
    with open(dst, "wb") as f:
        f.write(b"R5" + struct.pack("<HHBB", w, h, 0, 0)); f.write(out)
    return w, h, len(out) + 8


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--out", default="src/assets/sprites")
    ap.add_argument("--size", type=int, default=None)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    files = []
    for pat in args.inputs:
        files.extend(glob.glob(pat))
    for src in files:
        name = os.path.splitext(os.path.basename(src))[0]
        w, h, n = convert(src, os.path.join(args.out, name + ".rgb"), args.size)
        print("%-20s %dx%d %d bytes" % (name, w, h, n))