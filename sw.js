// 离线缓存：第一次联网打开时把整个 app（含 Python）存进手机，之后全部从本机读
const V = 'moti-42183c669a';
const FILES = ["./", "./index.html", "./manifest.webmanifest", "./icon-180.png", "./icon-192.png", "./icon-512.png", "./py-worker.js", "./py/pyodide.js", "./py/pyodide.asm.js", "./py/pyodide.asm.wasm", "./py/python_stdlib.zip", "./py/pyodide-lock.json"];
self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(V).then((c) => c.addAll(FILES)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.startsWith('moti-') && k !== V).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  if (u.origin !== location.origin) return;
  e.respondWith((async () => {
    const c = await caches.open(V);
    const hit = await c.match(r, { ignoreSearch: true });
    if (hit) return hit;
    try {
      const res = await fetch(r);
      if (res && res.ok && res.type === 'basic') c.put(r, res.clone());
      return res;
    } catch (err) {
      if (r.mode === 'navigate') { const page = await c.match('./index.html'); if (page) return page; }
      throw err;
    }
  })());
});
