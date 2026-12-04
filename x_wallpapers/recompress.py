import os, sys
from PIL import Image

PICS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "x_site", "pics")
MAX = int(sys.argv[1]) if len(sys.argv) > 1 else 1440
Q = int(sys.argv[2]) if len(sys.argv) > 2 else 78

before = after = 0
n = 0
for fn in sorted(os.listdir(PICS)):
    if not fn.lower().endswith(".jpg"):
        continue
    p = os.path.join(PICS, fn)
    s0 = os.path.getsize(p)
    before += s0
    try:
        im = Image.open(p).convert("RGB")
        w, h = im.size
        if max(w, h) > MAX:
            im = im.copy()
            im.thumbnail((MAX, MAX * 2), Image.LANCZOS)
        tmp = p + ".tmp"
        im.save(tmp, "JPEG", quality=Q, optimize=True, progressive=True)
        if os.path.getsize(tmp) < s0:
            os.replace(tmp, p)
        else:
            os.remove(tmp)
    except Exception as e:
        print("x", fn, type(e).__name__)
    after += os.path.getsize(p)
    n += 1

print("处理 %d 张  %.1f MB -> %.1f MB" % (n, before / 1048576, after / 1048576))