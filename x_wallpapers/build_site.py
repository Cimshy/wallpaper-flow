import re, os, json

root = r'C:\Users\29674\Doubao\chats\2026-12-03\new-chat-1'
src = os.path.join(root, '壁纸.html')
site = os.path.join(root, 'x_site')
html = open(src, encoding='utf-8').read()

pics = sorted(os.listdir(os.path.join(site, 'pics')))
paths = ['pics/' + p for p in pics]
seed_js = (
    '  var X_SEED = ' + json.dumps(paths, ensure_ascii=False) + ';\n'
    '  function seedX() {\n'
    "    if (localStorage.getItem('xseed_v2') === '1') return Promise.resolve(false);\n"
    '    return Promise.all(X_SEED.map(function (u) {\n'
    '      return fetch(u, { cache: \'force-cache\' })\n'
    '        .then(function (r) { return r.ok ? r.blob() : null; })\n'
    '        .catch(function () { return null; });\n'
    '    })).then(function (blobs) {\n'
    '      return idb().then(function (db) {\n'
    '        return new Promise(function (res) {\n'
    "          var tx = db.transaction('imgs', 'readwrite');\n"
    "          var st = tx.objectStore('imgs');\n"
    '          blobs.forEach(function (b, i) {\n'
    "            if (b) st.add({ name: 'X 壁纸 ' + (i + 1), blob: b, ts: Date.now() + i });\n"
    '          });\n'
    "          tx.oncomplete = function () { localStorage.setItem('xseed_v2', '1'); res(true); };\n"
    '          tx.onerror = function () { res(false); };\n'
    '        });\n'
    '      });\n'
    '    }).catch(function () { return false; });\n'
    '  }\n\n'
    '  function boot() {'
)

start = html.index('  var X_SEED = ')
end = html.index('  function boot() {') + len('  function boot() {')
html = html[:start] + seed_js + html[end:]
html = html.replace('WALLPAPER FLOW · V14', 'WALLPAPER FLOW · V15')

out = os.path.join(site, '壁纸.html')
open(out, 'w', encoding='utf-8', newline='\n').write(html)
print('written', os.path.getsize(out), 'bytes; pics', len(paths))