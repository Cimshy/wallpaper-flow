import re, os

root = r'C:\Users\29674\Doubao\chats\2026-12-03\new-chat-1'
src = os.path.join(root, '壁纸.html')
html = open(src, encoding='utf-8').read()

new_seed = '''  function seedX() {
    var gen = (document.documentElement.getAttribute('data-xgen') || '20261203');
    var stale = localStorage.getItem('xseed_gen') !== gen;
    var done = [];
    if (!stale) { try { done = JSON.parse(localStorage.getItem('xseed_names') || '[]'); } catch (e) { done = []; } }
    var have = {}; done.forEach(function (n) { have[n] = 1; });
    var todo = X_SEED.filter(function (u) { return !have[u]; });

    function store(blobs, list, cb) {
      idb().then(function (db) {
        var tx = db.transaction('imgs', 'readwrite');
        var st = tx.objectStore('imgs');
        if (stale) {
          var cur = st.openCursor();
          cur.onsuccess = function (e) {
            var c = e.target.result;
            if (!c) { addAll(); return; }
            var v = c.value || {};
            if (String(v.name || '').indexOf('pics/') === 0) st.delete(c.key);
            c.continue();
          };
        } else { addAll(); }
        function addAll() {
          blobs.forEach(function (b, i) {
            if (b) st.add({ name: list[i], blob: b, ts: Date.now() + i });
          });
          tx.oncomplete = function () {
            try {
              localStorage.setItem('xseed_gen', gen);
              localStorage.setItem('xseed_names', JSON.stringify(stale ? X_SEED : done.concat(list)));
            } catch (e) {}
            cb(true);
          };
          tx.onerror = function () { cb(false); };
        }
      }).catch(function () { cb(false); });
    }

    if (!todo.length) return Promise.resolve(false);
    return Promise.all(todo.map(function (u) {
      return fetch(u, { cache: 'force-cache' })
        .then(function (r) { return r.ok ? r.blob() : null; })
        .catch(function () { return null; });
    })).then(function (blobs) {
      return new Promise(function (res) {
        var clean = blobs.map(function (b, i) { return b ? todo[i] : null; });
        store(blobs, clean, res);
      });
    }).catch(function () { return false; });
  }

  function boot() {'''

start = html.index('  function seedX() {')
end = html.index('  function boot() {') + len('  function boot() {')
html = html[:start] + new_seed + html[end:]

# 给 html 标签加 data-xgen 属性，作为当前素材代次
m = re.search(r'<html[^>]*>', html)
tag = m.group(0)
if 'data-xgen' in tag:
    tag2 = re.sub(r'data-xgen="[^"]*"', 'data-xgen="20261203"', tag)
else:
    tag2 = tag[:-1].rstrip() + ' data-xgen="20261203">'
html = html[:m.start()] + tag2 + html[m.end():]
open(src, 'w', encoding='utf-8', newline='\n').write(html)
print('patched', os.path.getsize(src))