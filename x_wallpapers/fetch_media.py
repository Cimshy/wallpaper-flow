import zipfile, re, json, sys, urllib.request, urllib.parse, os, time

XLSX = r'D:\下载\x-media-list.xlsx'
OUT = r'C:\Users\29674\Doubao\chats\2026-12-03\new-chat-1\x_wallpapers'
PROXY = 'http://127.0.0.1:7897'

z = zipfile.ZipFile(XLSX)
s = z.read('xl/worksheets/sheet1.xml').decode('utf-8', 'ignore')

ids = []
for r in re.findall(r'<row[^>]*>(.*?)</row>', s, re.S):
    for ref, body in re.findall(r'<c[^>]*?r="(C\d+)"[^>]*?>(.*?)</c>', r, re.S):
        m = re.search(r'<v>(.*?)</v>', body, re.S) or re.search(r'<t[^>]*>(.*?)</t>', body, re.S)
        if m and m.group(1).strip().isdigit():
            ids.append(m.group(1).strip())

ids = list(dict.fromkeys(ids))
print('tweets:', len(ids))

opener = urllib.request.build_opener(urllib.request.ProxyHandler({'http': PROXY, 'https': PROXY}))
opener.addheaders = [('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36')]

photos = []
for tid in ids:
    url = 'https://cdn.syndication.twimg.com/tweet-result?id=%s&token=x' % tid
    try:
        with opener.open(url, timeout=25) as resp:
            data = json.loads(resp.read().decode('utf-8', 'ignore'))
    except Exception as e:
        print('fail', tid, e)
        continue
    md = data.get('mediaDetails') or []
    n = 0
    for m in md:
        if m.get('type') == 'photo' and m.get('media_url_https'):
            photos.append(m['media_url_https'])
            n += 1
    print(tid, 'photos', n, 'video' if data.get('video') else '')
    time.sleep(0.4)

photos = list(dict.fromkeys(photos))
print('unique photos:', len(photos))
with open(os.path.join(OUT, 'x_from_sheet.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(photos))