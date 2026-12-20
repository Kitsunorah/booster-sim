/* Cache hors ligne du simulateur (même origine uniquement : pages, cards/, packs/, images/, icônes).
   La page est rechargée depuis le réseau quand il est disponible, sinon depuis le cache. */
const V = 'booster-sim-v6';
const NET_TIMEOUT = 2500;   // PC éteint ou injoignable : on bascule vite sur le cache au lieu d'attendre le délai réseau
const withTimeout = (p, ms) => new Promise((ok, ko) => { const t = setTimeout(() => ko(new Error('timeout')), ms); p.then(v => { clearTimeout(t); ok(v); }, e => { clearTimeout(t); ko(e); }); });
self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(V).then(c => c.addAll(['./', 'index.html', 'manifest.webmanifest', 'icon-192.png']).catch(() => {})));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin) return;
  const isPage = r.mode === 'navigate' || u.pathname.endsWith('/') || u.pathname.endsWith('index.html');
  if (isPage) {
    e.respondWith(withTimeout(fetch(r), NET_TIMEOUT).then(res => { const cp = res.clone(); caches.open(V).then(c => c.put(r, cp)); return res; })
      .catch(() => caches.match(r).then(m => m || caches.match('index.html'))));
  } else {
    // cache d'abord (rapide, hors ligne), puis mise à jour en arrière-plan : une image remplacée sur le site arrive à la visite suivante
    e.respondWith(caches.match(r).then(m => {
      const net = () => fetch(r).then(res => { if (res.ok) { const cp = res.clone(); caches.open(V).then(c => c.put(r, cp)); } return res; });
      if (m) { if (!u.pathname.includes('/cards/')) e.waitUntil(net().catch(() => {})); return m; }   // cartes MLP : fixes, jamais re-téléchargées
      return net();
    }));
  }
});
