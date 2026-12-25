"""Génère games/crb.json (CookieRun: Braverse, version anglaise) depuis le catalogue TCGplayer.
Usage : python3 fetch_tcgcsv.py 90 DOSSIER, puis python3 gen_crb.py DOSSIER, puis python3 inject_data.py game crb
Images tcgplayer-cdn.tcgplayer.com (affichées directement, rien n'est copié ; filigrane DEVSISTERS sur l'illustration).

Booster anglais de 9 cartes, display de 28 (fiches produit des boutiques, TCGplayer ; les photos des sachets BS3 et BS5 disent encore 5, comme en Corée). Devsisters ne publie AUCUN taux et aucun relevé de boîtes
n'a été trouvé : toute la répartition est SUPPOSÉE. 5 C + 2 U + 1 R + 1 carte variable (HIT, sinon une U). Ordre de grandeur par display :
7 SR, 3 UR, 3 SEC, 1 SSR, 1 SUR pour 3 displays, 1 EXR pour 16, 1 GXR pour 48. Seul indice : des prix de marché moyens compatibles
(SEC ~3 $, SSR ~19 $, SUR ~36 $, EXR ~112 $ pour une display à ~65 $).
SEC, SSR et SUR = illustrations alternatives des R, SR et UR, même numéro. Écartés : decks de démarrage (sauf leurs promos).
Nouveau booster : pris tout seul dès que ses cartes sont au catalogue ; ajouter ses couleurs à COL, puis son sachet (gen_tcgp_pack.py crb CLÉ=ID)."""
import collections, json, os, re, sys

D = sys.argv[1]
COL = {'BS1': ['#2f9be0', '#17408f'], 'BS3': ['#d9a52e', '#1f5f55'], 'BS5': ['#35b6d6', '#5b2f86'], 'BS8': ['#3d63c8', '#0f1838'], 'BS10': ['#a81f35', '#1d0d16'], 'BS12': ['#e58ad0', '#2f8fc8']}
HIT = {'SR': 7 / 28, 'UR': 3 / 28, 'SEC': 3 / 28, 'SSR': 1 / 28, 'SUR': 1 / 84, 'EXR': 1 / 448, 'GXR': 1 / 1344}
RAR = {'C': ('c', '', 'Commune'), 'U': ('u', '', 'Peu commune'), 'R': ('r', 'shimmer', 'Rare'), 'SR': ('r', 'silver', 'Super rare'), 'UR': ('rr', 'gold', 'Ultra rare'),
       'SEC': ('rr', 'sapphire', 'Secret rare'), 'SSR': ('rr', 'rainbow', 'Secret super rare'), 'SUR': ('top', 'rainbow', 'Secret ultra rare'), 'EXR': ('top', 'starlight', 'Extra rare'),
       'GXR': ('top', 'starlight', 'Genesis extra rare'), 'Promo': ('rr', 'shimmer', 'Promo'), 'Promo ★': ('top', 'gold', 'Promo ★')}
TEINTE = {'Red': '#d8333a', 'Yellow': '#e6b91f', 'Green': '#1f9a5a', 'Blue': '#2f6fd0', 'Purple': '#8a3fc0', 'Black': '#33333d'}
PRESTIGE = re.compile(r'Champion|Finalist|Runner|Top \d|Serial|WCS|Winner', re.I)
ext = lambda p, k: next((e['value'] for e in p.get('extendedData', []) if e['name'] == k), '')
img = lambda p: p['imageUrl'].replace('_200w', '_in_1000x1000')
teinte = lambda p: TEINTE.get(ext(p, 'Color'), '#c9a26a')


def nom(n):
    n = re.sub(r'\s*\((?:[A-Z]+\d*-)?\d+\)|\s*\((?:U|SEC|SSR|SUR|EXR|GXR|Ver\. ?\d+)\)', '', n)
    return re.sub(r'(\S)\(', r'\1 (', n).replace('Gingerbrave', 'GingerBrave').strip()


groups = sorted(json.load(open(os.path.join(D, 'groups.json'), encoding='utf-8')), key=lambda g: int((re.match(r'BS(\d+)', g.get('abbreviation') or '') or [0, 999])[1]))
lire = lambda g: [p for p in json.load(open(os.path.join(D, f"{g['groupId']}.json"), encoding='utf-8')) if ext(p, 'Rarity') and p['imageCount']]          # sans photo au catalogue : écartée
sets, promos = {}, []
for g in groups:
    ab = g.get('abbreviation') or ''; ps = lire(g)
    if ab in ('P', 'CRB_CCS'):
        promos += [[f"PR-{p['productId']}", nom(p['name']), 'Promo ★' if PRESTIGE.search(p['name']) else 'Promo', img(p), teinte(p)] for p in ps]
        continue
    if not re.fullmatch(r'BS\d+(-BS\d+)?', ab) or len(ps) < 100: continue              # moins de 100 cartes : catalogue encore incomplet
    k = ab.split('-')[0]; rows = []
    for p in ps:
        r, v = ext(p, 'Rarity'), re.search(r'\(Ver\. ?(\d+)\)', p['name'])
        assert r in RAR, f"{ab} : rareté {r} à déclarer dans RAR et HIT"
        rows.append([ext(p, 'Number') + (f'-v{v[1]}' if v else '') + (f'-{r}' if r in ('SEC', 'SSR', 'SUR', 'EXR', 'GXR') else ''), nom(p['name']), r, img(p), teinte(p)])
    rows.sort(key=lambda x: [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', x[0])])
    assert len({x[0] for x in rows}) == len(rows), ab + ' : numéros en double'
    cnt = collections.Counter(x[2] for x in rows); pr = {r: q for r, q in HIT.items() if cnt[r]}; pr['U'] = 1 - sum(pr.values())
    sets[k] = {'name': f"{g['name']} ({ab})", 'short': g['name'], 'colors': COL.get(k, ['#d98a3a', '#3a1d10']), 'boxPacks': 28, 'packSize': 9,
               'types': [{'n': 28, 'slots': [['C']] * 5 + [['U']] * 2 + [['R'], ['U'] + [r for r in HIT if cnt[r]]]}], 'off': {}, 'est': 1,
               'weights': {r: round(q / cnt[r], 8) for r, q in pr.items()}, 'alias': {}, 'cards': rows}
    print(k, g['name'], len(rows), dict(cnt))
sets['PR'] = {'name': 'Promos CookieRun', 'short': 'Promos', 'promo': 1, 'colors': ['#d98a3a', '#3a1d10'], 'boxPacks': 0, 'packSize': 0, 'types': [], 'off': {}, 'est': 0, 'weights': {}, 'alias': {}, 'cards': promos}
out = {'meta': {'icon': '🍪', 'short': 'CookieRun', 'h1': 'CookieRun: Braverse — Booster Sim', 'title': 'Booster Sim — CookieRun: Braverse', 'packLabel': 'COOKIERUN BRAVERSE', 'back': 'COOKIERUN',
                'backImg': 'images/crb-back.webp', 'charExclude': [],
                'footer': 'Liste et images : catalogue TCGplayer (via tcgcsv.com) · Taux NON publiés par Devsisters : répartition des raretés entièrement supposée · CookieRun © Devsisters Corp. · Simulateur non officiel de fan, usage personnel'},
       'rarities': {r: {'tier': t, 'order': i, **({'foil': f} if f else {}), 'name': n} for i, (r, (t, f, n)) in enumerate(RAR.items(), 1)}, 'sets': sets}
json.dump(out, open('games/crb.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('promos', len(promos), sum(x[2] == 'Promo ★' for x in promos), '★ ·', sum(len(s['cards']) for s in sets.values()), 'cartes en tout')
