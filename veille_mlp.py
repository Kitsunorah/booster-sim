#!/usr/bin/env python3
"""Veille et intégration MLP : jeu de cartes (MLP TCG, jeu « mlp ») et cartes à collectionner (MLP Kayou, jeu « kc »).
Sources : data.mlpmerch.com/kayou-cards/ (toutes les séries, une page chacune) et github.com/oleg4016/MLP-DB (textes de jeu, promos).
usage :
  python3 veille_mlp.py                    compare les deux sources au simulateur ; n'écrit rien
  python3 veille_mlp.py --noter            mémorise les séries vues dans mlp_series.json (une fois tout traité)
  python3 veille_mlp.py set BP05 CHEMIN "Nom" "#couleur1" "#couleur2" [recette=BP01]
                                           ajoute ou met à jour un booster TCG ; CHEMIN = celui affiché par la veille (booster-pack/…)
  python3 veille_mlp.py db                 ajoute les promos de MLP-DB (images dans cards/) et complète les cartes sans texte
Une série Kayou : SERIES de fetch_kayou.py, `python3 fetch_kayou.py CLÉ`, recette dans kc_recipes.json, `python3 inject_data.py kc`."""
import collections, copy, html, json, os, re, sys, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); IDX = os.path.join(HERE, 'index.html'); VU = os.path.join(HERE, 'mlp_series.json')
SITE = 'https://data.mlpmerch.com/kayou-cards/'; DB = 'https://raw.githubusercontent.com/oleg4016/MLP-DB/HEAD/public/'
ATTENDUS = ['Thorax', 'Pharynx', 'Screwball', 'Cosmos']   # personnages absents dont dépendent des collections exclusives (themes.json)


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'booster-sim (usage personnel)'}), timeout=60).read()


def lire():
    s = open(IDX, encoding='utf-8').read(); i = s.index('id="donnees">') + 13
    data, end = json.JSONDecoder().raw_decode(s, i)
    return s, i, end, data


def ecrire(s, i, end, data):
    out = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    open(IDX, 'w', encoding='utf-8').write(s[:i] + out + s[end:]); print('index.html mis à jour')


def series_du_site():
    """{chemin: nombre de cartes} lu sur la page d'accueil Kayou du site."""
    s = html.unescape(get(SITE).decode('utf-8'))
    out = {p: int(n) for p, n in re.findall(r"<b><a href='/kayou-cards/subset/([^<>]+?)/'>[^<]*</a></b>(?:<br />|\s)*\((\d+) cards?\)", s)}
    liens = set(re.findall(r"href='/kayou-cards/subset/([^<>]+?)/'", s))
    assert out and liens == set(out), f'la page du site a changé, à relire : {liens ^ set(out)}'
    return out


def cartes_du_site(chemin, code):
    """Page d'une série TCG -> [[id, nom, rareté, image]]. Le site se trompe parfois de code (BP03-GR08 pour une carte imprimée BP04-GR08) :
    l'identifiant est refait à partir du set et de la rareté."""
    s = get(SITE + 'subset/' + urllib.parse.quote(chemin, safe="/!'") + '/').decode('utf-8'); out, corr = [], []
    blocs = s.split("<div class='data-item-long'>")[1:]
    for b in blocs:
        m = re.search(r"<div class='data-bottom'><b><a href='[^']*'>(.*?)</a></b> \(<a href='[^']*'>(.*?)</a>\)", b, re.S)
        c = re.search(r"<span class='data-smallt'>([^<]+)</span>", b)
        img = [h for h in re.findall(r"<a href='(https://blogger\.googleusercontent\.com/img/[^']+/s1600/[^']+)'", b) if not h.endswith('-Back.jpg')]
        assert m and c, 'carte illisible, la page a changé : ' + b[:200]
        nom, rar, c = html.unescape(m[1]).strip(), html.unescape(m[2]).strip(), html.unescape(c[1]).strip()
        if rar.endswith('※'): rar = '※' + rar[:-1]
        cid = c if rar == 'TK' else ('※' if rar[0] == '※' else '') + code + '-' + c.split('-', 1)[1]
        if cid != c: corr.append(f'{c} -> {cid}')
        out.append([cid, nom, rar, img[0].replace('/s1600/', '/s640/') if img else None])
    if corr: print('  codes du site corrigés :', ', '.join(corr))
    dbl = [k for k, n in collections.Counter(r[0] for r in out).items() if n > 1]
    assert not dbl, f'identifiants en double : {dbl}'
    return out


def veille():
    import ast
    src = open(os.path.join(HERE, 'fetch_kayou.py'), encoding='utf-8').read()
    kayou = {v[0]: k for k, v in ast.literal_eval(re.search(r'^SERIES = (\{.*?^\})', src, re.M | re.S)[1]).items()}
    vu = json.load(open(VU, encoding='utf-8')) if os.path.exists(VU) else {}
    site = series_du_site(); data = lire()[3]; neuf = 0
    for p, n in site.items():
        if p not in vu:
            neuf += 1; print(f"NOUVEAU {'booster TCG' if p.startswith('booster-pack/') else 'série'} : {p} ({n} cartes)" + (f' (déjà dans fetch_kayou.py : {kayou[p]})' if p in kayou else ''))
        elif vu[p] != n:
            neuf += 1; print(f'CHANGÉ : {p}, {vu[p]} -> {n} cartes')
    for p in vu.keys() - site.keys(): print('DISPARU du site :', p)
    db = json.loads(get(DB + 'MLP-DB.json')); off = set(json.loads(get(DB + 'sets_config.json'))['officialSets'])
    sim = {r[0]: r for r in data['mlp']['cards']}; pr = [c for c in db if c['deck'] == 'PR' and c['id'] not in sim]
    if pr: neuf += 1; print(f'NOUVEAU : {len(pr)} promos TCG :', ', '.join(f"{c['id']} {c['name']}" for c in pr))
    autres = collections.Counter(c['deck'] for c in db if c['deck'] != 'PR' and c['id'] not in sim)
    if autres: neuf += 1; print('NOUVEAU dans MLP-DB :', ', '.join(f"{d} ({n} cartes{'' if d in off else ', pas encore officiel'})" for d, n in autres.items()))
    txt = [c['id'] for c in db if c['id'] in sim and not sim[c['id']][3] and c['deck'] in off]
    if txt: neuf += 1; print(f'TEXTES disponibles pour {len(txt)} cartes (commande db)')
    noms = [r[1] for r in data['mlp']['cards']] + [c[1] for s in data['kc']['sets'].values() for c in s['cards']]
    la = [a for a in ATTENDUS if any(re.search(rf'\b{a}\b', n) for n in noms)]
    print('Personnages attendus présents :', ', '.join(la) or 'aucun')
    print(f'{len(site)} séries sur le site, {sum(c["deck"] == "PR" for c in db)} promos dans MLP-DB.', 'À TRAITER.' if neuf else 'RIEN DE NOUVEAU.')
    if '--noter' in sys.argv:
        json.dump(site, open(VU, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('séries notées dans mlp_series.json')


def ajoute_set(code, chemin, nom, c1, c2, recette='recette=BP01'):
    s, i, end, data = lire(); D = data['mlp']; base = D['packs'][recette.split('=')[1]]
    rows = cartes_du_site(chemin, code); compte = collections.Counter(r[2] for r in rows); print(code, len(rows), 'cartes sur le site', dict(compte))
    sans = [r[0] for r in rows if not r[3]]
    if sans: print('  SANS IMAGE, écartées :', ', '.join(sans))
    jet = [r[0] for r in rows if r[2] == 'TK']
    if jet: print('  jetons écartés (hors booster) :', ', '.join(jet))
    rows = [r for r in rows if r[3] and r[2] != 'TK']
    raretes = {'ER_base': 'ER', 'ER_alt': '※ER'}; pools = {k: {'explicitIds': [r[0] for r in rows if r[2] == raretes.get(k, k)]} for k in base['pools']}
    hors = {r[2] for r in rows} - {raretes.get(k, k) for k in pools}
    assert not hors, f'raretés absentes de la recette {recette} : {hors}. Adapte la recette avant de continuer.'
    slots = copy.deepcopy(base['slots']); plein = lambda o: any(pools[n]['explicitIds'] for n in o.get('poolUnion') or [o['pool']])
    for n, sl in enumerate(slots):
        if sl['type'] == 'weighted':
            vides = [o for o in sl['options'] if not plein(o)]; sl['options'] = [o for o in sl['options'] if plein(o)]
            if vides: print(f'  slot {n + 1} : options sans carte retirées', vides)
        assert sl['options'] if sl['type'] == 'weighted' else plein(sl), f'slot {n + 1} vide : la recette ne convient pas à ce set'
    old = {r[0]: r for r in D['cards']}; new = []
    for cid, name, rar, img in rows:
        o = old.get(cid)
        new.append(o[:1] + [o[1], rar] + o[3:10] + [img if o[10] else None] if o and o[3] else [cid, name, rar, '', None, None, '', '', None, code, img])
    garde = [r for r in D['cards'] if r[9] != code]; D['cards'] = garde + new
    if code not in D['decks']: D['decks'] = sorted(D['decks'] + [code])
    art = f'packs/{code}-a2.webp'; ok = os.path.exists(os.path.join(HERE, art))
    p = dict(D['packs'].get(code) or {}, setCode=code, name=nom, artUrl=art if ok else None, cardBackUrl=base['cardBackUrl'], cardCount=base['cardCount'],
             pools=pools, slots=slots, assumed=True, colors=[c1, c2])
    p.pop('note', None); D['packs'][code] = p
    if not ok: print(f'  PAS DE SACHET : crée {art} (511 x 1010) puis relance cette commande')
    print(f'  {code} : {len(new)} cartes, recette supposée ({recette})'); ecrire(s, i, end, data)


def complete_db():
    s, i, end, data = lire(); D = data['mlp']; sim = {r[0]: r for r in D['cards']}; n = t = 0
    off = set(json.loads(get(DB + 'sets_config.json'))['officialSets'])
    for c in json.loads(get(DB + 'MLP-DB.json')):
        cid = c['id']; r = sim.get(cid)
        jeu = [c['type'], c.get('cost'), c.get('power'), (c.get('ability') or '').strip(), ' · '.join(c.get('subtype') or []), 1 if c['type'] == 'Story' else 0]
        if r is None and c['deck'] == 'PR':
            f = os.path.join(HERE, 'cards', cid.replace('※', 'a_') + '.webp')
            if not os.path.exists(f): open(f, 'wb').write(get(DB + 'cards/' + urllib.parse.quote(cid) + '.webp'))
            D['cards'].append([cid, c['name'], c['rarity'], *jeu, 'PR', None]); n += 1; print('promo', cid, c['name'])
        elif r is not None and not r[3] and c['deck'] in off: r[3:9] = jeu; t += 1      # l'image du site est gardée
    print(n, 'promos ajoutées,', t, 'cartes complétées')
    if n or t: ecrire(s, i, end, data)


a = sys.argv[1:]
if a[:1] == ['set'] and len(a) in (6, 7): ajoute_set(*a[1:])
elif a == ['db']: complete_db()
elif not a or a == ['--noter']: veille()
else: sys.exit(__doc__)
