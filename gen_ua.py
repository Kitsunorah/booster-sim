"""Génère games/ua.json (Union Arena, version anglaise) depuis le catalogue TCGplayer (python3 fetch_tcgcsv.py 81 DOSSIER, puis python3 gen_ua.py DOSSIER).
Pourquoi TCGplayer : le site officiel unionarena-tcg.com interdit d'afficher ses images ailleurs (Cross-Origin-Resource-Policy: same-site).
Images tcgplayer-cdn.tcgplayer.com (autorisé par Norah le 2026-12-21, affichage direct).

Booster de 12 cartes, display de 16 (officiel, fiches produit). Bandai ne publie AUCUN taux : recette ESTIMÉE d'après des ouvertures
communautaires (tcgtalk.com : ~6 SR par display, 1 à 2 alt arts ★ par display, AP « à faible taux ») :
  7 C + 3 U + 1 R + 1 « hit » ; hit : SR 0,33, R★ 1/50, SR★ 1/40, SR★★ 1/80, SR★★★ 1/240, alt art C/U 1/80, AP 1/16, AP★ 1/160, sinon R.
Écartés : decks de démarrage, Release Event Cards, New Card Selection, Advanced/Deck Collection, Precious Booster UP01, box toppers, AP numérotées."""
import json, os, re, sys

D = sys.argv[1] if len(sys.argv) > 1 else 'ua_data'
SKIP = re.compile(r'Box Topper|Serial|Pre-?Release|Prerelease', re.I)
PAL = ['#e0562f', '#2f6fd0', '#1f9a5a', '#e6c21f', '#8a3fc0', '#d8333a', '#f08a24', '#3aa0c8', '#c8459a', '#5a6ad8', '#2aa88a', '#d8a020']
COL = {'Red': '#d8333a', 'Blue': '#2f6fd0', 'Green': '#1f9a5a', 'Yellow': '#e6c21f', 'Purple': '#8a3fc0'}


def ext(p, k): return next((e['value'] for e in p.get('extendedData', []) if e['name'] == k), '')


def clean(n): return re.sub(r'\s*\((?:\d+|[^)]*[*+][^)]*|SP|Alternate Art|Parallel)\)', '', n).strip()


def rar(r):
    base, st = r.rstrip('*'), len(r) - len(r.rstrip('*'))
    if base in ('C', 'U'): return 'AA' if st else base
    if base == 'R': return 'R★' if st else 'R'
    if base == 'SR': return 'SR' + '★' * st
    if base == 'AP': return 'AP★' if st else 'AP'
    return None


img = lambda p: p['imageUrl'].replace('_200w', '_in_1000x1000')
out = {"meta": {"icon": "🌀", "short": "Union Arena", "h1": "Union Arena — Booster Sim", "packLabel": "UNION ARENA", "back": "UNION ARENA", "backImg": "images/ua-back.webp",
                "footer": "Liste et images : catalogue TCGplayer (via tcgcsv.com), le site officiel Bandai ne permettant pas d'afficher ses images · Taux NON publiés par Bandai : estimations communautaires (~6 SR et 1-2 alt arts ★ par display) · Chaque licence © ses ayants droit · Simulateur non officiel de fan, usage personnel",
                "charExclude": []},
       "rarities": {"C": {"tier": "c", "order": 1, "name": "Commune"}, "U": {"tier": "u", "order": 2, "name": "Peu commune"},
                    "R": {"tier": "r", "order": 3, "foil": "shimmer", "name": "Rare"}, "AP": {"tier": "r", "order": 4, "foil": "silver", "name": "Action Point"},
                    "SR": {"tier": "rr", "order": 5, "foil": "gold", "name": "Super rare"}, "AA": {"tier": "rr", "order": 6, "foil": "starlight", "name": "Alt art"},
                    "R★": {"tier": "rr", "order": 7, "foil": "starlight", "name": "Rare ★"}, "SR★": {"tier": "top", "order": 8, "foil": "starlight", "name": "Super rare ★"},
                    "AP★": {"tier": "top", "order": 9, "foil": "rainbow", "name": "Action Point ★"},
                    "SR★★": {"tier": "top", "order": 10, "foil": "starlight", "name": "Super rare ★★"},
                    "SR★★★": {"tier": "top", "order": 11, "foil": "starlight", "name": "Super rare ★★★"},
                    "Promo": {"tier": "rr", "order": 12, "foil": "shimmer", "name": "Promo"}, "Promo ★": {"tier": "top", "order": 13, "foil": "gold", "name": "Promo ★"}},
       "sets": {}}
HIT = {'SR': .33, 'R★': 1 / 50, 'SR★': 1 / 40, 'SR★★': 1 / 80, 'SR★★★': 1 / 240, 'AA': 1 / 80, 'AP': 1 / 16, 'AP★': 1 / 160}
groups = sorted(json.load(open(os.path.join(D, 'groups.json'), encoding='utf-8')), key=lambda g: g['publishedOn'])
promos = []
for i, g in enumerate(groups):
    ab = g.get('abbreviation') or ''
    ps = json.load(open(os.path.join(D, f"{g['groupId']}.json"), encoding='utf-8'))
    if ab == 'UEPR':
        for p in ps:
            r = ext(p, 'Rarity')
            if not r or r == 'None' or SKIP.search(p['name']): continue
            promos.append(['PR-' + str(p['productId']), clean(p['name']), 'Promo ★' if re.search(r'SR|UR', r) else 'Promo', img(p), COL.get(ext(p, 'Color'), '#e0562f'), ext(p, 'SeriesName')[:60]])
        continue
    if not re.fullmatch(r'UEX?\d+BT', ab): continue
    rows, ids = [], set()
    for p in sorted(ps, key=lambda p: (ext(p, 'Number'), p['productId'])):
        r = rar(ext(p, 'Rarity'))
        if not r or SKIP.search(p['name']): continue
        num = ext(p, 'Number').split('/')[-1]
        cid = num if num not in ids and r in ('C', 'U', 'R', 'SR', 'AP') else f"{num}-{p['productId']}"
        ids.add(cid)
        rows.append([cid, clean(p['name']), r, img(p), PAL[i % len(PAL)]])
    if len(rows) < 40: continue
    cnt = {}
    for x in rows: cnt[x[2]] = cnt.get(x[2], 0) + 1
    pr = {r: q for r, q in HIT.items() if cnt.get(r)}
    pr['R'] = 1 - sum(pr.values())
    w = {r: pr[r] / cnt[r] for r in pr}
    hit = [r for r in ['R', 'AP', 'SR', 'AA', 'R★', 'SR★', 'AP★', 'SR★★', 'SR★★★'] if cnt.get(r)]
    name = re.sub(r'^UEX?\d+BT:\s*', '', g['name']).strip()
    out['sets'][ab] = {"name": f"{name} ({ab})", "short": name, "colors": [PAL[i % len(PAL)], '#10141c'], "boxPacks": 16, "packSize": 12,
                       "types": [{"n": 16, "slots": [['C']] * 7 + [['U']] * 3 + [['R'], hit]}], "off": {}, "est": 1,
                       "weights": {k: round(x, 8) for k, x in w.items()}, "alias": {}, "cards": rows}
    print(ab, name, len(rows), cnt)
out['sets']['PR'] = {'name': 'Promos Union Arena', 'short': 'Promos', 'promo': 1, 'colors': ['#e0562f', '#10141c'], 'boxPacks': 0, 'packSize': 0,
                     'types': [], 'off': {}, 'est': 0, 'weights': {}, 'alias': {}, 'cards': promos}
print('promos', len(promos), sum(x[2] == 'Promo ★' for x in promos), '★')
json.dump(out, open('games/ua.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
