"""Gera a pasta _site (PWA pronta para o GitHub Pages) a partir de www/index.html."""
import json, os, shutil, struct, zlib

OUT = '_site'
sha = os.environ.get('GITHUB_SHA', 'dev')[:8]

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)

# --- index.html com manifest e service worker ---
html = open('www/index.html', encoding='utf-8').read()
head = ('<link rel="manifest" href="manifest.json">\n'
        '<link rel="icon" href="icon-192.png">\n'
        '<link rel="apple-touch-icon" href="icon-192.png">\n'
        '<title>Gestos</title>')
reg = ("<script>if('serviceWorker' in navigator){window.addEventListener('load',function(){"
       "navigator.serviceWorker.register('sw.js').catch(function(){});});}</script>\n</body>")
assert '<title>Gestos</title>' in html and '</body>' in html
html = html.replace('<title>Gestos</title>', head, 1).replace('</body>', reg, 1)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)

# --- ícones (coração branco em fundo rosa) ---
def heart_png(size, path):
    bg, fg = (179, 18, 79), (255, 255, 255)
    raw = bytearray()
    for y in range(size):
        raw.append(0)
        for x in range(size):
            u = (x / size - 0.5) * 2.6
            v = -(y / size - 0.5) * 2.6 + 0.15
            raw += bytes(fg if (u * u + v * v - 1) ** 3 - u * u * v ** 3 <= 0 else bg)
    def chunk(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    data = (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(bytes(raw), 9))
            + chunk(b'IEND', b''))
    open(path, 'wb').write(data)

heart_png(192, os.path.join(OUT, 'icon-192.png'))
heart_png(512, os.path.join(OUT, 'icon-512.png'))

# --- manifest ---
manifest = {
    'name': 'Gestos', 'short_name': 'Gestos', 'lang': 'pt-BR',
    'description': 'Registro diário de gestos de carinho, offline.',
    'start_url': './', 'scope': './', 'display': 'standalone',
    'orientation': 'portrait', 'background_color': '#f5f4f7', 'theme_color': '#b3124f',
    'icons': [
        {'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
        {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
        {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'},
    ],
}
json.dump(manifest, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=2)

# --- service worker (a versão do cache muda a cada commit) ---
sw = """var CACHE = 'gestos-%s';
var FILES = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png'];
self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) { return c.addAll(FILES); }));
  self.skipWaiting();
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (e) {
  if (e.request.method !== 'GET') return;
  e.respondWith(caches.match(e.request).then(function (hit) {
    return hit || fetch(e.request).then(function (res) {
      var copy = res.clone();
      caches.open(CACHE).then(function (c) { c.put(e.request, copy); });
      return res;
    }).catch(function () { return caches.match('./index.html'); });
  }));
});
""" % sha
open(os.path.join(OUT, 'sw.js'), 'w').write(sw)
print('PWA gerada em', OUT, '- cache gestos-' + sha)
