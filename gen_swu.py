"""Génère games/swu.json (Star Wars Unlimited) depuis l'API swu-db (fetch_swu.py DOSSIER, puis python3 gen_swu.py DOSSIER).
Images : swudb.com (robots.txt : /images autorisé), redimensionnées par son Cloudflare (width=600, format auto = avif/webp) ;
promos : cdn.swu-db.com (champ FrontArt de l'API, pas de robots.txt).

Booster de 16 cartes, display de 24 (officiel) : 1 leader, 1 base, 9 communes, 3 peu communes, 1 Rare/Légendaire, 1 foil.
Taux OFFICIELS (FFG, Spark of Rebellion à Secrets of Power) : Légendaire 1/8, Hyperspace 2/3 packs, Hyperspace Rare/Légendaire 1/15,
foil Hyperspace R/L 1/50, Showcase (leaders) 1/288.
Depuis A Lawless Time (officiel) : plus de foil standard, au moins 1 Hyperspace + 1 Hyperspace foil par pack, Prestige 1/18.
Icons 2027 (officiel) : 9 cartes = 3 C, 1 C ou leader (25 %), 1 C Hyperspace, 2 U (dont une peut être Hyperspace R/L), 1 R/L, 1 Hyperspace foil.
ESTIMATIONS (non publiées) : répartition du 2/3 Hyperspace entre leader 1/12, base 1/12, une commune 0,42 et le foil 0,08 ; leader rare 1/6 ;
contenu du slot foil ; place de la Prestige (slot peu commune) ; Hyperspace R/L du slot foil après Lawless Time 15 %.
Le slot foil donne une carte normale (le reflet foil n'est pas simulé à part, comme pour Lorcana).
Écartés : cartes « Special » (decks de démarrage), jetons, versions foil en double, Prestige foil/numérotées (Carbonite),
Prestige de Jump to Lightspeed à Secrets of Power (boosters Carbonite seulement), Twin Suns 2026 et Intro Battle: Hoth (pas de boosters)."""
import json, os, sys

D = sys.argv[1] if len(sys.argv) > 1 else 'swu_data'
IMG = 'https://swudb.com/cdn-cgi/image/width=600,format=auto/images/cards/{}/{}.png'
SETS = [  # code, couleurs (sachet), époque de recette
    ('SOR', '#e2232a', 'A'), ('SHD', '#3b4bc8', 'A'), ('TWI', '#a3202a', 'A'), ('JTL', '#f5b915', 'A'), ('LOF', '#1fa3e0', 'A'),
    ('SEC', '#6d3bc8', 'A'), ('LAW', '#f05a1e', 'C'), ('ASH', '#4f6478', 'C'), ('HMW', '#1f9a4a', 'C'), ('IC27', '#3a7bd5', 'I'),
]
PROMO_SKIP = {'SOR', 'SHD', 'TWI', 'JTL', 'LOF', 'SEC', 'LAW', 'ASH', 'HMW', 'IC27', 'TS26', 'IBH'}
info = {s['setId']: s for s in json.load(open(os.path.join(D, 'sets.json'), encoding='utf-8'))}
load = lambda k: json.load(open(os.path.join(D, k + '.json'), encoding='utf-8')).get('data', [])


def name(c):
    return c['Name'] + (' - ' + c['Subtitle'] if c.get('Subtitle') else '')


def rar(c, era):
    """Rareté « simulateur » d'une carte (None = écartée)."""
    v, r, t = c['VariantType'], c['Rarity'], c.get('Type') or ''
    if r == 'Special' or c['Number'].startswith('T') or t.startswith('Token'): return None
    if v == 'Normal':
        if t == 'Leader': return 'Leader R' if r == 'Rare' else 'Leader'
        if t == 'Base' and r == 'Common': return 'Base'
        return r if r in ('Common', 'Uncommon', 'Rare', 'Legendary') else None
    if v == 'Hyperspace':
        if t == 'Leader': return 'Hyperspace Leader'
        if t == 'Base' and r == 'Common': return 'Hyperspace Base'
        return 'Hyperspace R' if r in ('Rare', 'Legendary') else 'Hyperspace'
    if v == 'Showcase': return 'Showcase'
    if v == 'Prestige' and era == 'C': return 'Prestige'
    return None   # Foil, Hyperspace Foil, Prestige Foil, Serialized… (doublons ou Carbonite)


out = {"meta": {"icon": "🌌", "short": "Star Wars Unlimited", "h1": "Star Wars: Unlimited — Booster Sim", "packLabel": "STAR WARS UNLIMITED",
                "back": "STAR WARS UNLIMITED", "backImg": "images/swu-back.webp", "hasLocalImg": False,
                "footer": "Cartes : API swu-db.com, images swudb.com · Taux officiels FFG (Légendaire 1/8, Hyperspace 2/3, Hyperspace R/L 1/15, Showcase 1/288 ; Prestige 1/18 depuis A Lawless Time) ; répartition par slot ESTIMÉE · Star Wars © Lucasfilm, Star Wars: Unlimited © Fantasy Flight Games · Simulateur non officiel de fan, usage personnel",
                "charExclude": ["Base", "Hyperspace Base"]},
       "rarities": {
           "Common": {"tier": "c", "order": 1, "name": "Commune"},
           "Base": {"tier": "c", "order": 1.5, "name": "Base"},
           "Uncommon": {"tier": "u", "order": 2, "name": "Peu commune"},
           "Leader": {"tier": "u", "order": 2.5, "name": "Leader commun"},
           "Hyperspace": {"tier": "r", "order": 3, "foil": "shimmer", "name": "Hyperspace"},
           "Hyperspace Base": {"tier": "r", "order": 3.2, "foil": "shimmer", "name": "Base Hyperspace"},
           "Rare": {"tier": "r", "order": 3.5, "foil": "silver", "name": "Rare"},
           "Leader R": {"tier": "r", "order": 3.7, "foil": "silver", "name": "Leader rare"},
           "Hyperspace Leader": {"tier": "rr", "order": 3.9, "foil": "sapphire", "name": "Leader Hyperspace"},
           "Legendary": {"tier": "rr", "order": 4, "foil": "gold", "name": "Légendaire"},
           "Hyperspace R": {"tier": "rr", "order": 4.5, "foil": "sapphire", "name": "Hyperspace Rare/Légendaire"},
           "Prestige": {"tier": "top", "order": 5, "foil": "ruby", "name": "Prestige"},
           "Showcase": {"tier": "top", "order": 6, "foil": "rainbow", "name": "Showcase"}},
       "sets": {}}

LEAD = {'Leader R': 1 / 6, 'Hyperspace Leader': 1 / 12, 'Showcase': 1 / 288}
FOIL_A = {'Common': .52, 'Uncommon': .25, 'Hyperspace': .08, 'Rare': .11, 'Legendary': .02, 'Hyperspace R': .02}
FOIL_C = {'Hyperspace': .85, 'Hyperspace R': .15}

for code, col, era in SETS:
    cards = load(code)
    rows = []
    for c in cards:
        r = rar(c, era)
        if not r: continue
        asp = (c.get('Aspects') or [''])[0]
        rows.append([f"{code}-{c['Number']}", name(c), r, IMG.format(code, c['Number']), asp, c.get('Type') or ''])
    rows.sort(key=lambda x: int(x[0].split('-')[1]))
    cnt = {}
    for x in rows: cnt[x[2]] = cnt.get(x[2], 0) + 1
    has = lambda r: cnt.get(r, 0) > 0
    p = {}

    def group(opts, probs, rest):
        """opts : raretés d'un même slot ; probs : probabilité visée par rareté ; rest : rareté qui prend le reste."""
        o = [r for r in opts if has(r)]
        for r in o:
            if r != rest: p[r] = probs[r]
        p[rest] = 1 - sum(p[r] for r in o if r != rest)
        return o

    if era == 'I':
        # Icons : le slot « commune ou leader » (25 % leader) porte aussi les leaders Hyperspace et Showcase (estimés)
        ls = group(['Common', 'Leader', 'Hyperspace Leader', 'Showcase'], {'Leader': .25 - 1 / 50 - 1 / 288, 'Hyperspace Leader': 1 / 50, 'Showcase': 1 / 288}, 'Common')
        us = group(['Uncommon', 'Hyperspace R'], {'Hyperspace R': 1 / 15}, 'Uncommon')
        rs = group(['Rare', 'Legendary'], {'Legendary': 1 / 8}, 'Rare')
        base = [['Common']] * 3 + [ls] + [['Hyperspace']] + [['Uncommon'], us] + [rs]
        foil = FOIL_C
    else:
        ls = group(['Leader', 'Leader R', 'Hyperspace Leader', 'Showcase'], LEAD, 'Leader')
        bs = group(['Base', 'Hyperspace Base'], {'Hyperspace Base': 1 / 12}, 'Base')
        rs = group(['Rare', 'Legendary'], {'Legendary': 1 / 8}, 'Rare')
        if era == 'A':
            cs = group(['Common', 'Hyperspace'], {'Hyperspace': .42}, 'Common')   # .42 + leader 1/12 + base 1/12 + foil .08 = 2/3
            us = group(['Uncommon', 'Hyperspace R'], {'Hyperspace R': 1 / 15}, 'Uncommon')
            base = [ls, bs] + [['Common']] * 8 + [cs] + [['Uncommon']] * 2 + [us, rs]
            foil = FOIL_A
        else:
            us = group(['Uncommon', 'Hyperspace R', 'Prestige'], {'Hyperspace R': 1 / 15, 'Prestige': 1 / 18}, 'Uncommon')
            base = [ls, bs] + [['Common']] * 8 + [['Hyperspace']] + [['Uncommon']] * 2 + [us, rs]
            foil = FOIL_C
    w = {r: p[r] / cnt[r] for r in p if has(r)}
    types = [{"n": round(24 * fp, 4), "slots": base + [[fr]]} for fr, fp in foil.items() if has(fr)]
    s = info[code]
    m, d, y = s['releaseDate'].split('/')
    out['sets'][code] = {"name": f"{s['fullName']} ({code})", "short": s['fullName'], "colors": [col, '#0b0d14'], "boxPacks": 24,
                         "packSize": len(types[0]['slots']), "types": types, "off": {}, "est": 1,
                         "weights": {k: round(v, 8) for k, v in w.items()}, "alias": {}, "released": f"20{y}-{int(m):02d}-{int(d):02d}", "cards": rows}
    print(code, len(rows), cnt)

# cartes promo (hors boosters) : récompenses de tournoi — sets promo de swu-db, versions foil en double écartées
STAR = ('Judge', 'Champion', 'Finalist', 'Top 4', 'Top 8', 'Top 16', 'Top 64', 'GC ', 'Convention', 'Showcase', 'Day Two', 'Day Three', 'Leaderboard', 'Event Exclusive')
promos = []
SKIP = set(json.load(open('games/swu_promos_skip.json'))) if os.path.exists('games/swu_promos_skip.json') else set()   # dedup_swu_promos.py
for k, s in info.items():
    if k in PROMO_SKIP: continue
    cards = [c for c in load(k) if c.get('FrontArt') and c.get('Rarity') != 'Token' and not c['Number'].startswith('T')]
    plain = {(c['Name'], c.get('Subtitle'), c['VariantType']) for c in cards}
    for c in cards:
        v = c['VariantType']
        if f"PR-{k}-{c['Number']}" in SKIP: continue
        if v.endswith(' Foil') and (c['Name'], c.get('Subtitle'), v[:-5]) in plain: continue
        star = any(t in v for t in STAR) or 'Judge' in s['fullName']
        promos.append([f"PR-{k}-{c['Number']}", name(c), 'Promo ★' if star else 'Promo', c['FrontArt'], v, s['fullName']])   # promos absentes de swudb.com : image cdn.swu-db.com
if promos:
    out['rarities']['Promo'] = {'tier': 'rr', 'order': 10, 'foil': 'shimmer', 'name': 'Promo'}
    out['rarities']['Promo ★'] = {'tier': 'top', 'order': 11, 'foil': 'gold', 'name': 'Promo ★'}
    out['sets']['PR'] = {'name': 'Promos Star Wars Unlimited', 'short': 'Promos', 'promo': 1, 'colors': ['#e2232a', '#0b0d14'], 'boxPacks': 0, 'packSize': 0,
                         'types': [], 'off': {}, 'est': 0, 'weights': {}, 'alias': {}, 'cards': promos}
    print('promos', len(promos), sum(r[2] == 'Promo ★' for r in promos), '★')
os.makedirs('games', exist_ok=True)
json.dump(out, open('games/swu.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
