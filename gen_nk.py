"""Génère games/nk.json (Naruto Kayou, cartes à collectionner, édition nord-américaine en anglais) depuis www.kayouofficial.com.
Usage : python3 gen_nk.py [clé ...]   (sans clé : toutes les séries ; avec : seulement celles-là, les autres sont gardées)
        puis python3 inject_data.py game nk
Une page par série : raretés, nombre de cartes et images (static-sg.kayouofficial.com, affichées directement, rien n'est copié ; filigrane KAYOU très pâle).
Le site n'écrit pas les numéros : ils suivent l'ordre d'affichage. Une carte déjà connue (même image) garde son numéro, pour ne jamais casser une collection.

Recettes : « Appearance Probability » du site pour heaven1, jin2, earth2, jin3, earth3. Celle d'earth1 (boîte de 20) n'est pas sur le site : elle vient de
gamertagmythras.com, qui cite la fiche Kayou. Celle de ninja1 n'est PAS publiée : estimée (est=1).
Le tableau de jin3 oublie les MR (8 cartes pourtant listées) : ajoutées ici à l'emplacement des raretés hautes (supposé).
Kayou ne dit pas comment se partage un emplacement « A/B/C » : proportionnel au nombre de cartes, avec les raretés hautes freinées (POIDS, estimation).
Nouvelle série : ajouter une ligne à SERIES, puis son sachet dans gen_nk_packs.py. inject_data.py ne vérifie pas les recettes : les contrôles sont ici."""
import collections, html, json, os, re, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'games', 'nk.json')
S = lambda *a: [x.split('/') for x in a]
SERIES = {  # clé : id de la page, préfixe des numéros imprimés, nom, couleurs, paquets par boîte, [(nombre, emplacements)], recette estimée
    'heaven1': ('5zdty4vj', 'NRSA01', 'Heaven Scroll 1', ['#3aa0e0', '#14202e'], 24,
                [(12, S('R', 'R', 'SR', 'PTR', 'PTR', *['SR/SSR/UR'] * 3)), (12, S('R', 'R', 'SR', 'PTR', 'PTR', *['SR/SSR/UR/PU/MR/BP/SP/SE'] * 3))], 0),
    'jin2': ('jj9iw6u0', 'NRSA02', 'Chapter Jin 2', ['#c8402f', '#22211f'], 12,
             [(2, S('R', 'R', 'R', 'SR', 'SR', 'SSR', 'PTR', 'PTR')), (10, S('R', 'R', 'SR', 'SSR', 'R/UR', 'PTR', 'PTR', 'SR/SSR/UR/PU/MR/BP/AR/SP/SE'))], 0),
    'earth1': ('ldbindyv', 'NRI01', 'Earth Scroll 1', ['#f08a24', '#7a2c08'], 20,
               [(4, S('R', 'R', 'R', 'SR', 'SR', 'SSR', 'UR', 'UR')), (16, S('R', 'R', 'R', 'SR', 'SR', 'SSR', 'UR/MR/SP/AR/CR', 'SSR/SR'))], 0),
    'earth2': ('8idoe481', 'NREA02', 'Earth Scroll 2', ['#e0442e', '#5a0f12'], 20,
               [(10, S('R', 'R', 'R', 'SR', 'SR', 'SSR', 'UR')), (10, S('R', 'R', 'R', 'SR', 'SR', 'SSR', 'SSR/◇UR/AR/MR/CR'))], 0),
    'jin3': ('cv8e3pgi', 'NRSA03', 'Chapter Jin 3', ['#f59a2c', '#16356b'], 12,
             [(10, S('R', 'R', 'R', 'SR', 'SSR', 'SR/SSR/UR', 'HR', 'HR')), (2, S('R', 'R', 'R', 'SR', 'SSR', 'PU/◇UR/HR/MR/BP/AR/ASP/◇ASP/SE', 'HR', 'HR'))], 0),
    'ninja1': ('0nyket49', 'NRCCNA', 'Ninja Age', ['#d9ae5a', '#17130f'], 16,
               [(10, S('SSR', 'SSR', 'UR', 'PTR', 'UR/MR/QR')), (6, S('SSR', 'UR', 'UR', 'PTR', 'MR/QR/SP/XR/◇QR/◇MR/◇XR'))], 1),
    'earth3': ('md6xr8u7', 'NREA03', 'Earth Scroll 3', ['#4aa8e8', '#0f3a6e'], 20,
               [(10, S('R', 'R', 'R', 'SR', 'SR', 'SR', 'SSR', 'UR')), (10, S('R', 'R', 'R', 'R', 'SR', 'SR', 'SSR', 'SR/MR/SP/CR'))], 0),
}
RAR = {  # rareté : niveau, reflet, nom officiel (ordre croissant)
    'R': ('c', '', 'Rare'), 'SR': ('u', 'shimmer', 'Super Rare'), 'PTR': ('u', 'silver', 'Platinum Rare'), 'HR': ('u', 'silver', 'Holo Rare'),
    'SSR': ('r', 'gold', 'Super Secret Rare'), 'UR': ('r', 'rainbow', 'Ultra Rare'), 'QR': ('rr', 'emerald', 'Cute Rare'), 'MR': ('rr', 'gold', 'Miracle Rare'),
    'PU': ('rr', 'sapphire', 'Parallel Universe'), 'BP': ('rr', 'ruby', 'Brush Rare'), 'AR': ('rr', 'rainbow', 'Amber Rare'), '◇UR': ('rr', 'starlight', 'Parallel Ultra Rare'),
    'XR': ('rr', 'rainbow', 'Extreme Rare'), 'SP': ('top', 'rainbow', 'Special'), 'CR': ('top', 'starlight', 'Creative Rare'), 'ASP': ('top', 'gold', 'Amber Special'),
    'SE': ('top', 'starlight', 'Scenario-E'), '◇QR': ('top', 'emerald', 'Cute Rare (Shining)'), '◇MR': ('top', 'starlight', 'Miracle Rare (Shining)'),
    '◇ASP': ('top', 'starlight', 'Parallel Amber Special'), '◇XR': ('top', 'starlight', 'Extreme Rare (Shining)')}
POIDS = {'rr': .7, 'top': .35}
SCENES = {'R', 'PTR', 'HR'}                              # titres d'épisodes et affiches, pas des personnages
NOMS = {'naruto': 'Naruto Uzumaki', 'sasuke': 'Sasuke Uchiha', 'sakura': 'Sakura Haruno', 'kakashi': 'Kakashi Hatake', 'gaara': 'Gaara', 'shikamaru': 'Shikamaru Nara',
        'neji': 'Neji Hyuga', 'hiruzen': 'Hiruzen Sarutobi', 'lee': 'Rock Lee', 'choji': 'Choji Akimichi', 'tsunade': 'Tsunade', 'minato': 'Minato Namikaze', 'kiba': 'Kiba Inuzuka',
        'itachi': 'Itachi Uchiha', 'chouji akimichi': 'Choji Akimichi', 'hyuga hanabi': 'Hanabi Hyuga', 'sakon ukon': 'Sakon & Ukon', 'sakon and ukon': 'Sakon & Ukon',
        'konohamaru': 'Konohamaru Sarutobi', 'hiruzen sarutobi &enma': 'Hiruzen Sarutobi & Enma', 'naruto x sasuke': 'Naruto x Sasuke'}


def nom(a, r, i):
    a = a.replace('（', ' (').replace('）', ')').replace('！', '!').replace('·', ' ').translate(str.maketrans('ōūŌŪ', 'ouOU'))
    a = re.sub(r'\s+', ' ', html.unescape(a)).strip()
    if r == 'PTR': return f"Affiche {re.sub(r'-?[0-9]+$', '', a).title().strip()} n° {i}"
    if r in SCENES: return re.sub(r'\s*(\d)/(\d)$', r' (\1/\2)', a)
    a = re.sub(r'^Ninja ', '', a)
    if a.lower() in NOMS: return NOMS[a.lower()]
    return a.title() if a.isupper() else a


def lire(page):
    u = 'https://www.kayouofficial.com/en-US/series/series-' + page
    s = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (booster-sim, usage perso)'}), timeout=60).read().decode('utf-8')
    tiers = [(r, int(n)) for r, n in re.findall(r'\\"name\\":\\"([^"\\]{1,8})\\",\\"subtitle\\":\\"[^"\\]*\\",\\"intro\\":\\"[^"\\]*\\".{0,40}?\\"count\\":(\d+)', s)]
    p = re.split(r'conduit-mobile-text-adjust">(\d\d)</span>', s); im = {}
    for i in range(1, len(p), 2):
        x = re.findall(r'<img src="(https://static-sg\.kayouofficial\.com/[^"]+)\.png" alt="([^"]*)" draggable', p[i + 1])
        if x: im[int(p[i])] = x
    assert tiers and [n for _, n in tiers] == [len(im.get(i + 1, [])) for i in range(len(tiers))], f'{page} : le nombre d\'images ne correspond pas aux raretés annoncées'
    return [(r, im[i + 1]) for i, (r, _) in enumerate(tiers)]


old = json.load(open(OUT, encoding='utf-8'))['sets'] if os.path.exists(OUT) else {}
sets = {}
for k, (page, pre, name, cols, box, types, est) in SERIES.items():
    if sys.argv[1:] and k not in sys.argv[1:] and k in old: sets[k] = old[k]; continue
    connus = {c[3]: c[0] for c in old.get(k, {}).get('cards', [])}; pris = set(connus.values()); cards = []
    for r, ims in lire(page):
        assert r in RAR, f'{k} : rareté {r} à déclarer dans RAR'
        for i, (u, a) in enumerate(ims, 1):
            u += '.webp'; cid = connus.get(u); n = i
            if not cid:
                while f'{pre}-{r}-{n:03d}' in pris: n += 1
                cid = f'{pre}-{r}-{n:03d}'
            pris.add(cid); cards.append([cid, nom(a, r, i), r, u])
    have = collections.Counter(c[2] for c in cards); used = {x for _, s in types for o in s for x in o}
    assert sum(n for n, _ in types) == box and len({len(s) for _, s in types}) == 1, k + ' : recette incohérente'
    assert used == set(have), f'{k} : raretés de la recette et des cartes différentes : {used ^ set(have)}'
    assert len({c[0] for c in cards}) == len(cards), k + ' : numéros en double'
    sets[k] = {'name': f'{name} ({pre})', 'short': name, 'colors': cols, 'boxPacks': box, 'packSize': len(types[0][1]), 'types': [{'n': n, 'slots': s} for n, s in types],
               'off': {}, 'est': est, 'weights': {r: POIDS[RAR[r][0]] for r in have if RAR[r][0] in POIDS}, 'alias': {}, 'cards': cards}
    print(k, len(cards), dict(have)); time.sleep(1)
out = {'meta': {'icon': '🍥', 'short': 'Naruto Kayou', 'h1': 'Naruto Kayou — Cartes à collectionner', 'title': 'Booster Sim — Naruto Kayou (cartes à collectionner)',
                'packLabel': 'NARUTO SMRITI', 'back': 'NARUTO', 'backImg': 'images/nk-back.webp', 'charExclude': sorted(SCENES),
                'footer': 'Cartes, images et recettes : kayouofficial.com · Recette Ninja Age, place des MR de Chapter Jin 3 et partage des emplacements « A/B/C » : estimations · Simulateur non officiel de fan, usage personnel · Naruto © Masashi Kishimoto / Shueisha, cartes © KAYOU'},
       'rarities': {r: {'tier': t, 'order': i, **({'foil': f} if f else {}), 'name': n} for i, (r, (t, f, n)) in enumerate(RAR.items(), 1)}, 'sets': sets}
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(sets), 'séries,', sum(len(s['cards']) for s in sets.values()), 'cartes')
