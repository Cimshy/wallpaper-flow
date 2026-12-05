/* 壁纸流 Service Worker：外壳优先本地缓存，图片按需缓存（限量），离线也能翻已看过的卡 */
var VER = 'bzl-v3';
var SHELL = ['./index.html', './壁纸.html', './manifest.json', './icon-192.png', './icon-512.png',
             './apple-touch-icon.png', './favicon.png'];
var PICS_CACHE = VER + '-pics';
var PICS_MAX = 150;

self.addEventListener('install', function (e) {
  self.skipWaiting();
  e.waitUntil(caches.open(VER).then(function (c) {
    return Promise.all(SHELL.map(function (u) {
      return c.add(new Request(u, { cache: 'reload' })).catch(function () {});
    }));
  }));
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.map(function (k) {
      if (k !== VER && k !== PICS_CACHE) return caches.delete(k);
    }));
  }).then(function () { return self.clients.claim(); }));
});

function trim(cache) {
  return cache.keys().then(function (reqs) {
    if (reqs.length <= PICS_MAX) return;
    var drop = reqs.slice(0, reqs.length - PICS_MAX);
    return Promise.all(drop.map(function (r) { return cache.delete(r); }));
  });
}

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.indexOf('/api/') === 0) return;

  if (/\/pics\/.+\.(jpg|jpeg|png|webp)$/i.test(url.pathname)) {
    e.respondWith(
      caches.open(PICS_CACHE).then(function (c) {
        return c.match(req).then(function (hit) {
          if (hit) return hit;
          return fetch(req).then(function (res) {
            if (res && res.ok) { c.put(req, res.clone()); trim(c); }
            return res;
          });
        });
      }).catch(function () { return fetch(req); })
    );
    return;
  }

  // 页面本体走网络优先：图库每天更新，绝不能让旧外壳把人锁死在旧版
  var isPage = req.mode === 'navigate' || /\.(html|webmanifest)$/i.test(url.pathname) || url.pathname.endsWith('/');
  if (isPage) {
    e.respondWith(
      fetch(req).then(function (res) {
        if (res && res.ok) {
          var copy = res.clone();
          caches.open(VER).then(function (c) { c.put(req, copy); });
        }
        return res;
      }).catch(function () {
        return caches.match(req, { ignoreSearch: true }).then(function (r) {
          return r || caches.match('./index.html') || caches.match('./壁纸.html');
        });
      })
    );
    return;
  }

  e.respondWith(
    caches.match(req, { ignoreSearch: true }).then(function (hit) {
      if (hit) return hit;
      return fetch(req).then(function (res) {
        if (res && res.ok) {
          var copy = res.clone();
          caches.open(VER).then(function (c) { c.put(req, copy); });
        }
        return res;
      }).catch(function () { return caches.match('./index.html').then(function (r) { return r || caches.match('./壁纸.html'); }); });
    })
  );
});