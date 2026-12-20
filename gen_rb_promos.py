"""Met à jour games/rb_promos.json depuis riftbound.org/cards/prm-promo-cards (veille Riftbound).
Garde les entrées existantes ; ajoute seulement les nouvelles promos. Une nouvelle image identique
à une promo déjà gardée (comparaison visuelle) est notée dans 'dup' au lieu d'être ajoutée.
Usage : python3 gen_rb_promos.py   -> affiche le nombre de nouvelles promos."""
import json,re,io,sys,urllib.request
from PIL import Image
F='games/rb_promos.json';UA={'User-Agent':'Mozilla/5.0 (booster-sim personal)'}
STAR=re.compile(r'Metal|Judge|Champion|Top 8|Regional Championship|T1 |Worlds Bundle',re.I)
def get(u):return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
def ahash(u):
    try:im=Image.open(io.BytesIO(get(u))).convert('L').resize((16,22))
    except Exception:return None
    px=list(im.tobytes());m=sum(px)/len(px);return ''.join('1' if p>m else '0' for p in px)
def close(a,b):return a and b and sum(x!=y for x,y in zip(a,b))<=12
D=json.load(open(F,encoding='utf-8'));have={r[0] for r in D['cards']}|set(D.get('dup',{}))
html=get('https://riftbound.org/cards/prm-promo-cards').decode('utf-8','replace')
items=re.findall(r'"ListItem","position":\d+,"name":"((?:[^"\\]|\\.)*)","url":"https://riftbound\.org/cards/prm-promo-cards/([^/"]+)/',html)
new=[(json.loads('"'+n+'"'),s) for n,s in items if 'prm-'+s not in have]
if not new:print('0 nouvelle promo');sys.exit(0)
hashes={r[0]:ahash(r[3]) for r in D['cards']}
added=0
for name,slug in new:
    m=re.match(r'(.*?)(?: \(([^()]*)\))?$',name);nm,ev=m.group(1),m.group(2) or 'Promo'
    nm=nm.replace(', ',' - ',1);pid='prm-'+slug;img=f'https://riftbound.org/storage/cards/prm/{slug}.webp'
    h=ahash(img);twin=next((k for k,v in hashes.items() if close(h,v)),None)
    if twin:D.setdefault('dup',{})[pid]=twin;continue
    D['cards'].append([pid,nm,'Promo ★' if STAR.search(ev) else 'Promo',img,ev,'Promo']);hashes[pid]=h;added+=1
json.dump(D,open(F,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(f'{added} nouvelle(s) promo(s), {len(new)-added} doublon(s) d\'image')
