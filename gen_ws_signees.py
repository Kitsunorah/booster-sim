"""Cartes signées Weiss Schwarz : ws_signees.json, à partir du relevé de fetch_ws_paralleles.py.
usage : python3 gen_ws_signees.py DOSSIER          écrit ws_signees.json puis le range dans index.html (DATA.ws[<set>].s)
        python3 gen_ws_signees.py DOSSIER --voir   liste les cartes candidates des sets dont personne n'a encore regardé les images
La rareté ne suffit pas : selon les sets, une SP, SSP ou SEC est signée ou non. Le tri a été fait à l'œil et gardé dans ws_signees_tri.json :
  {"<set>": {"<rareté>": 1 (toutes signées) | 0 (aucune) | ["code", …] (celles-là seulement)}}
Un set absent du tri n'est pas ajouté : regarder ses images, compléter le fichier, relancer."""
import glob,json,os,re,sys,urllib.parse
here=os.path.dirname(os.path.abspath(__file__));IDX=os.path.join(here,'index.html')
CDN='https://en.ws-tcg.com/wordpress/wp-content/images/cardimages/'
# raretés jamais signées (vérifié sur des échantillons) : tout le reste est candidat
NON=re.compile(r'^(C|CC|U|R|CR|RR|RR\+|N|TD|-|PR.*|SR.*|RRR.*|H[A-Z]{1,2}|GBCR|BDR|OFR|DCR|PER|LRP|IGP|JJR|VR|PXR|LUXO|ABR|GGR|DAN|ENX|SHR|IFP)$')
d=open(IDX,encoding='utf-8').read();i=d.index('const DATA = ')+len('const DATA = ');data,end=json.JSONDecoder().raw_decode(d,i);ws=data['ws']
home={}
for k,s in ws.items():
    for r in s['c']:home.setdefault(r[0].upper(),(k,r[0],r[1]))
def base(code):                                        # AZL/S119-E001SSP -> la carte normale du même numéro
    c=code.upper().replace('/EN-','/')                 # anciens sets : FT/EN-S02 sur le site, FT/S02 dans la base
    while re.search(r'-\D*\d',c):
        if c in home:return home[c]
        c=c[:-1]
def candidates(src):
    out,seen={},set()
    for f in sorted(glob.glob(os.path.join(src,'*.json')),key=lambda f:int(os.path.basename(f)[:-5])):
        for code,nm,r,img,_ in json.load(open(f,encoding='utf-8'))['cards']:
            code=urllib.parse.unquote(code).strip();r=r.replace('＋','+').replace('Ｒ','R').strip()
            if NON.match(r) or re.search(r'-(TE|T|P|PE)\d',code) or code in seen:continue
            b=base(code)
            if not b or b[1].upper()==code.upper():continue
            seen.add(code);out.setdefault(b[0],{}).setdefault(r,[]).append([code,0 if nm==b[2] else nm,r,urllib.parse.quote(urllib.parse.unquote(img[len(CDN):].strip()) if img.startswith(CDN) else img,safe='/:%'),b[1]])
    for s in out.values():                             # réimpression (+RE) : même carte, on garde l'originale
        for r,L in s.items():
            n={x[0] for x in L};s[r]=[x for x in L if not(x[0].endswith('+RE') and x[0][:-3] in n)]
    return out
if __name__=='__main__':
    T=os.path.join(here,'ws_signees_tri.json');tri=json.load(open(T,encoding='utf-8')) if os.path.exists(T) else {}
    cand=candidates(sys.argv[1])
    todo={k:{r:[x[0] for x in L] for r,L in s.items() if r not in tri.get(k,{})} for k,s in cand.items()};todo={k:v for k,v in todo.items() if v}
    if '--voir' in sys.argv:print(json.dumps(todo,ensure_ascii=False,indent=1));sys.exit()
    S=os.path.join(here,'ws_signees.json');res=json.load(open(S,encoding='utf-8')) if os.path.exists(S) else {}   # un set absent du relevé garde ses signées
    for k,s in sorted(cand.items()):
        res.pop(k,None)
        L=[x for r,xs in s.items() for x in xs if (t:=tri.get(k,{}).get(r)) and (t==1 or x[0] in t)]
        if L:res[k]=L
    res=dict(sorted(res.items()));json.dump(res,open(S,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    for k,s in ws.items():
        s.pop('s',None)
        if k in res:s['s']=res[k]
    open(IDX,'w',encoding='utf-8').write(d[:i]+json.dumps(data,ensure_ascii=False,separators=(',',':'))+d[end:])
    print(len(res),'sets sur',len(ws),':',sum(map(len,res.values())),'cartes signées,',len(json.dumps(res,ensure_ascii=False,separators=(',',':')).encode())//1024,'Ko')
    if todo:print('À trier (images à regarder) :',', '.join(todo))
