"""Met à jour le bloc DATA de index.html (balise <script id="donnees">, du JSON pur) SANS reconstruire le reste (préserve le DATA existant).
usage :
  python3 inject_data.py ws CHEMIN/DB/<SET>.json [...]   ajoute/met à jour des sets Weiss Schwarz (cartes de booster seulement : KEEP)
  python3 inject_data.py game lc|rb                       recharge games/<id>.json
  python3 inject_data.py site CLÉ RELEVÉ.json "Nom" [ex=N | z=N] [groupe] [rarete=SR]
                                                          ajoute un set depuis un relevé du site officiel (fetch_ws_paralleles.py) : cartes de base seulement.
                                                          ex=N : Premium/Extra Booster de N cartes au hasard ; z=N : booster standard de N cartes, si ce n'est pas 8 ; groupe : booster composé d'un seul groupe ; rarete : rareté de base si ce n'est pas C à RR ou N
  python3 inject_data.py kc                               MLP Kayou : kayou_cards.json (fetch_kayou.py) + kc_recipes.json
  python3 inject_data.py code                             après une modification de template.html : reporte le code dans index.html, DATA inchangé
  python3 inject_data.py packart                          relit packs/<jeu>/*.webp pour DATA.packArt"""
import json,os,re,sys
here=os.path.dirname(os.path.abspath(__file__));IDX=os.path.join(here,'index.html')
d=open(IDX,encoding='utf-8').read();i=d.index('id="donnees">')+13;data,end=json.JSONDecoder().raw_decode(d,i)
cmd=sys.argv[1]
if cmd=='ws':
    BASE="https://en.ws-tcg.com/cardlist/cardimages/";KEEP=re.compile(r"^(C|CC|U|R|CR|RR|RR\+|RRR|SR|SP|.*SP.*)$")
    for f in sys.argv[2:]:
        key=os.path.basename(f)[:-5];cards=json.load(open(f,encoding='utf-8'));rows,nrows=[],[]
        for c in cards:
            r=(c.get('rarity') or '').replace('Ｒ','R').strip();img=c.get('image') or ''
            if img.startswith(BASE):img=img[len(BASE):]
            row=[c['code'],c['name'],r,img,(c.get('color') or '')[:1]]
            (rows if KEEP.match(r) else nrows if r=='N' else []).append(row)
        exp=cards[0].get('expansion',key)
        old={q:v for q,v in data['ws'].get(key,{}).items() if q in 'szb'}   # cartes signées, taille du booster, groupe : gardés à la mise à jour
        if len(rows)>=40:data['ws'][key]={'n':exp,'c':rows};print('WS',key,len(rows))
        elif len(nrows)>=20:data['ws'][key]={'n':exp,'c':nrows,'x':1};print('WS (N)',key,len(nrows))
        else:print('ignoré (pas un booster)',key)
        if key in data['ws']:data['ws'][key].update(old)
elif cmd=='site':
    key,src,name,*opt=sys.argv[2:];o=dict((x.split('=')+['1'])[:2] for x in opt)
    ok=re.compile('^('+(o.get('rarete') or 'C|CC|U|R|CR|RR|N')+')$')
    rows=[c for c in json.load(open(src,encoding='utf-8'))['cards'] if ok.match(c[2]) and re.search(r'-E?\d+[a-z]?'+('S' if 'rarete' in o else '')+'$',c[0])]
    old=data['ws'].get(key,{});e={'n':name,'c':rows}
    if 'ex' in o:e.update(x=1,z=int(o['ex']))
    if 'z' in o:e['z']=int(o['z'])
    if 'groupe' in o:e['b']=1
    if old.get('s'):e['s']=old['s']
    data['ws'][key]=e;print('WS (site officiel)',key,len(rows),'cartes')
elif cmd=='game':
    for g in sys.argv[2:]:data['games'][g]=json.load(open(os.path.join(here,'games',g+'.json'),encoding='utf-8'));print('jeu',g,len(data['games'][g]['sets']),'sets')
elif cmd=='kc':
    raw,sets=(json.load(open(os.path.join(here,f),encoding='utf-8')) for f in ('kayou_cards.json','kc_recipes.json'));out={}
    connues=set(re.findall(r"'([^']+)'",re.search(r"const KC_RARITIES=.*?const O=\[(.*?)\]",d,re.S)[1]))
    for key,r in ((k,r) for k,r in sets.items() if not k.startswith('_')):
        cards=raw[r['source']]['cards'];have={}
        for c in cards:have[c['rar']]=have.get(c['rar'],0)+1
        assert abs(sum(t['n'] for t in r['types'])-r['boxPacks'])<1e-6,key+' : la somme des packs par type != boxPacks'
        assert all(len(t['slots'])==r['packSize'] for t in r['types']),key+' : un type de pack n\'a pas le bon nombre de cartes'
        used={x for t in r['types'] for o in t['slots'] for x in o}
        assert not used-set(have),f'{key} : raretés absentes des cartes {used-set(have)}'
        inconnues=set(have)-connues
        if inconnues:print(f'KC {key} : ATTENTION, raretés à déclarer dans KC_RARITIES (template.html) : {inconnues}')
        back=next((c['back'] for c in cards if c['rar']=='R' and c['back']),None)
        out[key]={'name':r['name'],'short':r['short'],'colors':r['colors'],'boxPacks':r['boxPacks'],'packSize':r['packSize'],'types':r['types'],
                  'off':{x:n for x,n in have.items() if r.get('alias',{}).get(x,x) not in used},'est':r.get('est',0),'weights':r.get('weights',{}),'alias':r.get('alias',{}),
                  'back':back.replace('/s1600/','/s300/') if back else None,'cards':[[c['code'],c['name'],c['rar'],c['img']] for c in cards if c['img']]}
        print('KC',key,len(cards),'cartes, hors recette :',out[key]['off'] or 'aucune')
    data['kc']={'sets':out}
elif cmd=='code':
    t=open(os.path.join(here,'template.html'),encoding='utf-8').read();M='/*DATA*/null';assert t.count(M)==1,'template.html : repère /*DATA*/null introuvable'
    a,b=t.split(M);d=a+d[i:end]+b;i,end=len(a),len(a)+end-i;print('code de template.html reporté')
elif cmd!='packart':sys.exit(__doc__)
for g in ('ws','kc',*data.get('games',{})):
    p=os.path.join(here,'packs',g)
    if os.path.isdir(p):data['packArt'][g]=sorted(f[:-5] for f in os.listdir(p) if f.endswith('.webp'))
out=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')   # jamais de </script> dans les données
open(IDX,'w',encoding='utf-8').write(d[:i]+out+d[end:]);print('index.html mis à jour')
