"""Met à jour games/ff_promos.json depuis fftcg.fr (liste des promos FFTCG, robots.txt : tout autorisé).
Garde les entrées existantes, ajoute les nouvelles. Une promo dont l'image est identique à une promo déjà gardée
(comparaison visuelle sur la miniature) va dans 'dup'. Prestige (★) : promos « A- » (anniversaire) et noms marqués
Noir / World / Championship / Anniversary dans la liste tradingcarddex (CSV, optionnel).
Usage : python3 gen_ff_promos.py [FFTCG-FF-Promo-Cards.csv]"""
import json,re,io,os,sys,csv,html,time,urllib.request
from PIL import Image
F='games/ff_promos.json';SITE='https://www.fftcg.fr';UA={'User-Agent':'Mozilla/5.0 (booster-sim personal)'}
def get(u):time.sleep(.3);return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
def ahash(u):
    try:im=Image.open(io.BytesIO(get(u))).convert('L').resize((16,22))
    except Exception:return None
    px=list(im.tobytes());m=sum(px)/len(px);return ''.join('1' if p>m else '0' for p in px)
close=lambda a,b:a and b and sum(x!=y for x,y in zip(a,b))<=10
STAR=re.compile(r'Noir|World|Championship|Anniversary',re.I);star=set()
if len(sys.argv)>1:
    for r in csv.DictReader(open(sys.argv[1],encoding='utf-8')):
        m=re.match(r'PR-+0*(\d+)',(r.get('Number') or '').strip())
        if m and STAR.search(r['Name']):star.add(int(m.group(1)))
D=json.load(open(F,encoding='utf-8')) if os.path.exists(F) else {'source':'fftcg.fr/card/search?set[]=promo','cards':[],'dup':{},'h':{}}
have={r[0] for r in D['cards']}|set(D['dup'])
t=get(SITE+'/card/search?set%5B%5D=promo').decode('utf-8','replace')
items=re.findall(r'<div class="item-card-header">\s*<span>(.*?)</span>\s*<span>\[([^\]]+)\]\s*</span>.*?data-src="([^"]+)".*?<span class="item-card-zoom"><a href="([^"]+)"',t,re.S)
added=dup=0
for name,code,thumb,full in items:
    code=code.strip();pid=code if code.startswith('PR') else 'PR-'+code
    if pid in have:continue
    h=ahash(thumb);twin=next((k for k,v in D['h'].items() if close(h,v)),None)
    if twin:D['dup'][pid]=twin;dup+=1;continue
    m=re.match(r'PR-0*(\d+)',code);st=code.startswith('A-') or (m and int(m.group(1)) in star)
    D['cards'].append([pid,html.unescape(name).strip(),'Promo ★' if st else 'Promo',SITE+full,'','']);D['h'][pid]=h;added+=1
json.dump(D,open(F,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(f'{added} nouvelle(s) promo(s) FFTCG, {dup} doublon(s) d\'image, {len(D["cards"])} au total')
