"""Génère pk.json (JCC Pokémon, bloc Épée et Bouclier, 17 extensions) pour l'appli jumelle.
Usage : python3 gen_pk.py DOSSIER_TCGDEX DOSSIER_POKEMONTCG DOSSIER_TCGCSV [en]
  DOSSIER_TCGDEX     copie de github.com/tcgdex/cards-database (noms français, numéros, liste des cartes)
  DOSSIER_POKEMONTCG copie de github.com/PokemonTCG/pokemon-tcg-data (raretés détaillées)
  DOSSIER_TCGCSV     fetch_tcgcsv.py 3 DOSSIER (repérage des illustrations alternatives ; images anglaises avec l'option en)
Images : assets.tcgdex.net en français, vérifiées le 2026-12-26 (3 337 cartes sur 3 363 ; Collection Classique et Mew doré de Célébrations en anglais) (option en : tcgplayer-cdn.tcgplayer.com, pour essayer l'appli sans TCGdex).

Booster international : 10 cartes = 5 C + 3 U + 1 reverse + 1 rare ou mieux ; l'énergie de base ou le marqueur VSTAR en plus n'est pas simulé.
Célébrations : 4 cartes, toutes brillantes. EB3.5 et EB4.5 : les énergies reverse (1 booster sur 13 et sur 18) sont comptées avec les communes reverse.
TAUX : The Pokémon Company n'en publie aucun. RARE et REV = nombre de boosters pour une carte, relevé sur cardcodex.com le 2026-12-26 (taille des
échantillons non précisée), recoupé avec elitefourum.com (4 628 boosters pour EB1) et digitaltq.com (370 à 1 000 boosters par extension).
Chaque emplacement fait 100 % à ±2,5 % près dans la source, puis il est ramené à 100 %.
SUPPOSÉ : à rareté égale, toutes les cartes ont la même chance (alternatives comprises) ; répartition des 4 cartes de Célébrations."""
import collections, glob, json, os, re, sys

T, P, C = sys.argv[1:4]; EN = 'en' in sys.argv[4:]
B = os.path.join(T, 'data', 'Sword & Shield')
# clé : (dossier TCGdex, sous-ensemble, fichiers pokemon-tcg-data, groupes TCGplayer, nom court, boosters par display (0 = pas de display), couleurs)
SETS = {
 'EB01': ('Sword & Shield', None, ['swsh1'], [2585], 36, ['#2f7fd0', '#a5203a']),
 'EB02': ('Rebel Clash', None, ['swsh2'], [2626], 36, ['#d9632b', '#2b2f5e']),
 'EB03': ('Darkness Ablaze', None, ['swsh3'], [2675], 36, ['#b3202b', '#1b1020']),
 'EB3.5': ("Champion's Path", None, ['swsh35'], [2685], 0, ['#c9a13a', '#5a1330']),
 'EB04': ('Vivid Voltage', None, ['swsh4'], [2701], 36, ['#f0c020', '#2a4fa0']),
 'EB4.5': ('Shining Fates', 'Shining Fates Shiny Vault', ['swsh45', 'swsh45sv'], [2754, 2781], 0, ['#e8a8d0', '#3a2a7a']),
 'EB05': ('Battle Styles', None, ['swsh5'], [2765], 36, ['#c23a2a', '#2a5fb0']),
 'EB06': ('Chilling Reign', None, ['swsh6'], [2807], 36, ['#7fc8f0', '#2a3a7a']),
 'EB07': ('Evolving Skies', None, ['swsh7'], [2848], 36, ['#5fb8e8', '#2a6a4a']),
 'CEL': ('Celebrations', 'Celebrations Classic Collection', ['cel25', 'cel25c'], [2867], 0, ['#e0b840', '#23232b']),
 'EB08': ('Fusion Strike', None, ['swsh8'], [2906], 36, ['#e0509a', '#3a1a5a']),
 'EB09': ('Brilliant Stars', 'Brilliant Stars Trainer Gallery', ['swsh9', 'swsh9tg'], [2948, 3020], 36, ['#f0c848', '#7a2a1a']),
 'EB10': ('Astral Radiance', 'Astral Radiance Trainer Gallery', ['swsh10', 'swsh10tg'], [3040, 3068], 36, ['#6a7ae0', '#d08ab0']),
 'PGO': ('Pokémon GO', None, ['pgo'], [3064], 0, ['#2a9ad8', '#e8b030']),
 'EB11': ('Lost Origin', 'Lost Origin Trainer Gallery', ['swsh11', 'swsh11tg'], [3118, 3172], 36, ['#8a5ad0', '#1a1030']),
 'EB12': ('Silver Tempest', 'Silver Tempest Trainer Gallery', ['swsh12', 'swsh12tg'], [3170, 17674], 36, ['#b8c4d8', '#2a3a6a']),
 'EB12.5': ('Crown Zenith', 'Crown Zenith Galarian Gallery', ['swsh12pt5', 'swsh12pt5gg'], [17688, 17689], 0, ['#d8b050', '#3a2060']),
}
r = lambda s: {k: 1 / float(v) for k, v in (x.split('=') for x in s.split())}
# emplacement « rare ou mieux »
RARE = {k: r(v) for k, v in {
 'EB01': 'R=1.7 H=5.5 V=7 VMAX=45.5 UR=26.7 RR=81.3 SR=109.9', 'EB02': 'R=1.7 H=5.7 V=7.9 VMAX=29.4 UR=26.6 RR=66.7 SR=105.3',
 'EB03': 'R=1.7 H=5.9 V=7.9 VMAX=26 UR=26 RR=84 SR=114.9', 'EB3.5': 'H=1.4 V=6.4 VMAX=28.2 UR=18.6 RR=63.7 SR=75.8',
 'EB04': 'R=1.8 H=4.6 V=7.9 VMAX=23.3 UR=25.2 RR=78.7 SR=90.1', 'EB4.5': 'R=1.6 H=5.6 V=9.2 VMAX=18.4 UR=30.8 RR=84',
 'EB05': 'R=1.6 H=5.6 V=12.4 VMAX=24.8 UR=27.4 RR=93.6 SR=117', 'EB06': 'R=1.6 H=5.6 V=12.7 VMAX=23.7 UR=25 RR=96.2 SR=100',
 'EB07': 'R=1.7 H=5.5 V=9.5 VMAX=17.9 UR=25.8 RR=87.7 SR=109.9', 'EB08': 'R=1.6 H=5.6 V=11.1 VMAX=26.5 UR=26 RR=91.9 SR=120',
 'EB09': 'R=1.7 H=5.7 V=7 VSTAR=43 VMAX=96 UR=24.3 RR=68 SR=117', 'EB10': 'R=1.7 H=5.7 V=7.8 VSTAR=37.1 VMAX=129.7 UR=25.3 RR=78.1 SR=131.6',
 'PGO': 'H=1.4 V=6 VSTAR=40 VMAX=53 UR=19.4 RR=38.7 SR=63', 'EB11': 'R=1.7 H=5.6 V=8.6 VSTAR=26.4 VMAX=158.4 UR=25.6 RR=78.1 SR=131.6',
 'EB12': 'R=1.6 H=5.6 V=8.7 VSTAR=31.4 VMAX=188.2 UR=27 RR=79.4 SR=106.4', 'EB12.5': 'R=1.6 H=5.6 V=8.1 VSTAR=30.7 VMAX=49.1 UR=35.1 SR=133.3',
 'CEL': 'CC=2.5 V=2.8 VMAX=13 UR=25 SR=150'}.items()}
# emplacement « reverse » : reverse d'une C, U, R ou H, ou carte de galerie, Radieux, Magnifique, chromatique
REV = {k: r(v) for k, v in {
 'EB01': 'C=2.8 U=2.9 R=5.2 H=9.7', 'EB02': 'C=3 U=3 R=4.7 H=8.4', 'EB03': 'C=2.9 U=3.1 R=4.6 H=8.6', 'EB3.5': 'C=2.37 U=2.4 H=5.9',
 'EB04': 'C=3.4 U=3.3 R=4.6 H=7.9 MAG=17.5', 'EB4.5': 'C=3.67 U=6.3 R=10.2 H=11.7 MAG=17.4 CH=4.4 CHV=19.8 CHVMAX=25.5 CHS=109.9',
 'EB05': 'C=3 U=2.7 R=6.2 H=7.7', 'EB06': 'C=3.2 U=3 R=5.9 H=5.7', 'EB07': 'C=3.1 U=2.6 R=6.9 H=6.6', 'EB08': 'C=2.4 U=2.6 R=6.8 H=16.7',
 'EB09': 'C=3.4 U=3.1 R=5.5 H=14.2 G=11.4 GV=81.4 GVMAX=97.6 GUR=97.6 GS=109.1', 'EB10': 'C=3.9 U=3.3 R=7.4 H=7.8 RAD=20.1 G=11.4 GV=56.6 GVMAX=254.9 GUR=101.9 GS=128.6',
 'PGO': 'C=2.8 U=3.1 H=3.9 RAD=17', 'EB11': 'C=3.7 U=3.6 R=6.4 H=8.2 RAD=20 G=11.7 GV=82.5 GVMAX=144.3 GUR=96.2 GS=109.1',
 'EB12': 'C=3.3 U=3.1 R=8.3 H=12.5 RAD=19.6 G=12 GV=74.1 GVMAX=129.7 GUR=86.4 GS=109.1',
 'EB12.5': 'C=4.5 U=6.5 R=8.5 H=9.4 RAD=22 G=4.5 GV=29.6 GVMAX=88.9 GVSTAR=26.7 GUR=26.7 GS=125'}.items()}
CLASSIQUE = [250319, 250320, 250321, 250322, 250294, 250323, 250324, 250325, 250326, 250327, 250328, 250329, 250330, 250331, 250332, 250333, 250334, 250335, 250336, 250337, 250338, 250339, 250340, 250341, 250342]   # TCGplayer, CC001 à CC025
RAR = {'C': ('c', '', 'Commune'), 'U': ('u', '', 'Peu commune'), 'R': ('r', '', 'Rare'), 'H': ('r', 'shimmer', 'Rare holo'), 'V': ('rr', 'silver', 'Pokémon-V'),
       'VMAX': ('rr', 'gold', 'Pokémon-VMAX'), 'VSTAR': ('rr', 'gold', 'Pokémon-VSTAR'), 'MAG': ('rr', 'rainbow', 'Magnifique'), 'RAD': ('rr', 'emerald', 'Radieux'),
       'G': ('rr', 'shimmer', 'Galerie'), 'GV': ('rr', 'silver', 'Galerie V'), 'GVMAX': ('rr', 'gold', 'Galerie VMAX'), 'GVSTAR': ('rr', 'gold', 'Galerie VSTAR'),
       'CH': ('rr', 'starlight', 'Chromatique'), 'CHV': ('rr', 'starlight', 'Chromatique V'), 'CHVMAX': ('rr', 'starlight', 'Chromatique VMAX'),
       'CC': ('rr', 'gold', 'Collection Classique'), 'UR': ('rr', 'sapphire', 'Pleine illustration'), 'GUR': ('rr', 'sapphire', 'Galerie pleine illustration'),
       'ALT': ('top', 'rainbow', 'Alternative'), 'RR': ('top', 'rainbow', 'Arc-en-ciel'), 'SR': ('top', 'gold', 'Secrète dorée'), 'GS': ('top', 'gold', 'Galerie dorée'),
       'CHS': ('top', 'gold', 'Chromatique dorée'), 'ALTS': ('top', 'starlight', 'Alternative secrète')}
BASE = {'Common': 'C', 'Uncommon': 'U', 'Rare': 'R', 'Rare Holo': 'H', 'Rare Holo V': 'V', 'Rare Holo VMAX': 'VMAX', 'Rare Holo VSTAR': 'VSTAR', 'Rare Ultra': 'UR',
        'Rare Rainbow': 'RR', 'Rare Secret': 'SR', 'Amazing Rare': 'MAG', 'Radiant Rare': 'RAD', 'Classic Collection': 'CC'}
GAL = {'Trainer Gallery Rare Holo': 'G', 'Rare Holo V': 'GV', 'Rare Holo VMAX': 'GVMAX', 'Rare Holo VSTAR': 'GVSTAR', 'Rare Ultra': 'GUR', 'Rare Secret': 'GS'}
CHR = {'Rare Shiny': 'CH', 'Rare Holo V': 'CHV', 'Rare Holo VMAX': 'CHVMAX', 'Rare Secret': 'CHS'}
lire = lambda p: open(p, encoding='utf-8').read()
def txt(s, k):
    m = re.search(r'\b' + k + r""": (?:"((?:[^"\\]|\\.)*)"|'((?:[^'\\]|\\.)*)'|`([^`]*)`)""", s)
    return next((re.sub(r'\\(.)', r'\1', x) for x in m.groups() if x), None) if m else None


tri = lambda n: [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', n)]
sets, bilan = {}, []
for k, (dos, sous, pt, tcg, disp, col) in SETS.items():
    detail, prod, rows, sans = {}, {}, [], []
    for f in pt:
        for i, c in enumerate(json.load(open(os.path.join(P, 'cards/en', f + '.json'), encoding='utf-8')), 1):
            detail[(pt.index(f), f'CC{i:03d}' if f == 'cel25c' else c['number'])] = c
    for g in tcg:
        p = os.path.join(C, f'{g}.json')
        for q in json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []:
            n = next((e['value'] for e in q.get('extendedData', []) if e['name'] == 'Number'), '').split('/')[0].lstrip('0')
            if n: prod.setdefault(n, q)
    noms = {}
    for j, d in enumerate([dos] + ([sous] if sous else [])):
        s = lire(os.path.join(B, d + '.ts')); sid = txt(s, 'id'); noms[j] = txt(s, 'fr')
        if j == 0: sid0 = sid                                           # les images des galeries et du Coffre Étincelant sont rangées sous l'extension principale
        for f in sorted(glob.glob(os.path.join(glob.escape(os.path.join(B, d)), '*.ts')), key=lambda f: tri(os.path.basename(f))):
            num = os.path.basename(f)[:-3]; bloc = re.search(r'\n\tname: \{(.*?)\n\t\}', lire(f), re.S)[1]
            c = detail.get((j, num)) or detail.get((j, num.lstrip('0')))
            assert c, (k, num)
            t = BASE.get(c.get('rarity')) if j == 0 or k == 'CEL' else (CHR if k == 'EB4.5' else GAL).get(c.get('rarity'))
            if k == 'CEL' and j == 0: t = {'R': 'H'}.get(t, t); t = 'SR' if num == '25' else t      # tout le booster est brillant ; 25 = Mew doré
            assert t in RAR, (k, num, c.get('rarity'))
            q = prod.get(num.lstrip('0'))
            if j == 0 and q and 'lternat' in q['name']: t = 'ALT' if t == 'UR' else 'ALTS'
            if k == 'CEL' and (j or num == '25'):                       # TCGdex n'a aucune image de ces 26 cartes : images anglaises
                img = f'https://tcgplayer-cdn.tcgplayer.com/product/{CLASSIQUE[int(num[2:]) - 1] if j else 250295}_in_1000x1000.jpg'
            elif EN: img = q['imageUrl'].replace('_200w', '_in_1000x1000') if q else c['images']['large']
            else: img = f'https://assets.tcgdex.net/fr/swsh/{sid0}/{num}/high.webp'
            fr = txt(bloc, 'fr')
            if not fr: sans.append(num)
            rows.append([f'{k}-{num}', fr or txt(bloc, 'en'), t, img])
    cnt = collections.Counter(x[2] for x in rows)
    if k == 'CEL':
        s4 = dict(RARE[k]); s4['H'] = 1 - sum(s4.values()); slots, w = [['H']] * 3 + [list(s4)], [None] * 3 + [s4]; rev = None
    else:
        ra, rv = dict(RARE[k]), dict(REV[k])
        for a, base in (('ALT', ['UR']), ('ALTS', ['RR', 'SR'])):         # les alternatives sont comptées dans la rareté d'origine : part proportionnelle au nombre de cartes
            if cnt[a]:
                tot = sum(ra.get(b, 0) for b in base); n = cnt[a] + sum(cnt[b] for b in base); ra[a] = tot * cnt[a] / n
                for b in base:
                    if b in ra: ra[b] *= 1 - cnt[a] / n
        for o in (ra, rv):
            for x in list(o): assert cnt[x], (k, x, 'aucune carte')
            tot = sum(o.values()); assert abs(tot - 1) < .035, (k, tot)
            for x in o: o[x] /= tot
        slots, w = [['C']] * 5 + [['U']] * 3 + [list(rv), list(ra)], [None] * 8 + [rv, ra]; rev = 8
    n = disp or 36
    typ = {'n': n, 'slots': slots, 'w': [x and {a: round(b, 7) for a, b in x.items()} for x in w]}
    if rev is not None: typ['rev'] = rev
    assert set(cnt) == {x for s in slots for x in s}, (k, set(cnt) ^ {x for s in slots for x in s})
    sets[k] = {'name': noms[0] + f' ({k})', 'short': noms[0], 'colors': col, 'boxPacks': n, 'packSize': len(slots), 'types': [typ], 'off': {}, 'est': 1, 'weights': {}, 'alias': {}, 'cards': rows}
    print(f'{k:7}{noms[0]:24}{len(rows):4} cartes, sans nom français : {len(sans)}', dict(cnt))
out = {'meta': {'icon': '⚡', 'short': 'Pokémon', 'h1': 'JCC Pokémon — Booster Sim', 'title': 'Booster Sim — Pokémon', 'packLabel': 'JCC POKÉMON', 'back': 'POKÉMON', 'charExclude': [],
                'footer': 'Cartes : TCGdex et pokemon-tcg-data · Taux NON publiés : relevés de la communauté (cardcodex.com) · Pokémon © Nintendo, Creatures, GAME FREAK · Simulateur non officiel de fan, usage personnel'},
       'rarities': {a: {'tier': t, 'order': i, **({'foil': f} if f else {}), 'name': n} for i, (a, (t, f, n)) in enumerate(RAR.items(), 1)}, 'sets': sets}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pk.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(sets), 'extensions,', sum(len(s['cards']) for s in sets.values()), 'cartes')
