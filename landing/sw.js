// The app used to live at this address and now lives at /app/. This removes its old copy so the new front page can load. Saved lists are not touched.
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(Promise.all(['wapas-1','wapas-2'].map(k=>caches.delete(k))).then(()=>self.registration.unregister())));
