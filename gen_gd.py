"""Génère games/gd.json (Gundam Card Game, version anglaise) depuis le catalogue TCGplayer (python3 fetch_tcgcsv.py 86 DOSSIER, puis python3 gen_gd.py DOSSIER).
Pourquoi TCGplayer : le site officiel gundam-gcg.com interdit d'afficher ses images ailleurs (Cross-Origin-Resource-Policy: same-site), et la base
communautaire gcgapi.com interdit les robots d'IA dans son robots.txt. Images tcgplayer-cdn.tcgplayer.com (autorisé par Norah le 2026-12-21).

Booster de 12 cartes (officiel, fiche produit GD06), display de 24. Bandai ne publie AUCUN taux : recette ESTIMÉE d'après tcgtalk.com
(Stardust Trails, 13 boîtes : LR ~8 par boîte, alt arts ~2 par boîte, SP ~1 boîte sur 2-3, LR++ ~1 boîte sur 13) :
  7 C + 3 U + 1 R + 1 « hit » ; hit : LR 1/3, alt art C+/U+/R+ 1/16, LR+ 1/24, SP 1/60, ++ 1/312, sinon R.
Écartés : Edition Beta (boîte limitée), decks de démarrage, Deck Build Box, jetons et ressources promo. Promos = Gundam Promotional Cards."""
import json, os, re, sys

D = sys.argv[1] if len(sys.argv) > 1 else 'gd_data'
BOOST = re.compile(r'GD\d+|EB\d+')
COL = {'Blue': '#2f6fd0', 'Green': '#1f9a5a', 'Red': '#d8333a', 'White': '#c8c8d0', 'Purple': '#8a3fc0', 'Yellow': '#e6c21f'}


def ext(p, k): return next((e['value'] for e in p.get('extendedData', []) if e['name'] == k), '')


def clean(n): return re.sub(r'\s*\((?:SP|[CURL]+\+*|Alternate Art|Parallel|\d+)\)', '', n).strip()


def rar(p):
    r = ext(p, 'Rarity')
    if '(SP)' in p['name']: return 'SP'
    return {'Common': 'C', 'Uncommon': 'U', 'Rare': 'R', 'Legend Rare': 'LR', 'C+': 'AA', 'U+': 'AA', 'R+': 'AA', 'LR+': 'LR+', 'LR++': '++', 'C++': '++'}.get(r)


img = lambda p: p['imageUrl'].replace('_200w', '_in_1000x1000')
out = {"meta": {"icon": "🤖", "short": "Gundam", "h1": "Gundam Card Game — Booster Sim", "packLabel": "GUNDAM CARD GAME", "back": "GUNDAM", "backImg": "images/gd-back.webp",
                "footer": "Liste et images : catalogue TCGplayer (via tcgcsv.com), le site officiel Bandai ne permettant pas d'afficher ses images · Taux NON publiés par Bandai : estimations communautaires (LR ~1/3 packs, alt arts ~2 par boîte, LR++ ~1 boîte sur 13) · GUNDAM © SOTSU·SUNRISE · Simulateur non officiel de fan, usage personnel",
                "charExclude": []},
       "rarities": {"C": {"tier": "c", "order": 1, "name": "Commune"}, "U": {"tier": "u", "order": 2, "name": "Peu commune"},
                    "R": {"tier": "r", "order": 3, "foil": "shimmer", "name": "Rare"}, "LR": {"tier": "rr", "order": 4, "foil": "gold", "name": "Legend rare"},
                    "AA": {"tier": "rr", "order": 5, "foil": "starlight", "name": "Alt art (+)"}, "LR+": {"tier": "top", "order": 6, "foil": "starlight", "name": "Legend rare +"},
                    "SP": {"tier": "top", "order": 7, "foil": "rainbow", "name": "SP"}, "++": {"tier": "top", "order": 8, "foil": "starlight", "name": "Alt art ++"},
                    "Promo": {"tier": "rr", "order": 9, "foil": "shimmer", "name": "Promo"}, "Promo ★": {"tier": "top", "order": 10, "foil": "gold", "name": "Promo ★"}},
       "sets": {}}
HIT = {'LR': 1 / 3, 'AA': 1 / 16, 'LR+': 1 / 24, 'SP': 1 / 60, '++': 1 / 312}
groups = sorted(json.load(open(os.path.join(D, 'groups.json'), encoding='utf-8')), key=lambda g: g['publishedOn'])
promos = []
for g in groups:
    ab = g.get('abbreviation') or ''
    ps = json.load(open(os.path.join(D, f"{g['groupId']}.json"), encoding='utf-8'))
    if ab == 'GCG-PR':
        for p in ps:
            r = rar(p)
            if not r: continue
            promos.append(['PR-' + str(p['productId']), clean(p['name']), 'Promo ★' if r in ('LR', 'LR+', '++', 'SP') else 'Promo', img(p), COL.get(ext(p, 'Color'), '#2f6fd0')])
        continue
    if not BOOST.fullmatch(ab): continue
    rows, ids = [], set()
    for p in sorted(ps, key=lambda p: (ext(p, 'Number'), p['productId'])):
        r = rar(p)
        if not r: continue
        num = ext(p, 'Number')
        cid = num if num not in ids and r in ('C', 'U', 'R', 'LR') else f"{num}-{p['productId']}"
        ids.add(cid)
        rows.append([cid, clean(p['name']), r, img(p), COL.get(ext(p, 'Color'), '#888')])
    if len(rows) < 40: continue
    cnt = {}
    for x in rows: cnt[x[2]] = cnt.get(x[2], 0) + 1
    pr = {r: q for r, q in HIT.items() if cnt.get(r)}
    pr['R'] = 1 - sum(pr.values())
    w = {r: pr[r] / cnt[r] for r in pr}
    hit = [r for r in ['R', 'LR', 'AA', 'LR+', 'SP', '++'] if cnt.get(r)]
    tally = {}
    for x in rows: tally[x[4]] = tally.get(x[4], 0) + 1
    col = max(tally, key=tally.get)
    out['sets'][ab] = {"name": f"{g['name']} ({ab})", "short": g['name'], "colors": [col, '#10141c'], "boxPacks": 24, "packSize": 12,
                       "types": [{"n": 24, "slots": [['C']] * 7 + [['U']] * 3 + [['R'], hit]}], "off": {}, "est": 1,
                       "weights": {k: round(x, 8) for k, x in w.items()}, "alias": {}, "cards": rows}
    print(ab, g['name'], len(rows), cnt)
out['sets']['PR'] = {'name': 'Promos Gundam', 'short': 'Promos', 'promo': 1, 'colors': ['#2f6fd0', '#10141c'], 'boxPacks': 0, 'packSize': 0,
                     'types': [], 'off': {}, 'est': 0, 'weights': {}, 'alias': {}, 'cards': promos}
print('promos', len(promos), sum(x[2] == 'Promo ★' for x in promos), '★')
json.dump(out, open('games/gd.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
