"""Télécharge la liste officielle des cartes Digimon Card Game (world.digimoncard.com/cards, pas de robots.txt) pour gen_dg.py.
Usage : python3 fetch_dg.py DOSSIER   -> DOSSIER/categories.json + DOSSIER/<id>.html (boosters 5220xx + promos 5229xx)"""
import html, json, os, re, sys, time, urllib.request

D = sys.argv[1] if len(sys.argv) > 1 else 'dg_data'
os.makedirs(D, exist_ok=True)
U = 'https://world.digimoncard.com/cards/'
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (booster-sim, usage perso)'}), timeout=120).read().decode('utf-8')
first = get(U)
cats = []
for v, label in re.findall(r'<option value="(\d+)"[^>]*>([^<]+)', first):
    if (v.startswith('5220') or v.startswith('5229')) and v not in [c[0] for c in cats]:
        cats.append((v, html.unescape(label).strip()))
json.dump(cats, open(os.path.join(D, 'categories.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for v, label in cats:
    p = os.path.join(D, v + '.html')
    if not os.path.exists(p):
        open(p, 'w', encoding='utf-8').write(get(f'{U}?search=true&category={v}'))
        time.sleep(1.5)
    print(v, label)
