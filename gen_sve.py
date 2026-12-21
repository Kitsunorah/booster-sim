"""Génère games/sve.json (Shadowverse: Evolve, version anglaise) depuis le catalogue TCGplayer (python3 fetch_tcgcsv.py 73 DOSSIER, puis python3 gen_sve.py DOSSIER).
Pourquoi TCGplayer : le site officiel en.shadowverse-evolve.com bloque les serveurs cloud (404) et ne fournit pas d'API ; images tcgplayer-cdn.tcgplayer.com
affichées directement (autorisé par Norah le 2026-12-21), rien n'est copié.

Booster de 8 cartes (officiel, fiche BP16), display de 16 jusqu'à fin 2024 puis 12. Bushiroad ne publie AUCUN taux : recette ESTIMÉE
  4 Bronze + 2 Silver + 1 Gold + 1 « hit » ; hit : Legendary 1/3, Premium (foil) 1/3, Super Legendary 1/8, Anniversary 1/60,
  Ultimate 1/120, Special 1/240, Super Special 1/480, sinon Gold.
Gardés : boosters BP et crossover CP. Les « Combined Sets » (BP12+13, BP14+15, BP19+20, BP21+22) sont vendus en UN seul booster qui mélange
les deux listes : ils sont fusionnés en un set. Écartés (recettes différentes ou inconnues) : decks, Gloryfinder, SP01, ECP, jetons, cartes sans rareté."""
import json, os, re, sys

D = sys.argv[1] if len(sys.argv) > 1 else 'sve_data'
BOOST = re.compile(r'(BP|CP)\d+')
COL = {'Forestcraft': '#3f9a3a', 'Swordcraft': '#c9a227', 'Runecraft': '#3c6fd1', 'Dragoncraft': '#d0612a', 'Abysscraft': '#8b2f6b',
       'Havencraft': '#d9d2b0', 'Neutral': '#8a8a96', 'Shadowcraft': '#6a3fa0', 'Bloodcraft': '#b3243a', 'Portalcraft': '#2aa6a6'}
RAR = {'Bronze': 'B', 'Silver': 'S', 'Gold': 'G', 'Legendary': 'L', 'Premium': 'P', 'Super Legendary': 'SL', 'Ultimate': 'U',
       'Special': 'SP', 'Super Special': 'SSP', 'Anniversary': 'AN'}
MERGE = {'BP13': 'BP12', 'BP15': 'BP14', 'BP20': 'BP19', 'BP22': 'BP21'}
HIT = {'L': 1 / 3, 'P': 1 / 3, 'SL': 1 / 8, 'AN': 1 / 60, 'U': 1 / 120, 'SP': 1 / 240, 'SSP': 1 / 480}


def ext(p, k): return next((e['value'] for e in p.get('extendedData', []) if e['name'] == k), '')


def clean(n):
    n = re.sub(r'\s*-\s*[A-Z]*\d+EN\s*\(Foil\)', '', n)
    n = re.sub(r'\s*\((?:PR-?\d+(?:EN)?|SL\d+EN|\d+EN)\)', '', n)
    return re.sub(r'\s*\((?:SL|U|SP|SSP|Foil|Anniversary|AN)\)', '', n).strip()


img = lambda p: p['imageUrl'].replace('_200w', '_in_1000x1000')
out = {"meta": {"icon": "🃏", "short": "Shadowverse", "h1": "Shadowverse: Evolve — Booster Sim", "packLabel": "SHADOWVERSE EVOLVE", "back": "SHADOWVERSE", "backImg": "images/sve-back.webp",
                "footer": "Liste et images : catalogue TCGplayer (via tcgcsv.com) · Taux NON publiés par Bushiroad : estimations (Legendary ~1/3 packs, Super Legendary ~1/8, Ultimate ~1 boîte sur 10) · Shadowverse © Cygames · Simulateur non officiel de fan, usage personnel",
                "charExclude": []},
       "rarities": {"B": {"tier": "c", "order": 1, "name": "Bronze"}, "S": {"tier": "u", "order": 2, "name": "Silver"},
                    "G": {"tier": "r", "order": 3, "foil": "shimmer", "name": "Gold"}, "L": {"tier": "rr", "order": 4, "foil": "gold", "name": "Legendary"},
                    "P": {"tier": "rr", "order": 5, "foil": "shimmer", "name": "Premium"}, "SL": {"tier": "top", "order": 6, "foil": "starlight", "name": "Super Legendary"},
                    "AN": {"tier": "top", "order": 7, "foil": "gold", "name": "Anniversary"}, "U": {"tier": "top", "order": 8, "foil": "rainbow", "name": "Ultimate"},
                    "SP": {"tier": "top", "order": 9, "foil": "rainbow", "name": "Special"}, "SSP": {"tier": "top", "order": 10, "foil": "rainbow", "name": "Super Special"},
                    "Promo": {"tier": "rr", "order": 11, "foil": "shimmer", "name": "Promo"}, "Promo ★": {"tier": "top", "order": 12, "foil": "gold", "name": "Promo ★"}},
       "sets": {}}
groups = sorted(json.load(open(os.path.join(D, 'groups.json'), encoding='utf-8')), key=lambda g: g['publishedOn'])
promos, pools = [], {}
for g in groups:
    ab = g.get('abbreviation') or ''
    f = os.path.join(D, f"{g['groupId']}.json")
    if not os.path.exists(f): continue
    ps = json.load(open(f, encoding='utf-8'))
    if ab == 'SVPR':
        for p in ps:
            if not ext(p, 'Number') or '/T' in ext(p, 'Number'): continue
            promos.append(['PR-' + str(p['productId']), clean(p['name']), 'Promo ★' if any(k in p['name'] for k in ('Foil', 'Stamped', 'Judge', 'Showdown', 'Champion', 'Winner')) else 'Promo',
                           img(p), COL.get(ext(p, 'Class'), '#8a8a96')])
        continue
    if not BOOST.fullmatch(ab): continue
    rows, ids = [], set()
    for p in sorted(ps, key=lambda p: (ext(p, 'Number'), p['productId'])):
        r = RAR.get(ext(p, 'Rarity'))
        if not r: continue
        num = ext(p, 'Number')
        cid = num if num and num not in ids else f"{num}-{p['productId']}"
        ids.add(cid)
        rows.append([cid, clean(p['name']), r, img(p), COL.get(ext(p, 'Class'), '#8a8a96')])
    key = MERGE.get(ab, ab)
    if key in pools: pools[key][1].extend(rows); pools[key][0].append(g)
    else: pools[key] = ([g], rows)
for key, (gs, rows) in pools.items():
    g = gs[0]
    ab = key
    if len(rows) < 60: continue
    cnt = {}
    for x in rows: cnt[x[2]] = cnt.get(x[2], 0) + 1
    if not all(cnt.get(k) for k in 'BSG'): continue
    pr = {r: q for r, q in HIT.items() if cnt.get(r)}
    pr['G'] = 1 - sum(pr.values())
    w = {r: pr[r] / cnt[r] for r in pr}
    hit = [r for r in ['G', 'L', 'P', 'SL', 'AN', 'U', 'SP', 'SSP'] if cnt.get(r)]
    tally = {}
    for x in rows: tally[x[4]] = tally.get(x[4], 0) + 1
    col = max(tally, key=tally.get)
    box = 16 if g['publishedOn'] < '2025-01' else 12
    name = ' & '.join(x['name'].split(': ', 1)[-1] for x in gs)
    ab = '+'.join(x['abbreviation'] for x in gs) if len(gs) > 1 else key
    out['sets'][key] = {"name": f"{name} ({ab})", "short": name, "colors": [col, '#12101a'], "boxPacks": box, "packSize": 8,
                       "types": [{"n": box, "slots": [['B']] * 4 + [['S']] * 2 + [['G'], hit]}], "off": {}, "est": 1,
                       "weights": {k: round(x, 8) for k, x in w.items()}, "alias": {}, "cards": rows}
    print(ab, name, box, len(rows), cnt)
out['sets']['PR'] = {'name': 'Promos Shadowverse', 'short': 'Promos', 'promo': 1, 'colors': ['#6a3fa0', '#12101a'], 'boxPacks': 0, 'packSize': 0,
                     'types': [], 'off': {}, 'est': 0, 'weights': {}, 'alias': {}, 'cards': promos}
print(len(out['sets']) - 1, 'boosters', sum(len(s['cards']) for k, s in out['sets'].items() if k != 'PR'), 'cartes ; promos', len(promos), sum(x[2] == 'Promo ★' for x in promos), '★')
json.dump(out, open('games/sve.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
