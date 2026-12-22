/* Cache hors ligne du simulateur : pages, cards/, packs/, images/, icônes (même origine),
   + images de cartes déjà vues venant des bases WS / Kayou / Riftbound / Lorcana (cache séparé, plafonné).
   La page est rechargée depuis le réseau quand il est disponible, sinon depuis le cache. */
const V = 'booster-sim-v101';
const IMG = 'booster-sim-img';          // gardé d'une version à l'autre
const SON = 'booster-sim-son';          // musique de fond, gardée aussi d'une version à l'autre (nouveau morceau = nouveau nom de fichier)
const IMG_MAX = 1500;                   // nombre max d'images de cartes externes gardées (les plus anciennes partent)
const IMG_HOSTS = ['en.ws-tcg.com', 'www.fftcg.fr', 'fftcg.cdn.sewest.net', 'riftbound.org', 'blogger.googleusercontent.com', 'data.mlpmerch.com', 'cmsassets.rgpub.io', 'cards.lorcast.io', 'cdn.shopify.com', 'swudb.com', 'cdn.swu-db.com', 'limitlesstcg.nyc3.cdn.digitaloceanspaces.com', 'world.digimoncard.com', 'digimoncard.com', 'api.gatcg.com', 'www.dbs-cardgame.com', 'tcgplayer-cdn.tcgplayer.com'];
let puts = 0;
const trim = () => caches.open(IMG).then(c => c.keys().then(ks => Promise.all(ks.slice(0, Math.max(0, ks.length - IMG_MAX)).map(k => c.delete(k)))));
const NET_TIMEOUT = 2500;   // PC éteint ou injoignable : on bascule vite sur le cache au lieu d'attendre le délai réseau
const withTimeout = (p, ms) => new Promise((ok, ko) => { const t = setTimeout(() => ko(new Error('timeout')), ms); p.then(v => { clearTimeout(t); ok(v); }, e => { clearTimeout(t); ko(e); }); });
self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(V).then(c => c.addAll(['./', 'index.html', 'repliques.js', 'manifest.webmanifest', 'croupier-192.png', 'images/icones.webp'].map(f => new Request(f, { cache: 'reload' })))   /* reload : jamais une vieille copie du cache HTTP */
    .catch(() => {})));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V && k !== IMG && k !== SON).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET') return;
  if (u.origin !== location.origin) {
    if (r.destination !== 'image' || r.mode !== 'no-cors' || !IMG_HOSTS.includes(u.hostname)) return;
    // image de carte externe : cache d'abord (dispo hors ligne une fois vue), sinon réseau puis mise en cache
    // (en-tête Accept du navigateur gardé : swudb.com renvoie alors de l'AVIF/WebP plutôt que du PNG)
    // requête refaite à neuf : une image redirigée (301) renvoyée telle quelle par le service worker est refusée par le navigateur
    const href = u.hostname === 'en.ws-tcg.com' ? u.href.replace('/wp/wp-content/', '/wordpress/wp-content/') : u.href;
    e.respondWith(caches.open(IMG).then(c => c.match(href).then(m => m || fetch(href, { mode: 'no-cors', credentials: 'omit', referrerPolicy: 'no-referrer', headers: { Accept: r.headers.get('Accept') || '*/*' } }).then(res => {
      if (res.ok || res.type === 'opaque') {
        const cp = res.clone();
        e.waitUntil(c.put(href, cp).then(() => { if (++puts % 40 === 0) return trim(); }).catch(() => trim()));
      }
      return res;
    }))));
    return;
  }
  if (u.pathname.includes('/musique/')) {   // téléchargée à la première écoute, puis disponible hors ligne
    e.respondWith(caches.open(SON).then(c => c.match(r).then(m => m || fetch(r).then(res => { if (res.ok) e.waitUntil(c.put(r, res.clone())); return res; }))));
    return;
  }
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
self.addEventListener('notificationclick', e => {   // « Réserve pleine » : revenir à l'appli déjà ouverte, sinon l'ouvrir
  e.notification.close();
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(cs => {
    const c = cs.find(c => c.url.startsWith(self.registration.scope));
    return c ? c.focus() : self.clients.openWindow('./');
  }));
});
