"""Télécharge la liste officielle des cartes Dragon Ball Super Card Game Fusion World (dbs-cardgame.com/fw/en/cardlist, pas de robots.txt) pour gen_fw.py.
La rareté n'apparaît que sur la fiche de chaque carte : on interroge donc la liste par produit ET par rareté (filtre officiel rarity[]).
Usage : python3 fetch_fw.py DOSSIER   -> DOSSIER/categories.json + DOSSIER/<categorie>_<rarete>.html"""
import html, json, os, re, sys, time, urllib.request

D = sys.argv[1] if len(sys.argv) > 1 else 'fw_data'
os.makedirs(D, exist_ok=True)
U = 'https://www.dbs-cardgame.com/fw/en/cardlist/'
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (booster-sim, usage perso)'}), timeout=120).read().decode('utf-8')
first = get(U + '?search=true')
cats = list(dict.fromkeys((v, html.unescape(l).strip()) for v, l in re.findall(r'data-val="(58\d{4})"[^>]*>([^<]*)', first)))
rars = list(dict.fromkeys(re.findall(r'name="rarity\[\]"[^>]*value="([^"]+)"', first)))
json.dump({'cats': cats, 'rarities': rars}, open(os.path.join(D, 'categories.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for v, label in cats:
    if not (v.startswith('5830') or v.startswith('5839')):   # boosters 5830xx + promos 5839xx
        continue
    for r in rars:
        p = os.path.join(D, f'{v}_{r}.html')
        if not os.path.exists(p):
            open(p, 'w', encoding='utf-8').write(get(f'{U}?search=true&category%5B%5D={v}&rarity%5B%5D={r}'))
            time.sleep(1.2)
    print(v, label)
