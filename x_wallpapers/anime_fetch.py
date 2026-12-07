# -*- coding: utf-8 -*-
r"""动漫/漫剧美女壁纸抓取：Konachan + Yande.re + Safebooru（全部 rating:safe / 全年龄）
用法: python anime_fetch.py [张数]
输出: D:\壁纸流图库\pics\an-YYYYMMDD-NNN.jpg（本地图库，不进程序包）
      本地库不存在时回落到 ../x_site/pics
"""
import io, json, os, re, sys, time, hashlib, random, urllib.parse, urllib.request
from datetime import date

try:
    from PIL import Image
except ImportError:
    Image = None

# 沙箱自带的 python 没有 PIL，抓到原图会不压缩直接落盘（单张能到几 MB）。
# 一旦发现 PIL 缺失，直接把进程交给本机装了 Pillow 的 python 重新执行自己。
if Image is None:
    for _cand in (r"C:\Users\29674\AppData\Local\Programs\Python\Python311\python.exe",
                  r"C:\Users\29674\AppData\Local\Programs\Python\Python312\python.exe",
                  r"C:\Python313\python.exe"):
        if os.path.isfile(_cand):
            print('PIL 缺失，用 %s 重新执行' % _cand)
            os.execv(_cand, [_cand, os.path.abspath(__file__)] + sys.argv[1:])

BASE = os.path.dirname(os.path.abspath(__file__))
LIB = os.environ.get('BZL_LIB') or r'D:\壁纸流图库\pics'
PICS = LIB if os.path.isdir(LIB) or os.path.isdir(os.path.dirname(LIB)) else \
    os.path.abspath(os.path.join(BASE, '..', 'x_site', 'pics'))
HTML = os.path.abspath(os.path.join(BASE, '..', '壁纸.html'))
SEEN = os.path.join(BASE, 'seen_anime.txt')
PROXY = {"http": 'http://127.0.0.1:7897', "https": 'http://127.0.0.1:7897'}
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/128.0 Safari/537.36"}
OP = urllib.request.build_opener(urllib.request.ProxyHandler(PROXY))

QUERIES = [
    "1girl solo upper_body", "1girl solo portrait looking_at_viewer",
    "1girl solo close-up", "1girl solo dress looking_at_viewer",
    "1girl solo kimono upper_body", "1girl solo hanfu upper_body",
    "1girl solo smile upper_body", "1girl solo long_hair upper_body",
    "1girl solo black_dress upper_body", "1girl solo white_dress upper_body",
    "1girl solo flowers upper_body", "1girl solo night upper_body",
    "1girl solo city upper_body", "1girl solo outdoors upper_body",
    "1girl solo indoors upper_body", "1girl solo water upper_body",
    "1girl solo sky upper_body", "1girl solo red_dress upper_body",
]
# 排除词：血腥/猎奇/低质
BLOCK = ("guro", "gore", "comic", "multiple_views", "chibi", "sketch", "monochrome",
         "greyscale", "sketchbook", "censored", "text", "watermark", "lowres",
         "white_background", "simple_background", "transparent_background",
         "grey_background", "no_humans", "back", "from_behind", "silhouette",
         # 男性/非女性主体
         "1boy", "2boys", "multiple_boys", "male_focus", "yaoi", "bara",
         # 幼态/儿童向，一律不要
         "loli", "child", "kids", "toddler", "kindergarten", "elementary_school",
         # 截图、设定集、版式类
         "screenshot", "software", "ui", "interface", "photoshop", "sai",
         "commission", "artist_name", "logo", "signature", "dated", "border",
         "letterboxed", "split_screen", "panels", "character_sheet", "reference_sheet",
         "cosplay", "photo", "realistic")


def http_get(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    return OP.open(req, timeout=timeout).read()


def fetch_json(url):
    return json.loads(http_get(url))


def rank_ok(p, w, h):
    if not w or not h:
        return False
    if w < 1000 and h < 1400:
        return False
    return True


def tags_ok(tags):
    t = " " + (tags or "").replace(" ", " ") + " "
    return not any((" " + b + " ") in t for b in BLOCK)


def collect(n_want):
    items = []
    random.shuffle(QUERIES)
    for q in QUERIES:
        for src in ("konachan", "yandere", "safebooru"):
            try:
                if src == "konachan":
                    u = ("https://konachan.net/post.json?tags=%s+rating:safe&limit=40&page=%d"
                         % (urllib.parse.quote(q), random.randint(1, 12)))
                    for p in fetch_json(u):
                        items.append((src, p.get("file_url"), p.get("tags", ""),
                                      p.get("width"), p.get("height"), str(p.get("id"))))
                elif src == "yandere":
                    u = ("https://yande.re/post.json?tags=%s+rating:safe&limit=40&page=%d"
                         % (urllib.parse.quote(q), random.randint(1, 12)))
                    for p in fetch_json(u):
                        items.append((src, p.get("file_url"), p.get("tags", ""),
                                      p.get("width"), p.get("height"), str(p.get("id"))))
                else:
                    u = ("https://safebooru.org/index.php?page=dapi&s=post&q=index&json=1"
                         "&limit=40&pid=%d&tags=%s" % (random.randint(1, 30), urllib.parse.quote(q)))
                    for p in fetch_json(u):
                        url = "https://safebooru.org/images/%s/%s" % (p.get("directory"), p.get("image"))
                        items.append((src, url, p.get("tags", ""),
                                      p.get("width"), p.get("height"), str(p.get("id"))))
            except Exception as e:
                print("  ! %s/%s -> %s" % (src, q, type(e).__name__))
            if len(items) > n_want * 8:
                break
        if len(items) > n_want * 8:
            break
    # 打分：竖长优先 + 高分辨率
    def score(it):
        _, _, tg, w, h, _ = it
        if not rank_ok(None, w, h) or not tags_ok(tg):
            return -1
        s = 0
        if h > w:
            s += 3
        s += min(w, 3000) / 1500.0 + min(h, 5000) / 2500.0
        return s
    items = [it for it in items if it[1]]
    items.sort(key=score, reverse=True)
    return [it for it in items if score(it) > 0]


def save_jpg(raw, path, max_side=1440):
    if Image is None:
        with open(path, 'wb') as f:
            f.write(raw)
        return True
    im = Image.open(io.BytesIO(raw))
    im = im.convert("RGB")
    im.thumbnail((max_side, max_side * 2), Image.LANCZOS)
    im.save(path, "JPEG", quality=88, optimize=True)
    return True


def main():
    n_want = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    os.makedirs(PICS, exist_ok=True)
    seen = set()
    if os.path.exists(SEEN):
        seen = set(x.strip() for x in open(SEEN, encoding='utf-8') if x.strip())

    cand = collect(n_want)
    print("候选 %d 条，目标 %d 张" % (len(cand), n_want))

    stamp = date.today().strftime("%Y%m%d")
    # 从当日已有最大序号继续编号，避免同日多次运行互相覆盖
    start_idx = 0
    for fn in os.listdir(PICS):
        mm = re.match(r'^an-%s-(\d+)\.jpg$' % stamp, fn)
        if mm:
            start_idx = max(start_idx, int(mm.group(1)))
    added, idx = [], start_idx
    for src, url, tg, w, h, pid in cand:
        if len(added) >= n_want:
            break
        key = "%s:%s" % (src, pid)
        if key in seen:
            continue
        try:
            raw = http_get(url, 60)
        except Exception as e:
            print("  x 下载失败", key, type(e).__name__)
            continue
        if len(raw) < 60000:
            continue
        idx += 1
        name = "an-%s-%03d.jpg" % (stamp, idx)
        path = os.path.join(PICS, name)
        try:
            save_jpg(raw, path)
        except Exception as e:
            print("  x 处理失败", key, type(e).__name__)
            continue
        seen.add(key)
        added.append("pics/" + name)
        print("  + %-22s %s %dx%d %dKB" % (name, src, w, h, os.path.getsize(path) // 1024))
        time.sleep(0.4)

    with open(SEEN, 'w', encoding='utf-8') as f:
        f.write("\n".join(sorted(seen)) + "\n")

    if not added:
        print("没有新增")
        return

    # 图片进了本地图库（D 盘）时页面运行时会自己扫描，不需要写进页面，包体才不会膨胀
    if os.path.abspath(PICS) != os.path.abspath(os.path.join(BASE, '..', 'x_site', 'pics')):
        print("新增 %d 张，已存入本地图库 %s（未写入 X_SEED，页面运行时自动读取）" % (len(added), PICS))
        return

    html = open(HTML, encoding='utf-8').read()
    m = re.search(r'var X_SEED = (\[.*?\]);', html, re.S)
    seed = json.loads(m.group(1))
    seed = [s for s in seed if s not in added] + added
    html = html[:m.start(1)] + json.dumps(seed, ensure_ascii=False) + html[m.end(1):]
    open(HTML, 'w', encoding='utf-8').write(html)
    print("新增 %d 张，X_SEED 共 %d 条" % (len(added), len(seed)))


if __name__ == '__main__':
    main()