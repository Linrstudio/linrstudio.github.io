/* English mirror service worker.
   - HTML / meta.js / data.js: network-first, so updates land immediately.
   - Text shards (data-N.js?v=<version>) and per-sentence audio (audio/<id>.js):
     cache-first runtime cache. Shard URLs carry a version query that changes
     whenever sentences are added; audio files are immutable per id. Only the
     shards/audio actually opened are downloaded and cached — no 11MB precache. */
const CACHE = 'en-mirror-gh-v7';
const CORE = ['./', 'index.html', 'meta.js', 'manifest.webmanifest', 'icon.svg'];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE).then((c) => c.addAll(CORE)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const accept = req.headers.get('accept') || '';
  const networkFirst =
    req.mode === 'navigate' ||
    accept.includes('text/html') ||
    /\/(index\.html|meta\.js|data\.js)$/.test(url.pathname);
  if (networkFirst) {
    e.respondWith(
      fetch(req)
        .then((res) => {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put(req, copy)).catch(() => {});
          return res;
        })
        .catch(() =>
          caches.match(req, { ignoreSearch: true })
            .then((hit) => hit || caches.match('index.html')))
    );
    return;
  }
  e.respondWith(
    caches.match(req).then((hit) => hit || fetch(req).then((res) => {
      if (res.ok) {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(req, copy)).catch(() => {});
      }
      return res;
    }))
  );
});
