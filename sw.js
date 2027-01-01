/* Cache hors ligne du simulateur : page et répliques (V, refait à chaque version), cards/, packs/ et images/ (FIX, gardé d'une version à l'autre),
   + images de cartes déjà vues venant des bases WS / Kayou / Riftbound / Lorcana (cache séparé, plafonné).
   La page est rechargée depuis le réseau quand il est disponible, sinon depuis le cache. */
const V = 'booster-sim-v126';
const FIX = 'booster-sim-fichiers';     // images du simulateur : gardées d'une version à l'autre, chacune revérifiée une fois par version
const IMG = 'booster-sim-img';          // gardé d'une version à l'autre
const SON = 'booster-sim-son';          // musique de fond, gardée aussi d'une version à l'autre (nouveau morceau = nouveau nom de fichier)
const IMG_MAX = 1500;                   // nombre max d'images de cartes externes gardées (les plus anciennes partent)
const IMG_HOSTS = ['en.ws-tcg.com', 'www.fftcg.fr', 'fftcg.cdn.sewest.net', 'riftbound.org', 'blogger.googleusercontent.com', 'data.mlpmerch.com', 'cmsassets.rgpub.io', 'cards.lorcast.io', 'cdn.shopify.com', 'swudb.com', 'cdn.swu-db.com', 'limitlesstcg.nyc3.cdn.digitaloceanspaces.com', 'world.digimoncard.com', 'digimoncard.com', 'api.gatcg.com', 'www.dbs-cardgame.com', 'tcgplayer-cdn.tcgplayer.com', 'static-sg.kayouofficial.com'];
let puts = 0;
const trim = () => caches.open(IMG).then(c => c.keys().then(ks => Promise.all(ks.slice(0, Math.max(0, ks.length - IMG_MAX)).map(k => c.delete(k)))));
const NET_TIMEOUT = 2500;   // PC éteint ou injoignable : on bascule vite sur le cache au lieu d'attendre le délai réseau
const withTimeout = (p, ms) => new Promise((ok, ko) => { const t = setTimeout(() => ko(new Error('timeout')), ms); p.then(v => { clearTimeout(t); ok(v); }, e => { clearTimeout(t); ko(e); }); });
const PAGE = 'index.html', CODE = [PAGE, 'repliques.js', 'reflets.js'];      // toujours lus depuis le réseau s'il répond : la page, ses répliques et ses reflets restent de la même version
const isFix = u => /\/(cards|packs|images)\//.test(new URL(u).pathname);
self.addEventListener('install', e => {
  e.waitUntil(caches.open(V).then(c => c.addAll([...CODE, 'manifest.webmanifest', 'croupier-192.png', 'images/icones.webp'].map(f => new Request(f, { cache: 'reload' })))   /* reload : jamais une vieille copie du cache HTTP */
    .catch(() => {}).then(() => c.put('installe', new Response(String(Date.now())))))
    .then(() => caches.keys()).then(ks => Promise.all(ks.filter(k => k.startsWith('booster-sim-') && !GARDES.includes(k)).map(k => garder(k).catch(() => {})))).then(() => self.skipWaiting()));
});
/* anciens caches : leurs images déjà téléchargées (préchargement compris) passent dans FIX, avant qu'ils soient effacés à l'activation */
const GARDES = [V, IMG, SON, FIX];        // seuls les caches booster-sim-* sont triés : l'appli jumelle, à la même adresse, garde les siens
const garder = async k => {
  const old = await caches.open(k), fix = await caches.open(FIX);
  for (const r of await old.keys()) if (isFix(r.url) && !await fix.match(r)) { const m = await old.match(r); if (m) await fix.put(r, m); }
};
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('booster-sim-') && !GARDES.includes(k)).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
let depuis = 0;                         // date d'installation de cette version
const perimee = async m => {            // copie plus vieille que cette version : à revérifier
  if (!depuis) { const i = await (await caches.open(V)).match('installe'); depuis = i ? +await i.text() : 1; }
  return !(Date.parse(m.headers.get('date')) >= depuis - 1000);
};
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
  const f = r.mode === 'navigate' || u.pathname.endsWith('/') ? PAGE : CODE.find(x => u.pathname.endsWith('/' + x));
  if (f) {                               // une seule copie de la page, quelle que soit l'adresse ; une page d'erreur n'est jamais gardée
    let mis;
    const net = fetch(r).then(res => { if (!res.ok) throw new Error(res.status); const cp = res.clone(); mis = caches.open(V).then(c => c.put(f, cp)); return res; });
    e.waitUntil(net.then(() => mis).catch(() => {}));   // réseau lent : la page vient du cache, la nouvelle est rangée quand elle arrive
    e.respondWith(withTimeout(net, NET_TIMEOUT).catch(() => caches.match(f).then(m => m || net)));
    return;
  }
  // cache d'abord (rapide, hors ligne) ; une image remplacée sur le site arrive à la visite qui suit la nouvelle version
  const nom = isFix(r.url) ? FIX : V;
  e.respondWith((async () => {
    const net = async () => {
      const res = await fetch(r);
      if (res.ok) { const cp = res.clone(); e.waitUntil(caches.open(nom).then(c => c.put(r, cp)).catch(() => {})); }
      return res;
    };
    const m = await (await caches.open(V)).match(r) || await (await caches.open(nom)).match(r);   // V d'abord : les icônes y sont toujours à jour
    if (!m) return net();
    if (!u.pathname.includes('/cards/') && await perimee(m)) e.waitUntil(net().catch(() => {}));   // cartes MLP : fixes, jamais re-téléchargées
    return m;
  })());
});
self.addEventListener('notificationclick', e => {   // « Réserve pleine » : revenir à l'appli déjà ouverte, sinon l'ouvrir
  e.notification.close();
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(cs => {
    const c = cs.find(c => c.url.startsWith(self.registration.scope));
    return c ? c.focus() : self.clients.openWindow('./');
  }));
});
