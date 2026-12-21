"""Sachets Kayou (MLP Friendship Eternal) « illustration recadrée » : une carte de la plus haute rareté du set
(images 733x1029 de la base, sans filigrane), cadrée en plein sachet par gen_art_pack.py (mode cover).
Usage : python3 gen_kc_art_packs.py [clé ...]   (sans argument : tous les sets) -> packs/kc/<clé>.webp ; sources dans .kc_src/"""
import json, os, re, sys, subprocess, urllib.request
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
UA = {'User-Agent': 'Mozilla/5.0 (booster-sim, usage perso)'}
ORD = ['SC', 'SGR', 'LSR', 'UR', 'SSR', 'HR', 'SR', 'R']
s = open(os.path.join(HERE, 'index.html'), encoding='utf-8').read(); i = s.index('const DATA = ') + 13
D, _ = json.JSONDecoder().raw_decode(s[i:]); sets = D['kc']['sets']
os.makedirs(os.path.join(HERE, '.kc_src'), exist_ok=True)
for k in sys.argv[1:] or list(sets):
    cs = sets[k]['cards']
    for r in ORD:
        top = [c for c in cs if c[2] == r and c[3].startswith('http')]
        if top: break
    n = int(re.search(r'\d+', k).group()) - 1          # série 1 -> 1re carte, série 2 -> 2e… pour varier les personnages
    c = top[n % len(top)]
    src = os.path.join(HERE, '.kc_src', k + '.jpg')
    if not os.path.exists(src):
        open(src, 'wb').write(urllib.request.urlopen(urllib.request.Request(c[3], headers=UA), timeout=60).read())
    im = Image.open(src)
    name = re.sub(r'\s*\(.*\)', '', sets[k]['name']).replace(' — ', ' · ')
    subprocess.run([sys.executable, os.path.join(HERE, 'gen_art_pack.py'), src, os.path.join(HERE, 'packs', 'kc', k + '.webp'),
                    'MLP FRIENDSHIP ETERNAL', name, 'cover', '.5', f'0,0,{im.width},{int(im.height * .86)}'], check=True)
    print(k, c[1], r)
