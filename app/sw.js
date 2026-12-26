/* 学习大厅 PWA service worker：只管大厅与性能闯关两页 */
const CACHE = 'duo-pwa-v1';
const PAGES = ['/app/duo-home/', '/app/duo-home/index.html', '/app/performance-quiz/', '/app/performance-quiz/index.html'];
const ASSETS = PAGES.concat([
  '/app/duo-home/manifest.webmanifest',
  '/app/duo-home/icon.svg'
]);
self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});
self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;
  const inScope = url.pathname.startsWith('/app/duo-home/') || url.pathname.startsWith('/app/performance-quiz/');
  if (!inScope) return; // /app/ 下其他课程页不拦截、不缓存
  const isPage = e.request.mode === 'navigate' || PAGES.includes(url.pathname);
  if (isPage) {
    // HTML network-first：有网拿最新，断网回退缓存
    e.respondWith(
      fetch(e.request)
        .then((res) => {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put(e.request, copy));
          return res;
        })
        .catch(() => caches.match(e.request, { ignoreSearch: true })
          .then((hit) => hit || caches.match('/app/duo-home/')))
    );
  } else {
    // 图标/manifest cache-first
    e.respondWith(
      caches.match(e.request).then((hit) => hit || fetch(e.request).then((res) => {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(e.request, copy));
        return res;
      }))
    );
  }
});
