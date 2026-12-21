"""Génère games/ga.json (Grand Archive TCG, anglais) depuis l'API officielle (python3 fetch_ga.py ga_all.json, puis python3 gen_ga.py ga_all.json).
Images : api.gatcg.com/cards/images/... (CORS ouvert, s'affichent ailleurs ; testé dans Chromium le 2026-12-21).

Un booster = le set principal + ses cartes « First Edition » (UR, CSR, CUR) + ses sous-sets glissés dans les boosters
(Armaments, Pantheon, Grimoire, Opus Spotlights, Looking Glass Sights). Dawn of Ashes = sa First Edition.
Écartés : éditions Alter (rééditions), Prelude, decks, Re:Collection, Supporter Packs, Draft/Event Packs.

Weebs of the Shore ne publie PAS de recette de booster. Données officielles : 24 packs par boîte ; « en moyenne 3 foils et 1 UR par boîte »
(Dawn of Ashes) ; Collector Rare « 1 boîte sur 15 » (Fractured Crown, article Design Notes de gatcg.com).
Nombre de cartes lu sur les photos des sachets : 12 (DOA, ALC, DTR, RDO, PRD), 8 (FTC, HVN, PTM), 15 (AMB), 9 (CBL) ; MRC supposé 12 (pas de photo).
Tout le reste est ESTIMÉ : recette = (n-5) C + 2 U + 1 R + 1 C/U/R + 1 « hit » (SR 1/3, UR 1/24, CSR 1/360, CUR 1/1440, sinon R) ; DOA a
et ses CUR à 1/360 (ce sont ses seules Collector Rares)."""
import json, sys

IMG = 'https://api.gatcg.com'
RAR = {1: 'C', 2: 'U', 3: 'R', 4: 'SR', 5: 'UR', 6: 'PR', 7: 'CSR', 8: 'CUR', 9: 'CPR'}
ELEM = {'FIRE': '#e0562f', 'WATER': '#2f6fd0', 'WIND': '#1f9a5a', 'NORM': '#9a9aa8', 'ARCANE': '#8a3fc0', 'ASTRA': '#5a6ad8', 'CRUX': '#c8459a',
        'EXALTED': '#e6c21f', 'EXIA': '#3aa0c8', 'LUXEM': '#f0d070', 'NEOS': '#2aa88a', 'TERA': '#b07a3a', 'UMBRA': '#3a3a44'}
BOOSTERS = [  # code, nom, préfixes inclus, cartes par booster
    ('DOA', 'Dawn of Ashes', ['DOA 1st'], 12), ('FTC', 'Fractured Crown', ['FTC', 'FTCA'], 8),
    ('ALC', 'Alchemical Revolution', ['ALC', 'ALC 1st'], 12), ('MRC', 'Mercurial Heart', ['MRC', 'MRC 1st'], 12),
    ('AMB', 'Mortal Ambition', ['AMB', 'AMB 1st'], 15), ('HVN', 'Abyssal Heaven', ['HVN', 'HVN 1st'], 8),
    ('DTR', 'Distorted Reflections', ['DTR', 'DTR 1st'], 12), ('PTM', 'Phantom Monarchs', ['PTM', 'PTM 1st', 'PTMLGS'], 8),
    ('RDO', 'Radiant Origins', ['RDO', 'RDO 1st', 'RDOA', 'RDOP'], 12), ('PRD', '.asphodel/paradise', ['PRD', 'PRD 1st', 'PRDG', 'PRDP'], 12),
    ('CBL', '.asphodel/cantabile', ['CBL', 'CBL 1st', 'CBLOS', 'CBLP'], 9)]
PROMOS = ['KSP', 'P22', 'GSC', 'PRXY', 'P23', 'P24', 'SLC', 'P25', 'PP1', 'P26']
HIT = {'SR': 1 / 3, 'UR': 1 / 24, 'CSR': 1 / 360, 'CUR': 1 / 1440}

allc = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'ga_all.json', encoding='utf-8'))
by = {}
for c in allc:
    for e in c['editions']:
        by.setdefault(e['set']['prefix'], []).append((c, e))
out = {"meta": {"icon": "📜", "short": "Grand Archive", "h1": "Grand Archive TCG — Booster Sim", "packLabel": "GRAND ARCHIVE", "back": "GRAND ARCHIVE", "backImg": "images/ga-back.webp",
                "footer": "Cartes et images : API officielle api.gatcg.com · Recettes NON publiées : estimations (≈1 UR par boîte et Collector Rare ≈1 boîte sur 15 d'après gatcg.com, le reste estimé) · Grand Archive © Weebs of the Shore · Simulateur non officiel de fan, usage personnel",
                "charExclude": []},
       "rarities": {"C": {"tier": "c", "order": 1, "name": "Commune"}, "U": {"tier": "u", "order": 2, "name": "Peu commune"},
                    "R": {"tier": "r", "order": 3, "foil": "shimmer", "name": "Rare"}, "SR": {"tier": "rr", "order": 4, "foil": "gold", "name": "Super rare"},
                    "UR": {"tier": "rr", "order": 5, "foil": "rainbow", "name": "Ultra rare"},
                    "CSR": {"tier": "top", "order": 6, "foil": "starlight", "name": "Collector super rare"},
                    "CUR": {"tier": "top", "order": 7, "foil": "starlight", "name": "Collector ultra rare"},
                    "Promo": {"tier": "rr", "order": 8, "foil": "shimmer", "name": "Promo"},
                    "Promo ★": {"tier": "top", "order": 9, "foil": "gold", "name": "Collector promo"}},
       "sets": {}}


def row(c, e, r, pre=''):
    return [pre + e['set']['prefix'].replace(' ', '') + '-' + e['collector_number'], c['name'], r, IMG + e['image'], ELEM.get(c.get('element'), '#9a9aa8')]


for code, name, prefs, size in BOOSTERS:
    rows, seen = [], set()
    for p in prefs:
        for c, e in sorted(by.get(p, []), key=lambda x: x[1]['collector_number']):
            r = RAR.get(e['rarity'])
            if r not in ('C', 'U', 'R', 'SR', 'UR', 'CSR', 'CUR') or e['uuid'] in seen: continue
            seen.add(e['uuid'])
            x = row(c, e, r)
            if any(y[0] == x[0] for y in rows): x[0] += '-' + r     # même numéro, autre rareté (ex. DOA 1st : version normale + CUR)
            rows.append(x)
    cnt = {}
    for x in rows: cnt[x[2]] = cnt.get(x[2], 0) + 1
    p = {r: q for r, q in HIT.items() if cnt.get(r)}
    if 'CUR' in p and 'CSR' not in p: p['CUR'] = 1 / 360   # Dawn of Ashes : ses Collector Rares sont des CUR
    p['R'] = 1 - sum(p.values())
    w = {r: p[r] / cnt[r] for r in p}
    hit = [r for r in ['R', 'SR', 'UR', 'CSR', 'CUR'] if cnt.get(r)]
    slots = [['C']] * (size - 5) + [['U']] * 2 + [['R'], ['C', 'U', 'R'], hit]
    col = max(set(x[4] for x in rows), key=[x[4] for x in rows].count)
    out['sets'][code] = {"name": f"{name} ({code})", "short": name, "colors": [col, '#12141c'], "boxPacks": 24, "packSize": size,
                         "types": [{"n": 24, "slots": slots}], "off": {}, "est": 1, "weights": {k: round(x, 8) for k, x in w.items()}, "alias": {}, "cards": rows}
    print(code, name, len(rows), cnt)

promos = []
for p in PROMOS:
    for c, e in sorted(by.get(p, []), key=lambda x: x[1]['collector_number']):
        if RAR.get(e['rarity']) in ('PR', 'CPR'):
            x = row(c, e, 'Promo ★' if e['rarity'] == 9 else 'Promo', 'PR-')
            if any(y[0] == x[0] for y in promos): x[0] += '-' + e['uuid'][:4]
            promos.append(x)
out['sets']['PR'] = {'name': 'Promos Grand Archive', 'short': 'Promos', 'promo': 1, 'colors': ['#c9a03f', '#12141c'], 'boxPacks': 0, 'packSize': 0,
                     'types': [], 'off': {}, 'est': 0, 'weights': {}, 'alias': {}, 'cards': promos}
print('promos', len(promos), sum(x[2] == 'Promo ★' for x in promos), '★')
json.dump(out, open('games/ga.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
