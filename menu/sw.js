// При всяка промяна на index.html смени VERSION, за да получат телефоните новата версия.
const VERSION = '2.0-7ba43337';
const PREFIX = 'menu-za-dvama-', CACHE = PREFIX + VERSION;
const FILES = ['./', 'manifest.webmanifest', 'fonts/cyrillic.woff2', 'fonts/latin.woff2', 'icons/180.png', 'icons/192.png', 'icons/512.png', 'icons/maskable.png'];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' }))))));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith(PREFIX) && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('message', e => { if (e.data === 'go') self.skipWaiting(); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || !e.request.url.startsWith(self.registration.scope)) return;
  const key = e.request.mode === 'navigate' ? './' : e.request;
  e.respondWith(caches.open(CACHE).then(c => c.match(key, { ignoreSearch: true })).then(r => r || fetch(e.request)));
});
