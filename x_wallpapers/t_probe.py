import json, urllib.request, urllib.parse
P = 'http://127.0.0.1:7897'
def mk(ua):
    o = urllib.request.build_opener(urllib.request.ProxyHandler({'http': P, 'https': P}))
    o.addheaders = [('User-Agent', ua), ('Accept', 'application/json')]
    return o

try:
    o = mk('WallpaperFlow/1.0 (personal wallpaper project)')
    u = 'https://api.openverse.org/v1/images/?' + urllib.parse.urlencode(
        {'q': 'woman portrait', 'page_size': 5, 'mature': 'false', 'license_type': 'all-cc'})
    d = json.loads(o.open(u, timeout=25).read())
    print('openverse ok, result_count=', d.get('result_count'))
    for r in d['results'][:3]:
        print('  ', r['width'], 'x', r['height'], r['url'][:70])
except Exception as e:
    print('openverse fail', e)

try:
    o = mk('WallpaperFlowBot/1.0 (personal use; contact 29674@local) python-urllib')
    q = {'action': 'query', 'format': 'json', 'generator': 'search',
         'gsrsearch': 'woman portrait filetype:bitmap', 'gsrnamespace': '6',
         'gsrlimit': '5', 'prop': 'imageinfo', 'iiprop': 'url|size', 'iiurlwidth': '1600'}
    d = json.loads(o.open('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(q), timeout=25).read())
    print('commons ok, pages=', len(d.get('query', {}).get('pages', {})))
except Exception as e:
    print('commons fail', e)