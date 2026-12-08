# -*- coding: utf-8 -*-
import os, glob, re, sys
from PIL import Image, ImageDraw

LIB = r"D:\壁纸流图库\pics"
prefix = sys.argv[1] if len(sys.argv) > 1 else "an-20261208-"
lo = int(sys.argv[2]) if len(sys.argv) > 2 else 0
hi = int(sys.argv[3]) if len(sys.argv) > 3 else 999
files = sorted(glob.glob(os.path.join(LIB, prefix + "*.jpg")))
def num_of(f):
    m = re.search(r"(\d{3})\.jpg", f)
    return int(m.group(1)) if m else -1
files = [f for f in files if lo <= num_of(f) <= hi]
print("候选", len(files))
COLS, ROWS = 6, 4
TW, TH = 190, 285
per = COLS * ROWS
tmp = os.environ.get("TEMP", r"C:\Users\29674\AppData\Local\Temp")
for si in range((len(files) + per - 1) // per):
    chunk = files[si * per:(si + 1) * per]
    sheet = Image.new("RGB", (COLS * TW, ROWS * TH), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(chunk):
        num = "%03d" % num_of(f)
        try:
            im = Image.open(f).convert("RGB")
        except Exception:
            continue
        im.thumbnail((TW - 4, TH - 4))
        x = (i % COLS) * TW
        y = (i // COLS) * TH
        sheet.paste(im, (x + (TW - im.width) // 2, y + (TH - im.height) // 2))
        d.rectangle([x, y, x + 36, y + 16], fill=(0, 0, 0))
        d.text((x + 3, y + 3), num, fill=(255, 255, 0))
    out = os.path.join(tmp, "sheet%d.jpg" % si)
    sheet.save(out, quality=88)
    print(out, len(chunk))