"""Met à jour le bloc DATA de index.html SANS reconstruire le reste (préserve le DATA existant).
usage :
  python3 inject_data.py ws CHEMIN/DB/<SET>.json [...]   ajoute/met à jour des sets Weiss Schwarz (même filtre que build.py)
  python3 inject_data.py game lc|rb                       recharge games/<id>.json
  python3 inject_data.py packart                          relit packs/<jeu>/*.webp pour DATA.packArt"""
import json,os,re,sys
here=os.path.dirname(os.path.abspath(__file__));IDX=os.path.join(here,'index.html')
d=open(IDX,encoding='utf-8').read();i=d.index('const DATA = ')+len('const DATA = ');data,end=json.JSONDecoder().raw_decode(d,i)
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
        old=data['ws'].get(key,{}).get('s')            # cartes signées (gen_ws_signees.py) : gardées à la mise à jour
        if len(rows)>=40:data['ws'][key]={'n':exp,'c':rows};print('WS',key,len(rows))
        elif len(nrows)>=20:data['ws'][key]={'n':exp,'c':nrows,'x':1};print('WS (N)',key,len(nrows))
        else:print('ignoré (pas un booster)',key)
        if old and key in data['ws']:data['ws'][key]['s']=old
elif cmd=='game':
    for g in sys.argv[2:]:data['games'][g]=json.load(open(os.path.join(here,'games',g+'.json'),encoding='utf-8'));print('jeu',g,len(data['games'][g]['sets']),'sets')
elif cmd=='packart':
    pass
for g in ('ws','kc',*data.get('games',{})):
    p=os.path.join(here,'packs',g)
    if os.path.isdir(p):data['packArt'][g]=sorted(f[:-5] for f in os.listdir(p) if f.endswith('.webp'))
open(IDX,'w',encoding='utf-8').write(d[:i]+json.dumps(data,ensure_ascii=False,separators=(',',':'))+d[end:]);print('index.html mis à jour')
