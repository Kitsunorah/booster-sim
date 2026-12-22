"""Veille Weiss Schwarz sur la liste officielle EN (en.ws-tcg.com/cardlist) : signale les extensions qu'on ne connaît pas encore.
usage : python3 veille_ws.py            affiche les nouvelles extensions (rien d'autre : pas de nouveauté)
        python3 veille_ws.py --noter    les ajoute à ws_extensions.json, une fois traitées
Les Trial Decks et promos sont affichés à part : ce ne sont pas des boosters. Deux requêtes au plus par nouveauté."""
import html,json,os,re,sys,time,urllib.request
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'ws_extensions.json')
def get(p):
    for n in range(4):
        try:return urllib.request.urlopen(urllib.request.Request('https://en.ws-tcg.com/cardlist/'+p,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read().decode('utf-8','replace')
        except Exception as e:err=e;time.sleep(2*2**n)
    raise err
h=get('');exp=dict(re.findall(r'<option class="side[^"]*" value="(\d+)">([^<]+)</option>',h[h.index('id="expansion_select"'):]))
for i in re.findall(r'searchresults/\?expansion=(\d+)"',h):exp.setdefault(i,'')          # nouveautés en avant, parfois absentes du menu
assert len(exp)>200,'liste officielle illisible (page changée ?)'
known=json.load(open(F,encoding='utf-8')) if os.path.exists(F) else {}
new=[i for i in exp if i not in known]
for i in sorted(new,key=int):
    n=html.unescape(exp[i])
    if '--noter' not in sys.argv:
        s=get(f'searchresults/?expansion={i}&view=text&sort=no');time.sleep(.4)
        c=[html.unescape(x).strip() for x in re.findall(r'<p class="number">([^<]+)',s)];t=(re.search(r'Search Results<span>([\d,]+)',s) or [0,'0'])[1]
        print('PAS UN BOOSTER' if re.search(r'\[TD\]|deck|promo|PR card',n,re.I) else 'NOUVEAU',i,n or '(sans nom)',t,'cartes',c[:1])
    known[i]=n
if '--noter' in sys.argv:
    json.dump(dict(sorted(known.items(),key=lambda x:int(x[0]))),open(F,'w',encoding='utf-8'),ensure_ascii=False,indent=0);print(len(known),'extensions connues')
elif not new:print('rien de nouveau')
