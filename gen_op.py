"""Génère games/op.json (One Piece Card Game, version anglaise) depuis la liste officielle (fetch_op.py DOSSIER, puis python3 gen_op.py DOSSIER).
Images : Limitless TCG (limitlesstcg.nyc3.cdn.digitaloceanspaces.com, robots.txt tout autorisé), car le site officiel Bandai interdit
l'affichage de ses images ailleurs (Cross-Origin-Resource-Policy: same-site). Numéros vérifiés contre les images officielles par
check_op_images.py -> games/op_img_fix.json (corrections ; null = pas d'image chez Limitless, carte écartée).

Booster de 12 cartes, display de 24 (officiel, inscrit sur les sachets). Bandai ne publie AUCUN taux : tout le reste est ESTIMÉ
d'après des ouvertures communautaires de boîtes anglaises (tcgtalk.com) :
  OP : 6 C + 1 C ou Leader (Leader 1/10) + 3 UC + 1 R + 1 « hit » ; EB (pas d'UC) : 7 C + 1 C ou Leader + 3 R + 1 « hit ».
  Slot « hit » : SR 5 par boîte (0,21), parallèle (alt art de C à SR et leaders) 1/16 packs, SEC 1/32, SEC parallèle 1/288,
  SP 1/216, Treasure Rare 1/576, le reste en R.
Les parallèles d'autres sets réimprimées dans un booster (ex. OP17-119_p2 dans OP-18) sont gardées dans ce booster.
Écartés : PRB-01 et PRB-02 (Premium Booster, recette inconnue), decks de démarrage, DON!!."""
import html, json, os, re, sys

D = sys.argv[1] if len(sys.argv) > 1 else 'op_data'
B = 'https://en.onepiece-cardgame.com/'
LIM = 'https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/one-piece/'
FIX = json.load(open('games/op_img_fix.json')) if os.path.exists('games/op_img_fix.json') else {}


def limg(i):
    b = i[3:] if i.startswith('PR-') else i
    return FIX[i] if i in FIX else LIM + b.split('-')[0] + '/' + b + '_EN.webp'
COLORS = {'Red': '#d8333a', 'Green': '#1f9a5a', 'Blue': '#2f6fd0', 'Purple': '#7a3fc0', 'Black': '#3a3a44', 'Yellow': '#e6c21f'}


def parse(f):
    s = open(f, encoding='utf-8').read()
    out = []
    for m in re.finditer(r'<dl class="modalCol" id="([^"]+)">(.*?)</dl>', s, re.S):
        i, b = m.groups()
        info = re.findall(r'<span>([^<]*)</span>', b)[:3]
        nm = html.unescape(re.search(r'class="cardName">([^<]*)', b).group(1)).strip()
        img = re.search(r'data-src="\.\./(images/cardlist/card/[^"]+)"', b).group(1)
        col = re.search(r'<h3>Color</h3>([^<]*)', b)
        gi = re.search(r'Information Obtained</h3>([^<]*)', b)
        out.append(dict(id=i, rar=info[1].strip(), typ=info[2].strip(), name=nm, img=B + img, col=(col.group(1).strip() if col else ''),
                        get=html.unescape(gi.group(1)).strip() if gi else ''))
    return out


def rar(c):
    r, par = c['rar'], '_' in c['id']
    if r == 'SP CARD': return 'SP'
    if r == 'TR': return 'TR'
    if r == 'SEC': return 'SEC Parallel' if par else 'SEC'
    if r in ('C', 'UC', 'R', 'SR', 'L'): return 'Parallel' if par else r
    return None


out = {"meta": {"icon": "🏴‍☠️", "short": "One Piece", "h1": "One Piece Card Game — Booster Sim", "packLabel": "ONE PIECE CARD GAME", "back": "ONE PIECE", "backImg": "images/op-back.webp",
                "footer": "Cartes : liste officielle en.onepiece-cardgame.com (version anglaise), images Limitless TCG · Taux NON publiés par Bandai : estimations communautaires (SR ~5/boîte, parallèle ~1/16 packs, SEC ~1/32, SP ~1/216, Treasure Rare ~1/576, Leader ~1/10) · ONE PIECE © Eiichiro Oda/Shueisha, Toei Animation · Simulateur non officiel de fan, usage personnel",
                "charExclude": []},
       "rarities": {
           "C": {"tier": "c", "order": 1, "name": "Commune"}, "UC": {"tier": "u", "order": 2, "name": "Peu commune"},
           "L": {"tier": "u", "order": 2.5, "foil": "shimmer", "name": "Leader"},
           "R": {"tier": "r", "order": 3, "foil": "shimmer", "name": "Rare"}, "SR": {"tier": "rr", "order": 4, "foil": "gold", "name": "Super rare"},
           "Parallel": {"tier": "rr", "order": 5, "foil": "starlight", "name": "Parallèle (alt art)"},
           "SEC": {"tier": "top", "order": 6, "foil": "rainbow", "name": "Secret rare"},
           "SP": {"tier": "top", "order": 7, "foil": "rainbow", "name": "Carte SP"},
           "SEC Parallel": {"tier": "top", "order": 8, "foil": "starlight", "name": "Secret rare parallèle"},
           "TR": {"tier": "top", "order": 9, "foil": "gold", "name": "Treasure Rare"}},
       "sets": {}}
HIT = {'SR': .21, 'Parallel': 1 / 16, 'SEC': 1 / 32, 'SEC Parallel': 1 / 288, 'SP': 1 / 216, 'TR': 1 / 576}
series = json.load(open(os.path.join(D, 'series.json'), encoding='utf-8'))
order = []
for v, label in series:
    m = re.search(r'\[([A-Z0-9-]+)\]\s*$', label)
    if not m or not re.match(r'(OP|EB)', m.group(1)): continue
    code = m.group(1)
    name = re.sub(r'^(BOOSTER PACK|EXTRA BOOSTER)\s*', '', label[:m.start()]).strip().strip('-').strip()
    order.append((code, name, v))
order.sort(key=lambda x: (x[0].startswith('EB'), int(re.search(r'\d+', x[0]).group())))
def tt(n):
    w = n.replace('’', "'").title().split()
    return ' '.join(x.lower() if i and x.lower() in ('of', 'the', 'in', 'on', 'a', 'and', 'to') else x for i, x in enumerate(w)).replace("'S", "'s").replace('25Th', '25th')


for code, name, v in order:
    name = tt(name)
    rows, seen = [], set()
    for c in parse(os.path.join(D, v + '.html')):
        r = rar(c)
        if not r or c['id'] in seen: continue
        seen.add(c['id'])
        if FIX.get(c['id'], 1) is None: continue
        rows.append([c['id'], c['name'], r, limg(c['id']), c['col'].split('/')[0], c['typ'].title()])
    cnt = {}
    for x in rows: cnt[x[2]] = cnt.get(x[2], 0) + 1
    has = lambda r: cnt.get(r, 0) > 0
    p = {r: v2 for r, v2 in HIT.items() if has(r)}
    p['R'] = 1 - sum(p.values())
    p['L'] = .1
    p['C'] = .9
    w = {r: p[r] / cnt[r] for r in p if has(r)}
    hit = [r for r in ['R', 'SR', 'Parallel', 'SEC', 'SP', 'SEC Parallel', 'TR'] if has(r)]
    lead = ['C', 'L'] if has('L') else ['C']
    if has('UC'): slots = [['C']] * 6 + [lead] + [['UC']] * 3 + [['R'], hit]
    else: slots = [['C']] * 7 + [lead] + [['R']] * 3 + [hit]
    col = COLORS.get(max(COLORS, key=lambda k: sum(1 for x in rows if x[4] == k)), '#d8333a')
    out['sets'][code] = {"name": f"{name} ({code})", "short": name, "colors": [col, '#141018'], "boxPacks": 24, "packSize": 12,
                         "types": [{"n": 24, "slots": slots}], "off": {}, "est": 1, "weights": {k: round(x, 8) for k, x in w.items()}, "alias": {}, "cards": rows}
    print(code, len(rows), cnt)

# cartes promo (hors boosters) : page « Promotion card » de la liste officielle
STAR = re.compile(r'Champion|Winner|Finalist|Top ?\d|Judge|Treasure Cup|Flagship|Store Championship|Celebration|Anniversary|Premium', re.I)
promos = []
for c in parse(os.path.join(D, '569901.html')):
    if c['id'] in {r[0] for s in out['sets'].values() for r in s['cards']}: continue
    if FIX.get('PR-' + c['id'], 1) is None: continue
    promos.append(['PR-' + c['id'], c['name'], 'Promo ★' if STAR.search(c['get']) else 'Promo', limg('PR-' + c['id']), c['col'].split('/')[0], c['get'][:80]])
if promos:
    out['rarities']['Promo'] = {'tier': 'rr', 'order': 10, 'foil': 'shimmer', 'name': 'Promo'}
    out['rarities']['Promo ★'] = {'tier': 'top', 'order': 11, 'foil': 'gold', 'name': 'Promo ★'}
    out['sets']['PR'] = {'name': 'Promos One Piece', 'short': 'Promos', 'promo': 1, 'colors': ['#d8333a', '#141018'], 'boxPacks': 0, 'packSize': 0,
                         'types': [], 'off': {}, 'est': 0, 'weights': {}, 'alias': {}, 'cards': promos}
    print('promos', len(promos), sum(r[2] == 'Promo ★' for r in promos), '★')
os.makedirs('games', exist_ok=True)
json.dump(out, open('games/op.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
