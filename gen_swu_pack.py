"""Sachets Star Wars Unlimited : découpe le sachet du milieu des photos officielles « 3 sachets en éventail »
des fiches Booster Display de store.asmodee.com (Shopify, robots.txt : tout autorisé) -> packs/swu/<SET>.webp (511×1010, fond transparent).
Usage : python3 gen_swu_pack.py [SET ...]   (sans argument : tous les sets de PHOTOS)"""
import io, os, sys, urllib.request
from collections import deque
from PIL import Image

B = 'https://cdn.shopify.com/s/files/1/0694/1402/7563/files/'
PHOTOS = {
    'SOR': 'SWH0102-image1_2000.jpg', 'SHD': 'SWH0202-image1_2000.jpg', 'TWI': 'SWH0302-image1_2000.jpg',
    'JTL': 'SWH0402-image1_2000.png', 'LOF': 'SWH0502-image1_2000.jpg', 'SEC': 'SWH0602-image1_2000.png',
    'LAW': 'SWH0702-image1_2000.png', 'ASH': 'SWH0802-image1_2000.png',
    'HMW': 'SWH0902EN-image3_2000_566be8c2-e886-4bf0-aa65-2df03f7da846.jpg',
}
W, H = 511, 1010


def white(p, t=235):
    return p[0] > t and p[1] > t and p[2] > t


def cut(im):
    if im.mode in ('RGBA', 'LA', 'P'):                     # PNG à fond transparent : on le pose sur du blanc
        im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg
    im = im.convert('RGB')
    w, h = im.size
    px = im.load()
    # le sachet du milieu est devant et descend plus bas que les deux autres : la ligne la plus basse non blanche
    # (hors mention © en bas) ne contient que lui -> ses bords gauche/droit
    cx = w // 2
    ybot = max(y for y in range(h // 2, h) if not white(px[cx, y]) and not white(px[cx, y - 3]) and not white(px[cx, y - 8]))
    row = ybot - 6
    # plus grand segment continu qui contient le centre
    x0 = x1 = cx
    while x0 > 0 and not white(px[x0 - 1, row]): x0 -= 1
    while x1 < w - 1 and not white(px[x1 + 1, row]): x1 += 1
    ytop = min(y for y in range(h // 2) if not white(px[cx, y]) and not white(px[cx, y + 3]))
    box = (x0, max(0, ytop - 4), x1 + 1, min(h, ybot + 5))
    c = im.crop(box).convert('RGBA')
    cw, ch = c.size
    cp = c.load()
    # fond blanc relié aux bords du découpage -> transparent (bords dentelés du sachet)
    seen = bytearray(cw * ch)
    q = deque([(x, y) for x in range(cw) for y in (0, ch - 1)] + [(x, y) for y in range(ch) for x in (0, cw - 1)])
    while q:
        x, y = q.popleft()
        i = y * cw + x
        if seen[i]: continue
        seen[i] = 1
        if not white(cp[x, y], 225): continue
        cp[x, y] = (255, 255, 255, 0)
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < cw and 0 <= ny < ch and not seen[ny * cw + nx]: q.append((nx, ny))
    s = min(W / cw, H / ch)
    c = c.resize((round(cw * s), round(ch * s)), Image.LANCZOS)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.alpha_composite(c, ((W - c.width) // 2, (H - c.height) // 2))
    return out


if __name__ == '__main__':
    os.makedirs('packs/swu', exist_ok=True)
    for k in sys.argv[1:] or PHOTOS:
        data = urllib.request.urlopen(B + PHOTOS[k]).read()
        cut(Image.open(io.BytesIO(data))).save(f'packs/swu/{k}.webp', quality=86, method=6)
        print(k, 'ok')
