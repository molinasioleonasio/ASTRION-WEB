// ASTRION service worker: cachea la app shell para uso sin conexión.
// Las consultas a NASA (otro origen) nunca se interceptan ni se guardan.
const CACHE = 'astrion-shell-v15.5.0';
const BASE_PATH = '/ASTRION-WEB/';
const SHELL = [
  BASE_PATH,
  `${BASE_PATH}index.html`,
  `${BASE_PATH}privacy.html`,
  `${BASE_PATH}manifest.webmanifest`,
  `${BASE_PATH}icons/icon-192.png`,
  `${BASE_PATH}icons/icon-512.png`,
  `${BASE_PATH}icons/icon-maskable-512.png`
];

const CORE_SHELL = [
  `${BASE_PATH}index.html`,
  `${BASE_PATH}manifest.webmanifest`
];
const OPTIONAL_SHELL = SHELL.filter(url => !CORE_SHELL.includes(url));

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE).then(async cache => {
      // The app entry point and manifest are required for a valid install.
      await cache.addAll(CORE_SHELL);
      // Policy page and icons are useful but must not make the app shell unusable if unavailable.
      await Promise.all(OPTIONAL_SHELL.map(url => cache.add(url).catch(() => null)));
    }).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => /^astrion-shell-v\d+(?:\.\d+)*$/.test(k) && k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return; // NASA y otros: directo a la red

  // Navegación: red primero (para recibir actualizaciones), caché como respaldo sin conexión.
  if (req.mode === 'navigate') {
    event.respondWith(
      fetch(req)
        .then(res => { if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); } return res; })
        .catch(() => caches.match(req).then(r => r || caches.match(`${BASE_PATH}index.html`) || caches.match(BASE_PATH)))
    );
    return;
  }

  // Resto de archivos propios: caché primero.
  event.respondWith(
    caches.match(req).then(hit => hit || fetch(req).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
      return res;
    }))
  );
});
