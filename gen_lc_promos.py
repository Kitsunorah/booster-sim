"""Met à jour games/lc_promos.json depuis Lorcast (veille Lorcana).
Prend tous les sets Lorcast dont le code n'est pas un numéro (sets promo), sauf EXCLUDE.
Garde les entrées existantes ; ajoute seulement les nouvelles. Prestige (★) : sets PRESTIGE ou rareté Enchanted.
Usage : python3 gen_lc_promos.py"""
import json,time,urllib.request
F='games/lc_promos.json';API='https://api.lorcast.com/v0'
EXCLUDE={'Q3','Coconut'};PRESTIGE={'cp','C2','D23','CC1','DIS'}
def get(u):time.sleep(.2);return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'booster-sim'}),timeout=60).read())
D=json.load(open(F,encoding='utf-8'));have={r[0] for r in D['cards']}
S=get(API+'/sets');S=S.get('results',S);added=0
for s in S:
    code=s['code']
    if code.isdigit() or code in EXCLUDE:continue
    for x in get(f"{API}/sets/{s['id']}/cards"):
        pid=f"PR-{code}-{x['collector_number']}"
        img=((x.get('image_uris') or {}).get('digital') or {}).get('normal')
        if pid in have or not img:continue
        nm=x['name']+(' - '+x['version'] if x.get('version') else '')
        star=code in PRESTIGE or x.get('rarity')=='Enchanted'
        D['cards'].append([pid,nm,'Promo ★' if star else 'Promo',img,(x.get('ink') or ''),s['name']]);have.add(pid);added+=1
json.dump(D,open(F,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(f'{added} nouvelle(s) promo(s) Lorcana')
