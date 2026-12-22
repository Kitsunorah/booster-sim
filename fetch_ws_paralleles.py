"""Relève la liste officielle des cartes Weiss Schwarz EN (en.ws-tcg.com), avec leurs versions parallèles (SP, SSP, SEC, SR, RRR…).
usage : python3 fetch_ws_paralleles.py DOSSIER [ID_EXTENSION ...]
  Sans identifiant : toutes les extensions du site, sauf Trial Decks et promos. Une extension = DOSSIER/<id>.json, jamais relue si le fichier existe.
  Seules les données sont enregistrées (pas les images). Une requête à la fois, avec une pause."""
import html,json,os,re,sys,time,urllib.parse,urllib.request
BASE='https://en.ws-tcg.com/cardlist/';PAUSE=.4
out=sys.argv[1];os.makedirs(out,exist_ok=True)
def get(path):
    for n in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE+path,headers={'User-Agent':'Mozilla/5.0'}),timeout=40) as r:s=r.read().decode('utf-8','replace')
            time.sleep(PAUSE);return s
        except Exception as e:err=e;time.sleep(3*2**n)
    raise err
def rows(s):
    L=[]
    for li in s.split('<p class="number">')[1:]:
        code=html.unescape(li[:li.index('</p>')]).strip()
        g=lambda rx:(re.search(rx,li,re.S) or [None,''])[1]
        L.append([code,html.unescape(re.sub('<[^>]+>','',g(r'<p class="ttl[^>]*>(.*?)</p>'))).strip(),html.unescape(g(r'<dt>Rarity</dt>\s*<dd>(.*?)</dd>')).strip(),None,g(r'partimages/(yellow|green|red|blue|purple)\.gif')[:1].upper()])
    im=re.findall(r'<div class="image"><img src="([^"]*)"',s)
    assert len(im)==len(L),(len(im),len(L))
    for r,i in zip(L,im):r[3]=urllib.parse.urljoin(BASE,html.unescape(i))
    return L
home=get('')
exp=dict(re.findall(r'<option class="side[^"]*" value="(\d+)">([^<]+)</option>',home[home.index('id="expansion_select"'):]))
new=re.findall(r'searchresults/\?expansion=(\d+)"',home)
for i in new:exp.setdefault(i,'')
ids=sys.argv[2:] or [i for i,n in exp.items() if not re.search(r'trial deck|\[TD\]|promo|\[PR\]',n,re.I)]
print(len(ids),'extensions',flush=True)
for i in sorted(ids,key=int,reverse=True):
    f=os.path.join(out,i+'.json')
    if os.path.exists(f):continue
    s=get(f'searchresults/?expansion={i}&view=text&sort=no')
    n=int((re.search(r'Search Results<span>([\d,]+)</span>',s) or [0,'0'])[1].replace(',',''));m=int((re.search(r'var max_page = (\d+)',s) or [0,'1'])[1])
    L=rows(s)
    for p in range(2,m+1):L+=rows(get(f'cardsearch_ex?expansion={i}&view=text&sort=no&page={p}'))
    if len({r[0] for r in L})!=n:print('  ATTENTION',i,n,'annoncées,',len(L),'lues',flush=True)
    json.dump({'id':i,'n':html.unescape(exp.get(i,'')),'total':n,'cards':L},open(f,'w',encoding='utf-8'),ensure_ascii=False)
    print(i,html.unescape(exp.get(i,'')),n,flush=True)
print('fini',flush=True)
