import io, json, os, re, sys, urllib.request
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICS = os.path.join(ROOT, "x_site", "pics")
HTML = os.path.join(ROOT, "壁纸.html")

urls = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
stamp = "20261204"
start = 0
for fn in os.listdir(PICS):
    m = re.match(r'^mv-%s-(\d+)\.jpg$' % stamp, fn)
    if m:
        start = max(start, int(m.group(1)))

added = []
for i, u in enumerate(urls, 1):
    try:
        raw = urllib.request.urlopen(u, timeout=60).read()
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        im.thumbnail((1440, 2560), Image.LANCZOS)
        name = "mv-%s-%03d.jpg" % (stamp, start + i)
        p = os.path.join(PICS, name)
        im.save(p, "JPEG", quality=88, optimize=True)
        added.append("pics/" + name)
        print("+", name, im.size, os.path.getsize(p) // 1024, "KB")
    except Exception as e:
        print("x", u, type(e).__name__, e)

if added:
    html = open(HTML, encoding="utf-8").read()
    m = re.search(r'var X_SEED = (\[.*?\]);', html, re.S)
    seed = json.loads(m.group(1))
    seed = [s for s in seed if s not in added] + added
    html = html[:m.start(1)] + json.dumps(seed, ensure_ascii=False) + html[m.end(1):]
    open(HTML, "w", encoding="utf-8").write(html)
    print("新增 %d 张，X_SEED 共 %d 条" % (len(added), len(seed)))