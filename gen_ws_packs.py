"""Sachets Weiss Schwarz improvisés (gen_pack.py : boîte officielle + 3 cartes du set) pour les sets donnés.
Cherche la page produit sur en.ws-tcg.com (API de recherche WordPress), prend la photo de la boîte et 3 cartes parmi les plus rares.
Usage : python3 gen_ws_packs.py CLÉ_DU_SET [...]   (ex. AOT_S35 HOL_WE36) -> packs/ws/<clé>.webp ; images de travail dans .ws_src/"""
import json,re,sys,urllib.request,urllib.parse,os,random
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);import gen_pack
UA={'User-Agent':'Mozilla/5.0 (booster-sim, usage perso)'}
def get(u,raw=False):
    b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read();return b if raw else b.decode('utf-8','replace')
s=open(os.path.join(HERE,'index.html'),encoding='utf-8').read();i=s.index('const DATA = ')+13
D,_=json.JSONDecoder().raw_decode(s[i:]);ws=D['ws']
def clean(n):
    n=re.sub(r'^(\[EX\]\s*)?(Premium Booster\s+|Booster Pack\s+)?','',n)
    return re.sub(r'\s+',' ',n.replace('・',' ').replace('【','').replace('】','').replace('♭','').replace('‖',' ')).strip()
ORD=['SP','SSP','SEC','OFR','SR','RRR','RR+','RR','R','U','C','CR','CC','N']
def rk(r):
    for k,x in enumerate(ORD):
        if r.startswith(x):return k
    return 99
for key in sys.argv[1:]:
    st=ws[key];name=st['n'];prod=None
    base=re.sub(r'^\[EX\]\s*','',name);q=urllib.parse.quote(re.sub(r'[【】"“”\[\]]',' ',base)[:60])
    res=json.loads(get(f'https://en.ws-tcg.com/wp-json/wp/v2/search?search={q}&per_page=20'))
    if not [r for r in res if '/products/' in r['url']]:
        w=re.sub(r'^TV Anime\s*','',re.sub(r'[^A-Za-z0-9: ]',' ',base)).split(':')[0].split()[:3]
        res=json.loads(get('https://en.ws-tcg.com/wp-json/wp/v2/search?per_page=20&search='+urllib.parse.quote(' '.join(w))))
    pref=('pb-','eb-') if st.get('x') else ('bp-',)
    import difflib
    norm=lambda t:re.sub(r'[^a-z0-9]+',' ',re.sub(r'^(booster pack|premium booster|extra booster)\s*','',t.lower())).strip()
    cands=[r for r in res if '/products/' in r['url'] and not re.search(r'/(td|ss|sp|ts)-',r['url'])]
    if not cands: print(key,'PAS DE PAGE PRODUIT',[r['url'] for r in res][:5]);continue
    cands.sort(key=lambda r:-difflib.SequenceMatcher(None,norm(r['title']),norm(base)).ratio()-0.05*any(p in r['url'] for p in pref))
    prod=cands[0]['url'];h=get(prod)
    imgs=re.findall(r'src="(https://en\.ws-tcg\.com/wordpress/wp-content/uploads/[^"]+\.(?:png|jpg|webp))"',h)
    box=[u for u in imgs if re.search(r'box|kmtt|kumitate',u,re.I)] or [u for u in imgs if re.search(r'[-_]BP',u)]
    if not box: print(key,'pas de boîte',prod,imgs[:5]);continue
    os.makedirs(os.path.join(HERE,'.ws_src'),exist_ok=True)
    bp=os.path.join(HERE,'.ws_src',f'{key}_box.png');open(bp,'wb').write(get(box[0],True))
    rows=sorted(st['c'],key=lambda c:rk(c[2]));random.seed(key)
    top=rows[:12];random.shuffle(top);cards=[]
    for c in top:
        u=c[3] if c[3].startswith('http') else 'https://en.ws-tcg.com/cardlist/cardimages/'+c[3]
        try:
            p=os.path.join(HERE,'.ws_src',f'{key}_{len(cards)}.png');open(p,'wb').write(get(u,True));from PIL import Image;Image.open(p).verify()
            if os.path.getsize(p)>40000: cards.append(p)
        except Exception as e: pass
        if len(cards)==3:break
    gen_pack.main(bp,os.path.join(HERE,'packs','ws',key+'.webp'),'WEISS SCHWARZ',clean(name),'BOOSTER PACK',*cards)
    print(key,'ok',prod,box[0].split('/')[-1],len(cards),'cartes',clean(name))
