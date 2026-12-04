import json, urllib.parse, urllib.request, time

P = 'http://127.0.0.1:7897'
o = urllib.request.build_opener(urllib.request.ProxyHandler({'http': P, 'https': P}))
o.addheaders = [('User-Agent', 'WallpaperFlow/1.0'), ('Accept', 'application/json')]

QS = ['woman portrait', 'female portrait photography', 'beauty portrait', 'portrait model',
      'fashion portrait woman', 'studio portrait woman', 'girl portrait']

DOC = ['street', 'worker', 'market', 'protest', 'news', 'homeless', 'crowd', 'funeral',
       'soldier', 'factory', 'war', 'refugee', 'demonstration', 'garbage']

total = 0
strict = 0
for q in QS:
    u = 'https://api.openverse.org/v1/images/?' + urllib.parse.urlencode(
        {'q': q, 'page': 1, 'page_size': 20, 'mature': 'false', 'license_type': 'all-cc'})
    try:
        d = json.loads(o.open(u, timeout=30).read())
    except Exception as e:
        print(q, 'fail', e)
        continue
    res = d.get('results', [])
    n = 0
    for r in res:
        tags = ' '.join(str(t.get('name', '')) for t in (r.get('tags') or []))
        t = ((r.get('title') or '') + ' ' + tags).lower()
        total += 1
        if ('portrait' in t or 'model' in t) and not any(w in t for w in DOC) and (r.get('width') or 0) >= 900:
            strict += 1
            n += 1
    print('%-28s %d/%d  e.g. %s' % (q, n, len(res), (res[0].get('title') or '')[:50] if res else ''))
    time.sleep(0.4)
print('total', total, 'strict', strict)