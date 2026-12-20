"""Télécharge les données Star Wars Unlimited de l'API swu-db (api.swu-db.com, sans clé) pour gen_swu.py.
Usage : python3 fetch_swu.py DOSSIER   -> DOSSIER/sets.json + DOSSIER/<SET>.json (un fichier par set, promos comprises)"""
import json, os, sys, time, urllib.request

D = sys.argv[1] if len(sys.argv) > 1 else 'swu_data'
os.makedirs(D, exist_ok=True)
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'booster-sim (usage perso)'}), timeout=60).read()
sets = json.loads(get('https://api.swu-db.com/sets'))
open(os.path.join(D, 'sets.json'), 'wb').write(json.dumps(sets).encode())
for s in sets:
    k = s['setId']
    open(os.path.join(D, k + '.json'), 'wb').write(get(f'https://api.swu-db.com/cards/{k}'))
    print(k, s['numberCards'])
    time.sleep(0.3)
