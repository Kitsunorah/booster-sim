"""Sachets One Piece Card Game : photos officielles des sachets anglais (img_item01.webp des pages produit de
en.onepiece-cardgame.com, fond transparent, pas de robots.txt) -> packs/op/<SET>.webp (511×1010).
Usage : python3 gen_op_pack.py [SET ...]   (sans argument : tous les sets de PHOTOS)"""
import io, os, sys, urllib.request
from PIL import Image

B = 'https://en.onepiece-cardgame.com'
R = B + '/renewal/images/products/boosters/{}/img_item01.webp'
PHOTOS = {f'OP-{n:02d}': R.format(f'op{n:02d}') for n in range(1, 15)}
PHOTOS.update({'OP15-EB04': R.format('op15-eb04'), 'OP14-EB04': R.format('op14'), 'EB-01': R.format('eb01'), 'EB-02': R.format('eb02'), 'EB-03': R.format('eb03'),
                              'OP-16': B + '/onepiececg/bccard/en/products/2026/03/26/olc1E9Gg9WXeLP6V/img_item01.webp',
               'OP-17': B + '/products/boosters/op17/images/others/product_pack.webp',
               'OP-18': B + '/onepiececg/bccard/en/products/2026/09/18/rGCJ1ZUyi5qrA7zL/img_item01.webp',
               'EB-05': B + '/onepiececg/bccard/en/products/2026/09/28/MoM8mqZvZfoZYePF/img_item01.webp'})
PHOTOS.pop('OP-14')   # OP-14 = OP14-EB04
W, H = 511, 1010


def cut(im):
    im = im.convert('RGBA')
    a = im.getchannel('A').load()
    w, h = im.size
    rows = [sum(1 for x in range(w) if a[x, y] > 128) for y in range(h)]
    m = max(rows)
    ys = [y for y in range(h) if rows[y] >= .6 * m]          # lignes du sachet (l'ombre en bas est plus étroite)
    y0, y1 = ys[0], ys[-1]
    cols = [x for x in range(w) if sum(1 for y in range(y0, y1 + 1, 4) if a[x, y] > 128) > (y1 - y0) / 8]
    c = im.crop((cols[0], y0, cols[-1] + 1, y1 + 1))
    s = min(W / c.width, H / c.height)
    c = c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.alpha_composite(c, ((W - c.width) // 2, (H - c.height) // 2))
    return out


if __name__ == '__main__':
    os.makedirs('packs/op', exist_ok=True)
    for k in sys.argv[1:] or PHOTOS:
        data = urllib.request.urlopen(urllib.request.Request(PHOTOS[k], headers={'User-Agent': 'Mozilla/5.0 (booster-sim)'})).read()
        cut(Image.open(io.BytesIO(data))).save(f'packs/op/{k}.webp', quality=88, method=6)
        print(k, 'ok')
