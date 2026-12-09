# -*- coding: utf-8 -*-
import os, glob, sys
from PIL import Image, ImageDraw

LIB = r"D:\壁纸流图库\pics"
files = []
for pat in ("mv-*.jpg", "ai-*.jpg", "p*.jpg"):
    files += glob.glob(os.path.join(LIB, pat))
files = sorted(set(files), key=os.path.basename)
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
        name = os.path.splitext(os.path.basename(f))[0]
        short = name.replace("mv-2026", "m").replace("ai-2026", "a")[:12]
        try:
            im = Image.open(f).convert("RGB")
        except Exception:
            continue
        im.thumbnail((TW - 4, TH - 4))
        x = (i % COLS) * TW
        y = (i // COLS) * TH
        sheet.paste(im, (x + (TW - im.width) // 2, y + (TH - im.height) // 2))
        d.rectangle([x, y, x + 78, y + 14], fill=(0, 0, 0))
        d.text((x + 2, y + 2), short, fill=(255, 255, 0))
    out = os.path.join(tmp, "pm%d.jpg" % si)
    sheet.save(out, quality=90)
    print(out, len(chunk))