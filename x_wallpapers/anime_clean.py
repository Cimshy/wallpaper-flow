# -*- coding: utf-8 -*-
"""筛掉背景纯白/纯色、主体像立绘的白底图：统计边框像素接近白的比例，>35% 就删。
用法: python anime_clean.py [目录前缀]"""
import os, sys, json, re

try:
    from PIL import Image
except ImportError:
    Image = None
    for _cand in (r"C:\Users\29674\AppData\Local\Programs\Python\Python311\python.exe",
                  r"C:\Users\29674\AppData\Local\Programs\Python\Python312\python.exe",
                  r"C:\Python313\python.exe"):
        if os.path.isfile(_cand):
            os.execv(_cand, [_cand, os.path.abspath(__file__)] + sys.argv[1:])
    raise SystemExit('缺少 Pillow，且找不到可用的本机 python')

BASE = os.path.dirname(os.path.abspath(__file__))
LIB = os.environ.get('BZL_LIB') or r'D:\壁纸流图库\pics'
PICS = LIB if os.path.isdir(LIB) or os.path.isdir(os.path.dirname(LIB)) else \
    os.path.abspath(os.path.join(BASE, '..', 'x_site', 'pics'))
HTML = os.path.abspath(os.path.join(BASE, '..', '壁纸.html'))


def white_ratio(path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    im.thumbnail((240, 240))
    w, h = im.size
    px = im.load()
    edge = []
    for x in range(w):
        edge.append(px[x, 0]); edge.append(px[x, h - 1])
    for y in range(h):
        edge.append(px[0, y]); edge.append(px[w - 1, y])
    white = sum(1 for r, g, b in edge if r > 240 and g > 240 and b > 240)
    return white / max(1, len(edge))


def main():
    prefix = sys.argv[1] if len(sys.argv) > 1 else "an-"
    removed = []
    for f in sorted(os.listdir(PICS)):
        if not f.startswith(prefix) or not f.endswith(".jpg"):
            continue
        p = os.path.join(PICS, f)
        try:
            r = white_ratio(p)
        except Exception:
            continue
        if r > 0.35:
            removed.append("pics/" + f)
            os.remove(p)
            print("  - %s 白底 %.0f%%" % (f, r * 100))
    if not removed:
        print("无需清理")
        return
    # 本地图库模式下页面运行时扫目录，不需要改 X_SEED
    if os.path.abspath(PICS) != os.path.abspath(os.path.join(BASE, '..', 'x_site', 'pics')):
        print("删除 %d 张（本地图库，无需改 X_SEED）" % len(removed))
        return
    html = open(HTML, encoding='utf-8').read()
    m = re.search(r'var X_SEED = (\[.*?\]);', html, re.S)
    seed = json.loads(m.group(1))
    seed = [s for s in seed if s not in removed]
    html = html[:m.start(1)] + json.dumps(seed, ensure_ascii=False) + html[m.end(1):]
    open(HTML, 'w', encoding='utf-8').write(html)
    print("删除 %d 张，X_SEED 剩 %d 条" % (len(removed), len(seed)))


if __name__ == '__main__':
    main()