"""Génère games/ff.json (Final Fantasy TCG) depuis la base officielle Square Enix.
Usage : python3 gen_ff.py all.json [FFTCG-FF-Promo-Cards.csv]
  all.json = cartes de POST https://fftcg.square-enix-games.com/na/get-cards (search_start/count, dédoublonnées par code)
  le CSV (optionnel) = liste des promos de github.com/tradingcarddex/Final-Fantasy-Card-CSV (CC BY 4.0)
Recette officielle : 12 cartes par booster, 1 carte Premium (brillante) par booster ; display de 36 boosters
(18 depuis Gunslinger in the Abyss, Opus XXVI). Répartition des raretés dans un booster et taux Héros/Légende :
NON publiés -> ESTIMATIONS (7 C, 3 R, 1 Héros ou Légende, 1 Premium de rareté au hasard).
Les cartes de starter (S) et de Boss Deck (B) ne sont pas dans les boosters."""
import json,sys,csv,re,os
C={c['code']:c for c in json.load(open(sys.argv[1],encoding='utf-8'))}
SETS={1:('Opus I','2016-10-28'),2:('Opus II','2017-03-24'),3:('Opus III','2017-07-21'),4:('Opus IV','2017-12-01'),5:('Opus V','2018-03-23'),
 6:('Opus VI','2018-07-13'),7:('Opus VII','2018-11-02'),8:('Opus VIII','2019-03-22'),9:('Opus IX','2019-07-19'),10:('Opus X','2019-11-08'),
 11:('Opus XI','2020-03-27'),12:('Opus XII','2020-11-06'),13:('Opus XIII','2021-03-26'),14:('Opus XIV','2021-08-06'),15:('Crystal Dominion','2021-11-26'),
 16:('Emissaries of Light','2022-04-15'),17:("Rebellion's Call",'2022-08-12'),18:('Resurgence of Power','2022-12-09'),19:('From Nightmares','2023-03-24'),
 20:('Dawn of Heroes','2023-07-28'),21:('Beyond Destiny','2023-11-17'),22:('Hidden Hope','2024-03-22'),23:('Hidden Trials','2024-08-02'),
 24:('Hidden Legends','2024-11-15'),25:('Tears of the Planet','2025-03-28'),26:('Gunslinger in the Abyss','2025-08-08'),
 27:('Journey of Discovery','2025-11-14'),28:('Dreamlike Oceans','2026-03-27'),29:('Blissful Eternity','2026-08-07'),30:('Memories of Life','2026-11-13')}
EL={'火':'Feu','氷':'Glace','風':'Vent','土':'Terre','雷':'Foudre','水':'Eau','光':'Lumière','闇':'Ténèbres'}
COL={'Feu':'#d9533b','Glace':'#5fb3e6','Vent':'#4fbf6a','Terre':'#c9a03f','Foudre':'#8e5fd9','Eau':'#3f6fd9','Lumière':'#e6e0b0','Ténèbres':'#3a2f4f'}
ALT=re.compile(r'_FL|_Premium|_premium|_SP\b|_SP\.|_SS\d|_ho\b|_ho\.|_2_eg',re.I)   # versions Full Art / Premium / Special : pas l'image normale
def IMG(c):
    fs=(c.get('images') or {}).get('full') or [None]
    return next((u for u in fs if u and not ALT.search(u.rsplit('/',1)[-1])),fs[0])
row=lambda c,r:[c['code'],c['name_en'],r,IMG(c),'/'.join(EL.get(e,e) for e in (c.get('element') or [])),c.get('type_en') or '']
PREM={'C':.52,'R':.30,'H':.13,'L':.05}      # carte Premium : rareté au hasard (estimation)
HL={'H':.72,'L':.28}
FA_RATE=1/6                                 # Full Art : 1 booster sur 6 en moyenne, à la place de la Premium (choix de Norah, 2026-12-20)
FAIMG=lambda c:next((u for u in (c.get('images') or {}).get('full') or [] if '_FL' in u.rsplit('/',1)[-1]),None)                        # emplacement Héros/Légende (estimation : ~10 Légendes par display de 36)
out={"meta":{"icon":"💎","short":"FFTCG","h1":"Final Fantasy TCG — Booster Sim","packLabel":"FINAL FANTASY","back":"FINAL FANTASY","backImg":"images/ff-back.webp",
  "footer":"Cartes et images : base officielle Square Enix (fftcg.square-enix-games.com) · Liste des promos : tradingcarddex (CC BY 4.0) · Recette officielle 12 cartes dont 1 Premium ; répartition des raretés et taux Héros/Légende NON publiés : estimations · FINAL FANTASY TRADING CARD GAME © SQUARE ENIX · Simulateur non officiel de fan, usage personnel"},
 "rarities":{"C":{"tier":"c","order":1,"name":"Commune"},"R":{"tier":"r","order":2,"foil":"shimmer","name":"Rare"},
  "H":{"tier":"rr","order":3,"foil":"silver","name":"Héros"},"L":{"tier":"top","order":4,"foil":"gold","name":"Légende"},"FA":{"tier":"top","order":5,"foil":"rainbow","name":"Full Art"}},"sets":{}}
for n,(name,rel) in SETS.items():
    rows=[row(c,c['rarity']) for k,c in C.items() if re.match(rf'^{n}-\d',k) and c['rarity'] in PREM and IMG(c)]
    rows.sort(key=lambda r:int(re.match(r'\d+-(\d+)',r[0]).group(1)))
    rows+=[[c['code']+'-FA',c['name_en']+' (Full Art)','FA',FAIMG(c),'/'.join(EL.get(e,e) for e in (c.get('element') or [])),c.get('type_en') or ''] for k,c in sorted(C.items()) if re.match(rf'^{n}-\d',k) and c['rarity'] in PREM and FAIMG(c)]
    cnt={};[cnt.__setitem__(r[2],cnt.get(r[2],0)+1) for r in rows]
    if not all(cnt.get(r) for r in ('C','R','H','L')):print('ignoré',n,name,cnt);continue
    box=18 if n>=26 else 36
    els=[e for r in rows for e in r[4].split('/') if e];top=max(set(els),key=els.count) if els else 'Feu'
    if cnt.get('FA',0)<10:rows=[r for r in rows if r[2]!='FA'];cnt.pop('FA',None)   # Opus anciens : quelques Full Art de réimpressions, pas dans ces boosters
    fa=FA_RATE if cnt.get('FA') else 0
    types=[{"n":round(box*p*(1-fa),5),"slots":[['C']]*7+[['R']]*3+[['H','L']]+[[pr]]} for pr,p in PREM.items()]
    if fa:types.append({"n":round(box*fa,5),"slots":[['C']]*7+[['R']]*3+[['H','L']]+[['FA']]})
    out['sets'][str(n)]={"name":f"{name} (Opus {n})" if not name.startswith('Opus') else name,"short":name,"colors":[COL.get(top,'#5fb3e6'),'#141a33'],
        "boxPacks":box,"packSize":12,"types":types,"off":{},"est":1,"weights":{k:round(v/cnt[k],8) for k,v in HL.items()},"alias":{},"back":"images/ff-back.webp","released":rel,"cards":rows}
    print(n,name,len(rows),cnt)
FP=None
if os.path.exists('games/ff_promos.json'):    # promos de fftcg.fr (vraies images), voir gen_ff_promos.py
    FP=json.load(open('games/ff_promos.json',encoding='utf-8'))
    out['rarities']['Promo']={'tier':'rr','order':10,'foil':'shimmer','name':'Promo'}
    out['rarities']['Promo ★']={'tier':'top','order':11,'foil':'gold','name':'Promo ★'}
    out['sets']['PR']={'name':'Promos FFTCG','short':'Promos','promo':1,'colors':['#5fb3e6','#141a33'],'boxPacks':0,'packSize':0,'types':[],'off':{},'est':0,'weights':{},'alias':{},'back':'images/ff-back.webp','dup':{**FP.get('old',{}),**FP.get('dup',{})},'cards':FP['cards']}   # old = ids de la 1re version (liste tradingcarddex)
    print('promos fftcg.fr',len(FP['cards']))
elif len(sys.argv)>2:                        # secours : liste tradingcarddex, image de la carte d'origine (base officielle)
    STAR=re.compile(r'Noir|World|Championship|Anniversary|Gold|Signature',re.I);seen={};P=[]
    for r in csv.DictReader(open(sys.argv[2],encoding='utf-8')):
        raw=(r.get('Number') or '').strip();num=next((x for x in reversed(raw.split('/')) if x.strip() in C),'').strip();c=C.get(num)   # « PR-004/1-027H » -> carte d'origine 1-027H
        if not num or not c or not IMG(c):continue
        star=bool(STAR.search(r['Name']))
        if num in seen and not (star and not seen[num][2].endswith('★')):continue   # une seule promo par illustration (évite les doublons d'image)
        slug=re.sub(r'-details$','',r['URL'].rsplit('/',1)[-1]).replace('-FF-Promo-Cards','')
        e=[f'PR-{slug}',r['Name'],'Promo ★' if star else 'Promo',IMG(c),'/'.join(EL.get(x,x) for x in (c.get('element') or [])),c.get('type_en') or '']
        if num in seen:P[P.index(seen[num])]=e
        else:P.append(e)
        seen[num]=e
    out['rarities']['Promo']={'tier':'rr','order':10,'foil':'shimmer','name':'Promo'}
    out['rarities']['Promo ★']={'tier':'top','order':11,'foil':'gold','name':'Promo ★'}
    out['sets']['PR']={'name':'Promos FFTCG','short':'Promos','promo':1,'colors':['#5fb3e6','#141a33'],'boxPacks':0,'packSize':0,'types':[],'off':{},'est':0,'weights':{},'alias':{},'back':'images/ff-back.webp','cards':P}
    print('promos',len(P),sum(p[2]=='Promo ★' for p in P))
json.dump(out,open('games/ff.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
