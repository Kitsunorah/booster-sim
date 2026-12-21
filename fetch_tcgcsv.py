"""Télécharge le catalogue TCGplayer d'un jeu depuis tcgcsv.com (copie publique quotidienne ; robots.txt : tout autorisé ; User-Agent obligatoire).
Usage : python3 fetch_tcgcsv.py CATEGORIE DOSSIER [REGEX_ABREVIATION]   -> DOSSIER/groups.json + DOSSIER/<groupId>.json (produits : cartes ET produits scellés)
Catégories : 16 Cardfight!! Vanguard, 72 Battle Spirits Saga, 73 Shadowverse Evolve, 74 Grand Archive, 80 Fusion World, 81 Union Arena, 86 Gundam."""
import json, os, re, sys, time, urllib.request

cat, D = sys.argv[1], sys.argv[2]
os.makedirs(D, exist_ok=True)
get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'booster-sim/1.0 (usage perso)'}), timeout=60))
groups = get(f'https://tcgcsv.com/tcgplayer/{cat}/groups')['results']
json.dump(groups, open(os.path.join(D, 'groups.json'), 'w', encoding='utf-8'), ensure_ascii=False)
flt = re.compile(sys.argv[3]) if len(sys.argv) > 3 else None
for g in groups:
    if flt and not flt.search(g.get('abbreviation') or g['name']):
        continue
    p = os.path.join(D, f"{g['groupId']}.json")
    json.dump(get(f"https://tcgcsv.com/tcgplayer/{cat}/{g['groupId']}/products")['results'], open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    time.sleep(.2)
print(len(groups), 'groupes')
