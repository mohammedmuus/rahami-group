// static/js/service-worker.js

const CACHE_NAME = 'rahami-cache-v1';
const OFFLINE_URL = '/offline/';

const urlsToCache = [
  '/',
  '/dashboard',
  '/static/vendor/tailwind/tailwind.min.css',
  '/static/vendor/leaflet/leaflet.css',
  '/static/vendor/leaflet/leaflet.js',
  '/static/vendor/lucide/lucide.min.js',
  '/static/images/logo-icon2.png',
  '/static/images/faviconrag.png',
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(urlsToCache))
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keyList) =>
      Promise.all(
        keyList.map((key) => {
          if (key !== CACHE_NAME) {
            return caches.delete(key);
          }
        })
      )
    )
  );
});

self.addEventListener('fetch', (event) => {
  event.respondWith(
    fetch(event.request)
      .then((response) => {
        return response;
      })
      .catch(() => {
        return caches.match(event.request).then((resp) => {
          return resp || caches.match(OFFLINE_URL);
        });
      })
  );
});