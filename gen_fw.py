"""Génère games/fw.json (Dragon Ball Super Card Game Fusion World, version anglaise) depuis la liste officielle
(python3 fetch_fw.py DOSSIER, puis python3 gen_fw.py DOSSIER).
Images : site officiel dbs-cardgame.com (pas de robots.txt ; pas d'en-tête Cross-Origin-Resource-Policy, contrairement à One Piece,
Union Arena et Gundam : elles s'affichent ailleurs, testé dans Chromium le 2026-12-21).

Booster de 12 cartes, display de 24 (officiel). Bandai ne publie AUCUN taux : tout est ESTIMÉ d'après des ouvertures communautaires
de boîtes anglaises (tcgtalk.com, Brightness of Hope FB11, 6 boîtes) :
  7 C + 3 UC + 1 R + 1 « foil » qui vaut au moins R ; slot foil : SR 1/3, SR★ 1/24, SCR 1/48, SCR★ 1/48, SCR★★ 1/288,
  alt art C/UC/R 1/48, Leader 1/12 (ESTIMÉ, non mesuré), Leader★ 1/72, le reste en R.
Écartés : Manga Boosters SB01/SB02 et Story Booster ST01 (recette inconnue), decks de démarrage. Promos = « Promotion Card » (583901)."""
import html, json, os, re, sys

D = sys.argv[1] if len(sys.argv) > 1 else 'fw_data'
IMG = 'https://www.dbs-cardgame.com/fw/images/cards/card/en/'
PAL = ['#e0562f', '#2f6fd0', '#1f9a5a', '#e6c21f', '#8a3fc0', '#d8333a', '#f08a24', '#3aa0c8', '#c8459a', '#5a6ad8', '#2aa88a', '#d8a020']


def cards(cat, r):
    p = os.path.join(D, f'{cat}_{r}.html')
    if not os.path.exists(p): return []
    s = open(p, encoding='utf-8').read()
    out = []
    for m in re.finditer(r'data-src="[^"]*card/en/([^"]+)\.webp"\s+alt="([^"]*)"', s):
        img, alt = m.group(1), html.unescape(m.group(2)).strip()
        if img == 'noimage': continue
        no = alt.split(' ', 1)[0]
        out.append((img, no, alt.split(' ', 1)[1] if ' ' in alt else alt))
    return out


def rar(r, img):
    pm = re.search(r'_p(\d)$', img)
    n = int(pm.group(1)) if pm else 0
    if r in ('C', 'UC', 'R'): return 'AA' if n else r
    if r == 'L': return 'L★' if n else 'L'
    if r == 'SR': return 'SR★' if n else 'SR'
    if r == 'SCR': return 'SCR' + '★' * min(n, 2)
    return None


meta = json.load(open(os.path.join(D, 'categories.json'), encoding='utf-8'))
RARS = meta['rarities']
out = {"meta": {"icon": "🐉", "short": "Fusion World", "h1": "Dragon Ball Super Card Game Fusion World — Booster Sim", "packLabel": "DRAGON BALL SUPER FUSION WORLD",
                "back": "FUSION WORLD", "backImg": "images/fw-back.webp",
                "footer": "Cartes et images : liste officielle dbs-cardgame.com/fw (version anglaise) · Taux NON publiés par Bandai : estimations communautaires tcgtalk.com (SR ~1/3 packs, SCR ~1/box, SR★ ~1/box, Leader★ ~1/3 box) · DRAGON BALL © Bird Studio/Shueisha, Toei Animation · Simulateur non officiel de fan, usage personnel",
                "charExclude": []},
       "rarities": {
           "C": {"tier": "c", "order": 1, "name": "Commune"}, "UC": {"tier": "u", "order": 2, "name": "Peu commune"},
           "R": {"tier": "r", "order": 3, "foil": "shimmer", "name": "Rare"}, "L": {"tier": "r", "order": 4, "foil": "silver", "name": "Leader"},
           "SR": {"tier": "rr", "order": 5, "foil": "gold", "name": "Super rare"}, "AA": {"tier": "rr", "order": 6, "foil": "starlight", "name": "Alt art"},
           "SR★": {"tier": "rr", "order": 7, "foil": "starlight", "name": "Super rare ★"}, "L★": {"tier": "top", "order": 8, "foil": "starlight", "name": "Leader ★"},
           "SCR": {"tier": "top", "order": 9, "foil": "rainbow", "name": "Secret rare"}, "SCR★": {"tier": "top", "order": 10, "foil": "starlight", "name": "Secret rare ★"},
           "SCR★★": {"tier": "top", "order": 11, "foil": "starlight", "name": "Secret rare ★★"}},
       "sets": {}}
HIT = {'SR': 1 / 3, 'SR★': 1 / 24, 'SCR': 1 / 48, 'SCR★': 1 / 48, 'SCR★★': 1 / 288, 'AA': 1 / 48, 'L': 1 / 12, 'L★': 1 / 72}
seen = set()
boosters = sorted((v, l) for v, l in meta['cats'] if v.startswith('5830'))
for i, (v, label) in enumerate(boosters):
    m = re.search(r'-(.+)-\s*\[(FB\d+)\]', label)
    code = m.group(2)
    name = ' '.join(x.lower() if j and x.lower() in ('of', 'the', 'for', 'a', 'to', 'in') else x for j, x in enumerate(m.group(1).replace('’', "'").title().replace("'S", "'s").split()))
    rows = []
    for r in RARS:
        for img, no, nm in cards(v, r):
            rr = rar(r, img)
            if not rr or img in seen or not no.startswith(code): continue
            seen.add(img)
            rows.append([img.replace('_f', ''), nm, rr, IMG + img + '.webp', PAL[i % len(PAL)]])
    cnt = {}
    for x in rows: cnt[x[2]] = cnt.get(x[2], 0) + 1
    p = {r: q for r, q in HIT.items() if cnt.get(r)}
    p['R'] = 1 - sum(p.values())
    w = {r: p[r] / cnt[r] for r in p}
    hit = [r for r in ['R', 'L', 'SR', 'AA', 'SR★', 'L★', 'SCR', 'SCR★', 'SCR★★'] if cnt.get(r)]
    slots = [['C']] * 7 + [['UC']] * 3 + [['R'], hit]
    out['sets'][code] = {"name": f"{name} ({code})", "short": name, "colors": [PAL[i % len(PAL)], '#10141c'], "boxPacks": 24, "packSize": 12,
                         "types": [{"n": 24, "slots": slots}], "off": {}, "est": 1, "weights": {k: round(x, 8) for k, x in w.items()}, "alias": {}, "cards": rows}
    print(code, name, len(rows), cnt)

promos = []
for r in RARS:
    for img, no, nm in cards('583901', r):
        if img in seen: continue
        seen.add(img)
        promos.append(['PR-' + img.replace('_f', ''), nm, 'Promo', IMG + img + '.webp', '#e0562f'])
out['rarities']['Promo'] = {'tier': 'rr', 'order': 12, 'foil': 'shimmer', 'name': 'Promo'}
out['sets']['PR'] = {'name': 'Promos Fusion World', 'short': 'Promos', 'promo': 1, 'colors': ['#e0562f', '#10141c'], 'boxPacks': 0, 'packSize': 0,
                     'types': [], 'off': {}, 'est': 0, 'weights': {}, 'alias': {}, 'cards': promos}
print('promos', len(promos))
json.dump(out, open('games/fw.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
