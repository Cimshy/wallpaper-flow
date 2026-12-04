import io, json, os, random, re, sys, time, urllib.parse, urllib.request
from datetime import date

ROOT = r'C:\Users\29674\Doubao\chats\2026-12-03\new-chat-1'
SITE = os.path.join(ROOT, 'x_site')
PICS = os.path.join(SITE, 'pics')
HTML = os.path.join(ROOT, '壁纸.html')
PROXY = 'http://127.0.0.1:7897'
SEEN = os.path.join(ROOT, 'x_wallpapers', 'seen_portraits.txt')
CAP = 300

QUERIES = [
    'woman portrait', 'female portrait photography', 'beauty portrait', 'portrait model',
    'fashion portrait woman', 'studio portrait woman', 'girl portrait',
    'elegant woman portrait', 'woman face portrait', 'asian woman portrait',
    'portrait photography natural light', 'beautiful woman portrait', 'woman outdoor portrait',
    'blonde woman portrait', 'brunette woman portrait', 'woman in dress portrait',
]
BLOCK = ['nude', 'naked', 'topless', 'lingerie', 'bikini', 'erotic', 'sex', 'porn', 'nsfw',
         'underwear', 'cleavage', 'breast', 'buttock', 'fetish', 'bondage', 'swimsuit']
DOC = ['street', 'worker', 'market', 'protest', 'news', 'homeless', 'crowd', 'funeral',
       'soldier', 'factory', 'war', 'refugee', 'demonstration', 'garbage', 'squatter',
       'abandoned', 'ruin', 'agricultur', 'village elder']

def opener(ua):
    o = urllib.request.build_opener(urllib.request.ProxyHandler({'http': PROXY, 'https': PROXY}))
    o.addheaders = [('User-Agent', ua), ('Accept', 'application/json')]
    return o

API = opener('WallpaperFlow/1.0 (personal wallpaper project)')
DL = opener('WallpaperFlow/1.0 (personal wallpaper project)')


def openverse(q, page=1):
    url = 'https://api.openverse.org/v1/images/?' + urllib.parse.urlencode({
        'q': q, 'page': page, 'page_size': 20, 'mature': 'false', 'license_type': 'all-cc'})
    for _ in range(2):
        try:
            d = json.loads(API.open(url, timeout=30).read())
            out = []
            for r in d.get('results', []):
                tags = ' '.join(str(t.get('name', '')) for t in (r.get('tags') or []))
                out.append({
                    'id': 'ov:' + str(r.get('id')),
                    'url': r.get('url'),
                    'w': r.get('width') or 0, 'h': r.get('height') or 0,
                    'text': ((r.get('title') or '') + ' ' + tags).lower(),
                })
            return out
        except Exception as e:
            kind = str(e)
            time.sleep(2 if '429' in kind else 1)
    return []


def commons(q, offset=0, limit=40):
    params = {'action': 'query', 'format': 'json', 'generator': 'search',
              'gsrsearch': q + ' filetype:bitmap', 'gsrnamespace': '6',
              'gsrlimit': str(limit), 'prop': 'imageinfo',
              'iiprop': 'url|size|extmetadata', 'iiurlwidth': '1600'}
    if offset:
        params['gsroffset'] = str(offset)
    o = opener('WallpaperFlowBot/1.0 (personal use; contact 29674@local) python-urllib')
    try:
        d = json.loads(o.open('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(params), timeout=30).read())
    except Exception:
        return []
    out = []
    for page in (d or {}).get('query', {}).get('pages', {}).values():
        ii = (page.get('imageinfo') or [{}])[0]
        meta = ii.get('extmetadata') or {}
        desc = ' '.join(str(meta.get(k, {}).get('value', '')) for k in ('ImageDescription', 'Categories'))
        out.append({'id': 'commons:' + page.get('title', ''),
                    'url': ii.get('thumburl') or ii.get('url'),
                    'w': ii.get('thumbwidth') or ii.get('width') or 0,
                    'h': ii.get('thumbheight') or ii.get('height') or 0,
                    'text': (page.get('title', '') + ' ' + desc).lower()})
    return out


def clean(it):
    if not it.get('url') or (it.get('w') or 0) < 900:
        return False
    t = it.get('text', '')
    if any(b in t for b in BLOCK) or any(b in t for b in DOC):
        return False
    return ('portrait' in t) or ('model' in t)


def load_seen():
    if not os.path.exists(SEEN):
        return set()
    return set(l.strip() for l in open(SEEN, encoding='utf-8') if l.strip())


def save_pic(url, path):
    try:
        with DL.open(url, timeout=45) as r:
            data = r.read()
    except Exception:
        return False
    if len(data) < 20000:
        return False
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(data)).convert('RGB')
        w, h = im.size
        s = min(1.0, min(1280 / w, 1280 / h))
        if s < 1.0:
            im = im.resize((int(w * s), int(h * s)), Image.LANCZOS)
        im.save(path, 'JPEG', quality=82, optimize=True)
    except Exception:
        return False
    return os.path.getsize(path) > 20000


def main():
    want = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    os.makedirs(PICS, exist_ok=True)
    seen = load_seen()
    stamp = date.today().strftime('%Y%m%d')
    got = 0

    pool = []

    def harvest():
        qs = QUERIES[:]
        random.shuffle(qs)
        for q in qs:
            for page in (1, 2, 3):
                if len(pool) > want * 4 + 40:
                    return
                pool.extend(openverse(q, page))
                time.sleep(0.5)
        # Openverse 不够才退到维基共享（老照片多，只做兜底）
        if len(pool) < want * 2:
            for q in qs[:6]:
                pool.extend(commons(q, 0))
                time.sleep(0.5)

    harvest()
    random.shuffle(pool)

    for it in pool:
        if got >= want:
            break
        if it['id'] in seen or not clean(it):
            continue
        name = 'd%s-%03d.jpg' % (stamp, got + 1)
        path = os.path.join(PICS, name)
        if save_pic(it['url'], path):
            seen.add(it['id'])
            with open(SEEN, 'a', encoding='utf-8') as f:
                f.write(it['id'] + '\n')
            got += 1
            print('  ok', name)
    print('downloaded', got, 'from pool', len(pool))

    html = open(HTML, encoding='utf-8').read()
    m = re.search(r'var X_SEED = (\[.*?\]);', html, re.S)
    seed = json.loads(m.group(1))
    new_names = sorted(n for n in os.listdir(PICS) if n.startswith('d' + stamp))
    for n in new_names:
        p = 'pics/' + n
        if p not in seed:
            seed.append(p)
    html = html[:m.start(1)] + json.dumps(seed, ensure_ascii=False) + html[m.end(1):]

    files = sorted(os.listdir(PICS), key=lambda n: os.path.getmtime(os.path.join(PICS, n)))
    if len(files) > CAP:
        drop = set(files[:len(files) - CAP])
        for n in drop:
            try:
                os.remove(os.path.join(PICS, n))
            except OSError:
                pass
        seed = [p for p in seed if p.split('/')[-1] not in drop]
        html = html[:m.start(1)] + json.dumps(seed, ensure_ascii=False) + html[m.end(1):]
        html = re.sub(r'data-xgen="[^"]*"', 'data-xgen="%s"' % stamp, html)
        html = re.sub(r"xgen \|\| '\d+'", "xgen || '%s'" % stamp, html)
        print('trimmed', len(drop), '-> gen', stamp)

    open(HTML, 'w', encoding='utf-8', newline='\n').write(html)
    print('seed', len(seed), '| pics', len(os.listdir(PICS)))


if __name__ == '__main__':
    main()