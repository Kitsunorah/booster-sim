"""Génère games/vg.json (Cardfight!! Vanguard DivineZ, version anglaise) depuis le catalogue TCGplayer
(python3 fetch_tcgcsv.py 16 DOSSIER '^DZ-BT', puis python3 gen_vg.py DOSSIER).
Pourquoi TCGplayer : le site officiel en.cf-vanguard.com bloque les serveurs cloud (404) et n'a pas d'API ; images tcgplayer-cdn.tcgplayer.com
affichées directement (autorisé par Norah le 2026-12-21), rien n'est copié.

Seule l'ère actuelle DivineZ est prise (boosters DZ-BT01 à DZ-BT17). Booster de 7 cartes, display de 16 (fiches produit).
Bushiroad ne publie AUCUN taux : recette ESTIMÉE
  4 C + 1 R + 1 RR/RRR (RRR 1/4, soit ~4 par display) + 1 slot parallèle : FR 1/3, FFR 1/8, SR 1/16, ORR 1/16, R+ 1/16, SEC 1/48, DSR 1/1000, sinon C.
Écartés : cartes EX (sous-série à part), raretés rares propres à un seul set (SER, SECV, RE, 15thSP…), jetons. Pas de promos (TCGplayer n'en liste pas pour DivineZ)."""
import json, os, re, sys

D = sys.argv[1] if len(sys.argv) > 1 else 'vg_data'
BOOST = re.compile(r'DZ-BT\d+')
COL = {'Dragon Empire': '#d0362a', 'Dark States': '#7a3fb0', 'Brandt Gate': '#3c6fd1', 'Keter Sanctuary': '#d9b23a',
       'Stoicheia': '#3f9a3a', 'Lyrical Monasterio': '#e57fb4'}
RAR = {'C': 'C', 'R': 'R', 'RR': 'RR', 'RRR': 'RRR', 'ORR': 'ORR', 'R+': 'R+', 'FR': 'FR', 'Frame Rare': 'FR', 'FFR': 'FFR',
       'Double Frame Rare': 'FFR', 'SR': 'SR', 'SEC': 'SEC', 'DSR': 'DSR'}
FOIL = {'FR': 1 / 3, 'FFR': 1 / 8, 'SR': 1 / 16, 'ORR': 1 / 16, 'R+': 1 / 16, 'SEC': 1 / 48, 'DSR': 1 / 1000}


def ext(p, k): return next((e['value'] for e in p.get('extendedData', []) if e['name'] == k), '')


def clean(n): return re.sub(r'\s*\((?:FR|FFR|SR|SEC|DSR|ORR|R\+|RRR|RR|Frame Rare|Double Frame Rare|Secret Rare|Special Rare|Origin Rare|Parallel|Foil|\d+)\)', '', n).strip()


img = lambda p: p['imageUrl'].replace('_200w', '_in_1000x1000')
out = {"meta": {"icon": "⚜️", "short": "Vanguard", "h1": "Cardfight!! Vanguard — Booster Sim", "packLabel": "CARDFIGHT!! VANGUARD", "back": "VANGUARD", "backImg": "images/vg-back.webp",
                "footer": "Liste et images : catalogue TCGplayer (via tcgcsv.com) · Ère DivineZ · Taux NON publiés par Bushiroad : estimations (RRR ~4 par display, SEC ~1 display sur 3) · Cardfight!! Vanguard © bushiroad · Simulateur non officiel de fan, usage personnel",
                "charExclude": []},
       "rarities": {"C": {"tier": "c", "order": 1, "name": "Commune (C)"}, "R": {"tier": "u", "order": 2, "name": "Rare (R)"},
                    "RR": {"tier": "r", "order": 3, "foil": "shimmer", "name": "Double rare (RR)"}, "RRR": {"tier": "rr", "order": 4, "foil": "gold", "name": "Triple rare (RRR)"},
                    "FR": {"tier": "r", "order": 5, "foil": "shimmer", "name": "Frame rare (FR)"}, "R+": {"tier": "rr", "order": 6, "foil": "shimmer", "name": "Rare + (R+)"},
                    "FFR": {"tier": "rr", "order": 7, "foil": "gold", "name": "Double frame rare (FFR)"}, "ORR": {"tier": "rr", "order": 8, "foil": "starlight", "name": "Origin rare (ORR)"},
                    "SR": {"tier": "top", "order": 9, "foil": "starlight", "name": "Special rare (SR)"}, "SEC": {"tier": "top", "order": 10, "foil": "rainbow", "name": "Secret rare (SEC)"},
                    "DSR": {"tier": "top", "order": 11, "foil": "rainbow", "name": "Divine secret rare (DSR)"}},
       "sets": {}}
groups = sorted(json.load(open(os.path.join(D, 'groups.json'), encoding='utf-8')), key=lambda g: g['publishedOn'])
for g in groups:
    ab = g.get('abbreviation') or ''
    f = os.path.join(D, f"{g['groupId']}.json")
    if not BOOST.fullmatch(ab) or not os.path.exists(f): continue
    rows, ids = [], set()
    for p in sorted(json.load(open(f, encoding='utf-8')), key=lambda p: (ext(p, 'Number'), p['productId'])):
        r = RAR.get(ext(p, 'Rarity'))
        num = ext(p, 'Number')
        if not r or not num or '/EX' in num: continue
        cid = num if num not in ids else f"{num}-{p['productId']}"
        ids.add(cid)
        rows.append([cid, clean(p['name']), r, img(p), COL.get(ext(p, 'Nation'), '#8a8a96')])
    if len(rows) < 60: continue
    cnt = {}
    for x in rows: cnt[x[2]] = cnt.get(x[2], 0) + 1
    pf = {r: q for r, q in FOIL.items() if cnt.get(r)}
    pf['C'] = 1 - sum(pf.values())
    w = {r: pf[r] / cnt[r] for r in pf}
    w['RR'], w['RRR'] = .75 / cnt['RR'], .25 / cnt['RRR']
    foil = [r for r in ['C', 'FR', 'R+', 'FFR', 'ORR', 'SR', 'SEC', 'DSR'] if cnt.get(r)]
    tally = {}
    for x in rows: tally[x[4]] = tally.get(x[4], 0) + 1
    col = max(tally, key=tally.get)
    name = g['name'].split(': ', 1)[-1]
    out['sets'][ab] = {"name": f"{name} ({ab})", "short": name, "colors": [col, '#0e1220'], "boxPacks": 16, "packSize": 7,
                       "types": [{"n": 16, "slots": [['C']] * 4 + [['R'], ['RR', 'RRR'], foil]}], "off": {}, "est": 1,
                       "weights": {k: round(x, 8) for k, x in w.items()}, "alias": {}, "cards": rows}
    print(ab, name, len(rows), cnt)
print(len(out['sets']), 'boosters', sum(len(s['cards']) for s in out['sets'].values()), 'cartes')
json.dump(out, open('games/vg.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
