"""Génère games/lc.json (Disney Lorcana) depuis l'API Lorcast (api.lorcast.com/v0, sans clé).
Usage : python3 gen_lc.py DOSSIER   (DOSSIER contient sets.json et setN.json = /v0/sets/N/cards)
Ravensburger ne publie aucun taux : recette 12 cartes (6 C, 3 U, 2 Rare+, 1 foil) et taux = ESTIMATIONS
d'après les ouvertures communautaires. Enchanted ~1 pack sur 96, Epic ~1 par display, Iconic ~1 sur 1000 packs."""
import json,sys,os
D=sys.argv[1]
S=json.load(open(os.path.join(D,'sets.json'),encoding='utf-8'));S=S.get('results',S)
NAMES={s['code']:(s['name'],s['released_at']) for s in S}
COLORS=['#d9a441','#4f8fd9','#3fb27f','#7a4fd9','#5fc9e6','#2f6fb3','#e0884a','#c23b5a','#e6c35a','#3a8f8f','#9fd0ff','#5aa04a','#7fbf3f','#ff6fb0']
IMG=lambda c:c['image_uris']['digital']['normal']
out={"meta":{"icon":"✨","short":"Lorcana","h1":"Disney Lorcana — Booster Sim","packLabel":"LORCANA","back":"LORCANA","backImg":"images/lc-back.webp",
  "footer":"Cartes : Lorcast (api.lorcast.com) · Taux NON publiés par Ravensburger : estimations communautaires (SR ~1/2, Légendaire ~1/5-6, Épique ~1/16, Enchantée ~1/80, Iconique ~1/1500 ; Wilds Unknown et Fabled ajustés) · Disney Lorcana © Disney / Ravensburger · Simulateur non officiel de fan, usage personnel"},
 "rarities":{
  "Common":{"tier":"c","order":1,"name":"Commune"},"Uncommon":{"tier":"u","order":2,"name":"Peu commune"},
  "Rare":{"tier":"r","order":3,"foil":"silver","name":"Rare"},"Super Rare":{"tier":"rr","order":4,"foil":"sapphire","name":"Super rare"},
  "Legendary":{"tier":"rr","order":5,"foil":"gold","name":"Légendaire"},"Epic":{"tier":"top","order":6,"foil":"shimmer","name":"Épique"},
  "Enchanted":{"tier":"top","order":7,"foil":"rainbow","name":"Enchantée"},"Iconic":{"tier":"top","order":8,"foil":"starlight","name":"Iconique"}},
 "sets":{}}
# slot foil : probabilité qu'il soit de chaque rareté (estimations)
# estimations communautaires transmises par Norah (2026-12-20) : Super Rare ~1/2 boosters, Légendaire ~1/5-6, Épique ~1/16,
# Enchantée ~1/70 à 1/96, Iconique ~1/1500+ ; Wilds Unknown (12) ~0,5 Enchantée par boîte ; Fabled (9) bien plus sévère (~1/2942 par Enchantée précise)
FOIL={'Common':.46,'Uncommon':.26,'Rare':.14,'Super Rare':.06,'Legendary':.025,'Enchanted':1/80,'Epic':1/16,'Iconic':1/1500}
ENCH={'12':1/48,'9':18/2942}
RARE={'Rare':.705,'Super Rare':.22,'Legendary':.075}
NUMS=sorted(int(c) for c in NAMES if c.isdigit() and os.path.exists(os.path.join(D,f'set{c}.json')))
for n in NUMS:
    code=str(n);name,rel=NAMES[code]
    d=json.load(open(os.path.join(D,f'set{n}.json'),encoding='utf-8'));d=d.get('results',d) if isinstance(d,dict) else d
    rows=[]
    for c in d:
        full=c['name']+(' - '+c['version'] if c.get('version') else '')
        rows.append([f"{n}-{c['collector_number']}",full,c['rarity'].replace('_',' ').title(),IMG(c),c.get('ink') or '',(c.get('type') or [''])[0]])
    rows.sort(key=lambda r:(int(''.join(ch for ch in r[0].split('-')[1] if ch.isdigit()) or 0),r[0]))
    cnt={};[cnt.__setitem__(r[2],cnt.get(r[2],0)+1) for r in rows]
    f={k:(ENCH.get(code,v) if k=='Enchanted' else v) for k,v in FOIL.items() if cnt.get(k)}
    rest=1-sum(v for k,v in f.items() if k in('Enchanted','Epic','Iconic'))
    base=sum(v for k,v in f.items() if k not in('Enchanted','Epic','Iconic'))
    f={k:(v if k in('Enchanted','Epic','Iconic') else v*rest/base) for k,v in f.items()}
    w={r:RARE[r]/cnt[r] for r in RARE}
    types=[{"n":round(24*p,5),"slots":[['Common']]*6+[['Uncommon']]*3+[['Rare','Super Rare','Legendary']]*2+[[fr]]} for fr,p in f.items()]
    out["sets"][code]={"name":f"{name} (Set {n})","short":name,"colors":[COLORS[(n-1)%len(COLORS)],'#141a33'],"boxPacks":24,"packSize":12,
        "types":types,"off":{},"est":1,"weights":{k:round(v,8) for k,v in w.items()},"alias":{},"back":"images/lc-back.webp","released":rel,"cards":rows}
    print(n,name,len(rows),cnt)
os.makedirs('games',exist_ok=True)
# cartes promo (hors boosters) : récompenses de tournoi — sets promo Lorcast (games/lc_promos.json)
if os.path.exists('games/lc_promos.json'):
    P=json.load(open('games/lc_promos.json',encoding='utf-8'))
    out['rarities']['Promo']={'tier':'rr','order':10,'foil':'shimmer','name':'Promo'}
    out['rarities']['Promo ★']={'tier':'top','order':11,'foil':'gold','name':'Promo ★'}
    out['sets']['PR']={'name':'Promos Lorcana','short':'Promos','promo':1,'colors':['#d9a441','#141a33'],'boxPacks':0,'packSize':0,'types':[],'off':{},'est':0,'weights':{},'alias':{},'back':'images/lc-back.webp','cards':P['cards']}
json.dump(out,open('games/lc.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
