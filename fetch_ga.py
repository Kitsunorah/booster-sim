"""Télécharge toutes les cartes de Grand Archive depuis l'API officielle api.gatcg.com (sans clé ; robots.txt sans restriction) pour gen_ga.py.
Usage : python3 fetch_ga.py FICHIER.json   (~56 requêtes de 50 cartes)"""
import json, sys, time, urllib.parse, urllib.request

get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (booster-sim, usage perso)'}), timeout=60))
out, pg = [], 1
while True:
    d = get('https://api.gatcg.com/cards/search?' + urllib.parse.urlencode({'page_size': 50, 'page': pg}))
    out += d['data']
    if not d['has_more']: break
    pg += 1
    time.sleep(.3)
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else 'ga_all.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(out), 'cartes')
