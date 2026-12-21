"""Génère games/dg.json (Digimon Card Game, version anglaise) depuis la liste officielle (fetch_dg.py DOSSIER, puis python3 gen_dg.py DOSSIER).
Images : site officiel world.digimoncard.com (pas de robots.txt, pas d'en-tête Cross-Origin-Resource-Policy),
remplacées ensuite par le site japonais digimoncard.com (sans filigrane SAMPLE) quand la carte y existe : voir dg_jp.py.

Booster de 12 cartes, display de 24 (officiel). Bandai ne publie AUCUN taux : tout le reste est ESTIMÉ d'après des ouvertures
communautaires de boîtes anglaises (tcgtalk.com, Ignition of X sur 51 boîtes) :
  7 C + 3 U + 1 R + 1 « hit » ; slot « hit » : SR 0,27, UR 1/12 (sets qui en ont), SEC 1/32, alt art (C/U/R/P) 1/40,
  SR alt art 1/48, UR alt art 1/96, SEC alt art 1/288, le reste en R.
Écartés : AD-01 et RB01 (boosters de réédition, recette inconnue), box toppers, cartes Limited Card Pack, jetons, decks de démarrage.
Les alt arts d'autres sets glissées dans un booster (ex. BT6-081_P2 dans BT-21) sont gardées dans ce booster."""
import html, json, os, re, sys

D = sys.argv[1] if len(sys.argv) > 1 else 'dg_data'
IMG = 'https://world.digimoncard.com/images/cardlist/card/'
COLORS = {'red': '#d8333a', 'blue': '#2f6fd0', 'yellow': '#e6c21f', 'green': '#1f9a5a', 'black': '#3a3a44', 'purple': '#7a3fc0', 'white': '#c8c8d0'}
SKIP_CAT = {'522035', '522017'}
SKIP_NOTE = re.compile(r'Box Topper|Limited Card Pack', re.I)


def parse(v):
    s = open(os.path.join(D, v + '.html'), encoding='utf-8').read()
    out = []
    for b in s.split('<li class="image_lists_item')[1:]:
        pid = re.search(r'class="popupCol" id="([^"]+)"', b).group(1)
        g = lambda rx: (lambda m: html.unescape(m.group(1)).strip() if m else '')(re.search(rx, b))
        out.append(dict(id=pid, r=g(r'cardRarity">\s*([^<]*?)\s*<'), name=g(r'cardTitle">\s*([^<]*?)\s*<'), typ=g(r'cardType">\s*([^<]*?)\s*<'),
                        col=(re.findall(r'cardColor_([a-z]+)">', b) or [''])[0], notes=g(r'Notes</dt>\s*<dd class="cardInfoData">\s*([^<]*?)\s*<')))
    return out


def rar(c):
    r, par = c['r'], '_P' in c['id']
    if r in ('C', 'U', 'R', 'P'): return 'AA' if par or r == 'P' else r
    if r in ('SR', 'UR', 'SEC'): return r + ' AA' if par else r
    return None


out = {"meta": {"icon": "🦖", "short": "Digimon", "h1": "Digimon Card Game — Booster Sim", "packLabel": "DIGIMON CARD GAME", "back": "DIGIMON", "backImg": "images/dg-back.webp",
                "footer": "Cartes : liste officielle world.digimoncard.com (version anglaise) · Images : site officiel japonais digimoncard.com (sans filigrane), anglais à défaut · Taux NON publiés par Bandai : estimations communautaires (SR ~1/4 packs, UR ~1/12, SEC ~1/32, alt art ~1/12 au total) · DIGIMON © Akiyoshi Hongo, Toei Animation · Simulateur non officiel de fan, usage personnel",
                "charExclude": []},
       "rarities": {
           "C": {"tier": "c", "order": 1, "name": "Commune"}, "U": {"tier": "u", "order": 2, "name": "Peu commune"},
           "R": {"tier": "r", "order": 3, "foil": "shimmer", "name": "Rare"}, "SR": {"tier": "rr", "order": 4, "foil": "gold", "name": "Super rare"},
           "AA": {"tier": "rr", "order": 5, "foil": "starlight", "name": "Alt art"},
           "UR": {"tier": "rr", "order": 6, "foil": "rainbow", "name": "Ultra rare"},
           "SR AA": {"tier": "top", "order": 7, "foil": "starlight", "name": "Super rare alt art"},
           "SEC": {"tier": "top", "order": 8, "foil": "rainbow", "name": "Secret rare"},
           "UR AA": {"tier": "top", "order": 9, "foil": "starlight", "name": "Ultra rare alt art"},
           "SEC AA": {"tier": "top", "order": 10, "foil": "starlight", "name": "Secret rare alt art"}},
       "sets": {}}
HIT = {'SR': .27, 'UR': 1 / 12, 'SEC': 1 / 32, 'AA': 1 / 40, 'SR AA': 1 / 48, 'UR AA': 1 / 96, 'SEC AA': 1 / 288}
cats = json.load(open(os.path.join(D, 'categories.json'), encoding='utf-8'))


def tt(n):
    w = n.replace('’', "'").title().split()
    return ' '.join(x.lower() if i and x.lower() in ('of', 'the', 'in', 'on', 'a', 'and', 'to') else x for i, x in enumerate(w)).replace("'S", "'s").replace('Xiii', 'XIII')


order = []
for v, label in cats:
    if not v.startswith('5220') or v in SKIP_CAT: continue
    m = re.search(r'\[([^\]］]+)[\]］]\s*$', label)
    name = re.sub(r'^(Booster|Extra Booster|EXTRA BOOSTER|Theme Booster)\s+', '', label[:m.start()] if m else label, flags=re.I).strip()
    vm = re.search(r'Ver\.?\s*(\d\.\d)', label)
    code = ('V' + vm.group(1)) if vm else m.group(1).replace('-', '')
    code = re.sub(r'^(BT|EX)0?(\d+)$', lambda x: f'{x.group(1)}-{int(x.group(2)):02d}', code)
    order.append((code, tt(name), v))
order.sort(key=lambda x: int(x[2]))
seen = set()
for code, name, v in order:
    rows = []
    for c in parse(v):
        r = rar(c)
        if not r or c['id'] in seen or SKIP_NOTE.search(c['notes']) or c['typ'] in ('Digimon Token', ''): continue
        seen.add(c['id'])
        rows.append([c['id'], c['name'], r, IMG + c['id'] + '.png', COLORS.get(c['col'], '#888'), c['typ']])
    cnt = {}
    for x in rows: cnt[x[2]] = cnt.get(x[2], 0) + 1
    has = lambda r: cnt.get(r, 0) > 0
    p = {r: q for r, q in HIT.items() if has(r)}
    p['R'] = 1 - sum(p.values())
    w = {r: p[r] / cnt[r] for r in p}
    hit = [r for r in ['R', 'SR', 'AA', 'UR', 'SR AA', 'SEC', 'UR AA', 'SEC AA'] if has(r)]
    slots = [['C']] * 7 + [['U']] * 3 + [['R'], hit]
    tally = {}
    for x in rows: tally[x[4]] = tally.get(x[4], 0) + 1
    col = max(tally, key=tally.get) if tally else '#2f6fd0'
    short = re.sub(r'^(Release )?Special Booster ', 'Special ', name)
    out['sets'][code] = {"name": f"{name} ({code})" if not code.startswith('V') else name, "short": short, "colors": [col, '#10141c'], "boxPacks": 24, "packSize": 12,
                         "types": [{"n": 24, "slots": slots}], "off": {}, "est": 1, "weights": {k: round(x, 8) for k, x in w.items()}, "alias": {}, "cards": rows}
    print(code, name, len(rows), cnt)

STAR = re.compile(r'Champion|Winner|Finalist|Top ?\d|Judge|Regional|National|World|Ultimate Cup|Gen Con|FEST|Celebration', re.I)
promos = []
for v in ['522901', '522903', '522902', '522905']:
    for c in parse(v):
        if c['id'] in seen or not c['name']: continue
        seen.add(c['id'])
        star = STAR.search(c['notes']) and not re.search(r'Particip', c['notes'], re.I)
        promos.append(['PR-' + c['id'], c['name'], 'Promo ★' if star else 'Promo', IMG + c['id'] + '.png', COLORS.get(c['col'], '#888'), c['notes'][:80]])
out['rarities']['Promo'] = {'tier': 'rr', 'order': 11, 'foil': 'shimmer', 'name': 'Promo'}
out['rarities']['Promo ★'] = {'tier': 'top', 'order': 12, 'foil': 'gold', 'name': 'Promo ★'}
out['sets']['PR'] = {'name': 'Promos Digimon', 'short': 'Promos', 'promo': 1, 'colors': ['#2f6fd0', '#10141c'], 'boxPacks': 0, 'packSize': 0,
                     'types': [], 'off': {}, 'est': 0, 'weights': {}, 'alias': {}, 'cards': promos}
print('promos', len(promos), sum(r[2] == 'Promo ★' for r in promos), '★')
json.dump(out, open('games/dg.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
if os.path.exists('games/dg_jp.json'):  # images japonaises sans filigrane (python3 dg_jp.py pour revérifier)
    os.system(sys.executable + ' dg_jp.py --apply')
