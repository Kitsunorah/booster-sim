"""Génère games/rb.json (Riftbound) depuis cards.json de github.com/LouisCourrian/riftbound-cards (MIT).
Usage : python3 gen_rb.py chemin/cards.json
Taux : universtcg.fr/riftbound-league-of-legends-taux-de-drop (Epic ~1/4 packs, Alt Art ~1/12 packs, Overnumber ~1/36 packs, Signature ~1/10 overnumbers) ;
les autres sets reprennent ces taux (non publiés) ; slot foil et slot rune = estimations. Ultimate Unleashed < 0,1 % des packs."""
import json,re,sys,os
src=json.load(open(sys.argv[1],encoding='utf-8'))
IMG='?w=480&fm=webp&q=82'
SETS=[('ogn','Origins','#c8a24a','#3a2a10'),('sfd','Spiritforged','#4ec3c9','#0f2f3a'),('unl','Unleashed','#d0463c','#3a0f12'),('ven','Vendetta','#a86bff','#24103a'),('rad','Radiance','#ffd45a','#3a2a0a')]
ULTIMATE={'unl-238-219'}
def rar(c):
    n=c['cardNumber'];t=c['cardType']
    if c['cardCode'] in ULTIMATE:return 'Ultimate'
    if t=='Rune':return 'Alt Rune' if (c['rarity']=='Showcase' or re.search(r'a(-|$)',n)) else 'Rune'
    if t=='Token' or n.startswith('t'):return 'Token'
    if c['rarity']=='Showcase':
        if '-star-' in n:return 'Signature'
        if n.startswith('sp'):return 'Special Alt'
        if re.match(r'^\d+a-',n):return 'Alt Art'
        return 'Overnumber'
    m=re.fullmatch(r'(\d+)-(\d+)',n)
    if m and int(m[1])>int(m[2]):return 'Overnumber'
    return c['rarity']
FOIL={'Common':.55,'Uncommon':.30,'Rare':.12,'Epic':.03}
out={"meta":{"icon":"⚔️","short":"Riftbound","h1":"Riftbound — Booster Sim","packLabel":"RIFTBOUND","back":"RIFTBOUND","backImg":"images/rb-back.webp",
  "footer":"Cartes : riftbound-cards (MIT) d'après la galerie officielle · Taux : universtcg.fr (Origins/Spiritforged), repris pour les sets suivants ; slots foil/rune estimés · Riftbound © Riot Games · Simulateur non officiel de fan, usage personnel",
  "charExclude":["Rune","Alt Rune","Token"]},
 "rarities":{
  "Common":{"tier":"c","order":1,"name":"Commune"},"Uncommon":{"tier":"u","order":2,"name":"Peu commune"},
  "Rare":{"tier":"r","order":3,"foil":"silver"},"Epic":{"tier":"rr","order":4,"foil":"gold","name":"Épique"},
  "Alt Art":{"tier":"top","order":5,"foil":"rainbow","name":"Alt Art"},"Special Alt":{"tier":"top","order":6,"foil":"starlight","name":"Alt Art spéciale"},
  "Overnumber":{"tier":"top","order":7,"foil":"rainbow","name":"Overnumber"},"Signature":{"tier":"top","order":8,"foil":"gold","name":"Signature"},
  "Ultimate":{"tier":"top","order":9,"foil":"starlight","name":"Ultime"},
  "Rune":{"tier":"c","order":0},"Alt Rune":{"tier":"r","order":0.5,"foil":"shimmer","name":"Rune alternative"},"Token":{"tier":"c","order":0.2,"name":"Jeton"}},
 "sets":{}}
for code,name,c1,c2 in SETS:
    cards=[c for c in src if c['setCode']==code]
    rows=[[c['cardCode'],c['fullName'],rar(c),(c['imageUrl']+IMG) if c.get('imageUrl') else '',c.get('domain') or '',c['cardType']] for c in cards]
    rows.sort(key=lambda r:r[0])
    cnt={};[cnt.__setitem__(r[2],cnt.get(r[2],0)+1) for r in rows]
    has=lambda r:cnt.get(r,0)>0
    prem=['Rare','Epic','Alt Art','Special Alt','Overnumber','Signature','Ultimate']
    prem=[r for r in prem if has(r)]
    # probabilités par slot premium (2 slots, sauf Radiance : 1 Rare/Épique + 1 premium)
    two=code!='rad'
    p={'Epic':.125,'Overnumber':(0.9 if has('Signature') else 1)/(72 if two else 36),'Signature':0.1/(72 if two else 36),'Ultimate':1/2000}   # universtcg.fr : Overnumber ~1/36 boosters (médiane), Signature ~1/10 Overnumber
    alt_total=(1/24) if two else (1/12)
    na=cnt.get('Alt Art',0)+cnt.get('Special Alt',0)
    if na:
        p['Alt Art']=alt_total*cnt.get('Alt Art',0)/na;p['Special Alt']=alt_total*cnt.get('Special Alt',0)/na
    p['Rare']=1-sum(p.get(r,0) for r in prem if r!='Rare')
    w={r:p[r]/cnt[r] for r in prem}
    rune=[r for r in ['Rune','Alt Rune','Token'] if has(r)]
    pr={'Alt Rune':1/24,'Token':.10};pr['Rune']=1-sum(pr[r] for r in rune if r!='Rune') if has('Rune') else 0
    if not has('Rune') and has('Token'):pr['Token']=1-(pr['Alt Rune'] if has('Alt Rune') else 0)
    for r in rune:w[r]=pr[r]/cnt[r]
    types=[]
    for fr,fp in FOIL.items():
        slots=[['Common']]*7+[['Uncommon']]*3+[[fr]]+([prem,prem] if two else [['Rare','Epic'],prem])+([rune] if rune else [])
        types.append({"n":round(24*fp,4),"slots":slots})
    out["sets"][code]={"name":f"{name} ({code.upper()})","short":name,"colors":[c1,c2],"boxPacks":24,"packSize":14 if rune else 13,
        "types":types,"off":{},"est":1,"weights":{k:round(v,8) for k,v in w.items()},"alias":{},"back":"images/rb-back.webp","cards":rows}
    print(code,len(rows),cnt)
# cartes promo (hors boosters) : récompenses de tournoi / complétion — liste tirée de riftbound.org (games/rb_promos.json)
if os.path.exists('games/rb_promos.json'):
    P=json.load(open('games/rb_promos.json',encoding='utf-8'))
    out['rarities']['Promo']={'tier':'rr','order':10,'foil':'shimmer','name':'Promo'}
    out['rarities']['Promo ★']={'tier':'top','order':11,'foil':'gold','name':'Promo ★'}
    out['sets']['PR']={'name':'Promos Riftbound','short':'Promos','promo':1,'colors':['#c9a24a','#101828'],'boxPacks':0,'packSize':0,'types':[],'off':{},'est':0,'weights':{},'alias':{},'back':'images/rb-back.webp','cards':P['cards'],'dup':P.get('dup',{})}
os.makedirs('games',exist_ok=True)
json.dump(out,open('games/rb.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
