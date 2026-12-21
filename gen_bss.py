"""Génère games/bss.json (Battle Spirits Saga, version anglaise) depuis le catalogue TCGplayer (python3 fetch_tcgcsv.py 72 DOSSIER, puis python3 gen_bss.py DOSSIER).
La gamme anglaise semble arrêtée (dernier booster : BSS06 Generational Link, décembre 2024). Images tcgplayer-cdn.tcgplayer.com affichées directement
(autorisé par Norah le 2026-12-21), rien n'est copié.

Booster de 12 cartes, display de 24 (fiches produit). Bandai ne publie AUCUN taux : recette ESTIMÉE
  7 C + 3 U + 1 R + 1 « hit » ; hit : X Rare 1/4, Collaboration Rare 1/8, Special Rare 1/12, Collaboration X Rare 1/48, Saga Rare 1/288, sinon R.
Les versions holo des C/U/R ne sont pas simulées à part. Gardés : BSS01 à BSS06 et Collaboration Booster CB01.
Écartés : box toppers, decks, Expansion Set, Lore Set, cartes d'avant-première. Promos = Battle Spirits Saga Promo Cards + Launch & Event Promos."""
import json, os, re, sys

D = sys.argv[1] if len(sys.argv) > 1 else 'bss_data'
BOOST = re.compile(r'BSS0\d|CB\d+')
COL = {'Red': '#d8333a', 'Purple': '#8a3fc0', 'Green': '#2f9a4a', 'White': '#c8c8d0', 'Yellow': '#e6c21f', 'Blue': '#2f6fd0'}
RAR = {'Common': 'C', 'Uncommon': 'U', 'Rare': 'R', 'X Rare': 'X', 'Special Rare': 'SP', 'Collaboration Rare': 'CR',
       'Collaboration X Rare': 'CX', 'Saga Rare': 'SR', 'EVA SAGA': 'SR'}
HIT = {'X': 1 / 4, 'CR': 1 / 8, 'SP': 1 / 12, 'CX': 1 / 48, 'SR': 1 / 288}


def ext(p, k): return next((e['value'] for e in p.get('extendedData', []) if e['name'] == k), '')


def clean(n): return re.sub(r'\s*\((?:SPR|SAGA|Textured Foil|Special Rare|Saga Rare|Collaboration[^)]*|X Rare|Alternate Art|Parallel|Foil|Holo|\d+)\)', '', n).strip()


def col(p):
    c = ext(p, 'Color').split(';')[0].split('/')[0].strip()
    return COL.get(c, '#8a8a96')


img = lambda p: p['imageUrl'].replace('_200w', '_in_1000x1000')
out = {"meta": {"icon": "🔥", "short": "Battle Spirits", "h1": "Battle Spirits Saga — Booster Sim", "packLabel": "BATTLE SPIRITS SAGA", "back": "BATTLE SPIRITS", "backImg": "images/bss-back.webp",
                "footer": "Liste et images : catalogue TCGplayer (via tcgcsv.com) · Taux NON publiés par Bandai : estimations (X Rare ~6 par display, Saga Rare très rare) · Battle Spirits © Bandai · Simulateur non officiel de fan, usage personnel",
                "charExclude": []},
       "rarities": {"C": {"tier": "c", "order": 1, "name": "Commune"}, "U": {"tier": "u", "order": 2, "name": "Peu commune"},
                    "R": {"tier": "r", "order": 3, "foil": "shimmer", "name": "Rare"}, "X": {"tier": "rr", "order": 4, "foil": "gold", "name": "X Rare"},
                    "CR": {"tier": "rr", "order": 5, "foil": "shimmer", "name": "Collaboration rare"}, "SP": {"tier": "top", "order": 6, "foil": "starlight", "name": "Special rare"},
                    "CX": {"tier": "top", "order": 7, "foil": "gold", "name": "Collaboration X rare"}, "SR": {"tier": "top", "order": 8, "foil": "rainbow", "name": "Saga rare"},
                    "Promo": {"tier": "rr", "order": 9, "foil": "shimmer", "name": "Promo"}, "Promo ★": {"tier": "top", "order": 10, "foil": "gold", "name": "Promo ★"}},
       "sets": {}}
groups = sorted(json.load(open(os.path.join(D, 'groups.json'), encoding='utf-8')), key=lambda g: g['publishedOn'])
promos = []
for g in groups:
    ab = g.get('abbreviation') or ''
    f = os.path.join(D, f"{g['groupId']}.json")
    if not os.path.exists(f): continue
    ps = json.load(open(f, encoding='utf-8'))
    if ab in ('BSSP', 'LEP'):
        for p in ps:
            r = ext(p, 'Rarity')
            if not r or r == 'None' or not ext(p, 'Number'): continue
            promos.append(['PR-' + str(p['productId']), clean(p['name']), 'Promo ★' if r in ('X Rare', 'Special Rare', 'Collaboration Rare', 'Anniversary Rare') else 'Promo', img(p), col(p)])
        continue
    if not BOOST.fullmatch(ab): continue
    rows, ids = [], set()
    for p in sorted(ps, key=lambda p: (ext(p, 'Number'), p['productId'])):
        r = RAR.get(ext(p, 'Rarity'))
        num = ext(p, 'Number')
        if not r or not num or 'Box Topper' in p['name']: continue
        cid = num if num not in ids else f"{num}-{p['productId']}"
        ids.add(cid)
        rows.append([cid, clean(p['name']), r, img(p), col(p)])
    if len(rows) < 60: continue
    cnt = {}
    for x in rows: cnt[x[2]] = cnt.get(x[2], 0) + 1
    pr = {r: q for r, q in HIT.items() if cnt.get(r)}
    pr['R'] = 1 - sum(pr.values())
    w = {r: pr[r] / cnt[r] for r in pr}
    hit = [r for r in ['R', 'X', 'CR', 'SP', 'CX', 'SR'] if cnt.get(r)]
    tally = {}
    for x in rows: tally[x[4]] = tally.get(x[4], 0) + 1
    c0 = max(tally, key=tally.get)
    name = g['name'].split(': ', 1)[-1]
    out['sets'][ab] = {"name": f"{name} ({ab})", "short": name, "colors": [c0, '#14100e'], "boxPacks": 24, "packSize": 12,
                       "types": [{"n": 24, "slots": [['C']] * 7 + [['U']] * 3 + [['R'], hit]}], "off": {}, "est": 1,
                       "weights": {k: round(x, 8) for k, x in w.items()}, "alias": {}, "cards": rows}
    print(ab, name, len(rows), cnt)
out['sets']['PR'] = {'name': 'Promos Battle Spirits Saga', 'short': 'Promos', 'promo': 1, 'colors': ['#d8333a', '#14100e'], 'boxPacks': 0, 'packSize': 0,
                     'types': [], 'off': {}, 'est': 0, 'weights': {}, 'alias': {}, 'cards': promos}
print(len(out['sets']) - 1, 'boosters', sum(len(s['cards']) for k, s in out['sets'].items() if k != 'PR'), 'cartes ; promos', len(promos), sum(x[2] == 'Promo ★' for x in promos), '★')
json.dump(out, open('games/bss.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
