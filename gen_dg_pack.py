"""Sachets Digimon Card Game : photos officielles des sachets anglais (img_pkg.png des pages produit de world.digimoncard.com,
fond transparent, pas de robots.txt) -> packs/dg/<SET>.webp (511×1010). Les photos d'origine sont petites (~200 à 240 px de large).
Usage : python3 gen_dg_pack.py [SET ...]   (sans argument : tous les sets)"""
import io, os, sys, urllib.request
from PIL import Image
from gen_op_pack import cut

B = 'https://world.digimoncard.com/images/products/pack/{}/img_pkg.png'
PHOTOS = {'V1.0': 'ver2', 'V1.5': 'ver3', 'V2.0': 'ver18-19', 'V2.5': 'ver19-20'}
PHOTOS.update({f'BT-{n:02d}': f'ver{n}' for n in range(4, 28) if n not in (18, 19, 20)})
PHOTOS.update({f'EX-{n:02d}': f'ex-{n:02d}' for n in range(1, 14)})

if __name__ == '__main__':
    os.makedirs('packs/dg', exist_ok=True)
    for k in sys.argv[1:] or PHOTOS:
        data = urllib.request.urlopen(urllib.request.Request(B.format(PHOTOS[k]), headers={'User-Agent': 'Mozilla/5.0 (booster-sim)'})).read()
        cut(Image.open(io.BytesIO(data)).convert('RGBA')).save(f'packs/dg/{k}.webp', quality=90, method=6)
        print(k)
