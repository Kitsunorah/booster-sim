"""Sachets Naruto Kayou (jeu « nk ») : face avant des boîtes ou vrais sachets visibles dans les displays, sur les photos produit de
www.kayouofficial.com (une photo par série), remis à plat puis posés sur un sachet au format des autres (511×1010). Le haut et le bas,
absents de la photo, prolongent l'image en flou.
Usage : python3 gen_nk_packs.py [clé ...]   -> packs/nk/<clé>.webp ; sources gardées dans .nk_src/
        python3 gen_nk_packs.py decor       -> images/games/nk.webp (bannière) et images/nk-back.webp (dos de carte)
Nouvelle série : ajouter une ligne à PACKS (photo, quatre coins de la face dans la photo : haut gauche, haut droit, bas droit, bas gauche)."""
import os, sys, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import gen_pack
W, H = gen_pack.W, gen_pack.H
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = 'https://static-sg.kayouofficial.com/overseas/website/2026/'
BOITE, SACHET = 177.5 / 105, 105 / 68                    # hauteur / largeur réelles (fiches officielles)
PACKS = {  # clé : (photo, coins, hauteur / largeur, recadrage x0 x1 de la face remise à plat)
    'heaven1': ('06/11/be436b769463cb82414b444c76794627-1588-1857.png', [(54, 617), (693, 754), (681, 1792), (54, 1626)], BOITE, (0, 1)),
    'jin2': ('06/16/a6b07c4dbabde82661f3fabae1d51010-1263-2188.png', [(298, 622), (1261, 415), (1261, 1912), (314, 2126)], 1.56, (0, 1)),
    'jin3': ('06/23/05be29dee96023af1f3bcf4b8a922141-1160-1948.png', [(564, 296), (1157, 174), (1149, 1749), (602, 1946)], BOITE, (0, 1)),
    'earth1': ('06/15/b19025f6ad6052fa78c2469d2d7d343d-3226-2999.png', [(1205, 1355), (1845, 1200), (2790, 1665), (2020, 1905)], SACHET, (.045, .955)),
    'earth2': ('06/16/eadd489352805d9d92b317987f31dd01-3366-3218.png', [(1405, 1545), (1985, 1425), (2850, 1880), (2170, 2095)], SACHET, (.03, .985)),
    'earth3': ('10/21/0a3935fbfe0cb158dc892bd0512798bb-4724-4134.png', [(1640, 1995), (2490, 1890), (3190, 2375), (2270, 2650)], SACHET, (.02, .975)),
    'ninja1': ('07/24/c8d50e0376c19975981cc430b6ca5c39-2000-2000.png', [(704, 280), (1867, 716), (1304, 1484), (69, 951)], None, (.28, .725)),
}


def aplat(im, q, w, h):
    """Redresse le quadrilatère q (4 coins) en rectangle w×h."""
    A, B = [], []
    for (x, y), (u, v) in zip([(0, 0), (w, 0), (w, h), (0, h)], q):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return im.transform((w, h), Image.PERSPECTIVE, np.linalg.solve(np.array(A, float), np.array(B, float)), Image.BICUBIC)


def make(k):
    f, q, ratio, (x0, x1) = PACKS[k]
    src = os.path.join(HERE, '.nk_src', k + '.png'); os.makedirs(os.path.dirname(src), exist_ok=True)
    if not os.path.exists(src):
        r = urllib.request.Request(BASE + f, headers={'User-Agent': 'Mozilla/5.0 (booster-sim, usage perso)'})
        open(src, 'wb').write(urllib.request.urlopen(r, timeout=60).read())
    im = Image.open(src).convert('RGBA'); fond = Image.new('RGBA', im.size, 'white'); fond.alpha_composite(im); im = fond.convert('RGB')
    w = round(W / (x1 - x0)); g = round(w * x0); h = round(w * ratio) if ratio else H
    art = aplat(im, q, w, h).crop((g, 0, g + W, h))
    y = (H - art.height) // 2
    c = Image.new('RGB', (W, H))
    if y > 0:                                              # haut et bas : reflet de l'image, flouté, raccord fondu
        fl = art.transpose(Image.FLIP_TOP_BOTTOM)
        c.paste(fl, (0, y - art.height)); c.paste(fl, (0, y + art.height)); c.paste(art, (0, y))
        c = c.filter(ImageFilter.GaussianBlur(24))
        m = Image.new('L', art.size, 255); d = ImageDraw.Draw(m)
        for i in range(26):
            d.line((0, i, W, i), fill=i * 10); d.line((0, art.height - 1 - i, W, art.height - 1 - i), fill=i * 10)
        c.paste(art, (0, y), m)
    else: c.paste(art, (0, y))
    c = c.convert('RGBA')
    d = ImageDraw.Draw(o := Image.new('RGBA', (W, H)))     # bandes serties et reflet, comme les autres sachets
    for x in range(0, W, 5):
        for a, b in ((0, gen_pack.CR), (H - gen_pack.CR, H)): d.line((x, a, x, b), fill=(255, 255, 255, 60), width=2); d.line((x + 2, a, x + 2, b), fill=(0, 0, 0, 34), width=1)
    c.alpha_composite(o)
    gl = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(gl)
    for i in range(W + H):
        v = max(0, 1 - abs(i - (W + H) * .32) / 90) * 45 + max(0, 1 - abs(i - (W + H) * .62) / 40) * 28
        if v > 0: gd.line((i, 0, i - H, H), fill=int(v), width=2)
    c.alpha_composite(Image.merge('RGBA', (Image.new('L', (W, H), 255),) * 3 + (gl,)))
    c.putalpha(gen_pack.mask())
    os.makedirs(os.path.join(HERE, 'packs', 'nk'), exist_ok=True)
    c.save(os.path.join(HERE, 'packs', 'nk', k + '.webp'), quality=88, method=6); print('nk', k, 'ok')


def porte():
    """images/games/nk.webp : bannière du jeu, tirée du fronton de la display Earth Scroll 1."""
    im = Image.open(os.path.join(HERE, '.nk_src', 'earth1.png')).convert('RGB')
    aplat(im, [(147, 161), (986, 92), (1115, 590), (306, 710)], 960, 484).resize((480, 242), Image.LANCZOS).save(os.path.join(HERE, 'images', 'games', 'nk.webp'), quality=86, method=6)


def dos():
    """images/nk-back.webp : dos de carte PROVISOIRE dessiné ici (spirale et rouleau), en attendant une image de Norah."""
    S = 2; w, h = 480 * S, 670 * S; cx, cy = w / 2, h / 2
    y, x = np.mgrid[0:h, 0:w].astype('float32'); dx, dy = x - cx, y - cy; r = np.hypot(dx, dy); t = np.arctan2(dy, dx)
    f = np.clip(1 - r / (h * .62), 0, 1)[..., None]
    c = np.array([22, 14, 16], 'float32') * (1 - f) + np.array([190, 72, 18], 'float32') * f
    rayon = ((np.sin(t * 24) > 0) & (r > 200 * S))[..., None]; c = np.where(rayon, c * .86, c)
    im = Image.fromarray(c.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im); OR = (240, 190, 96)
    for m, e in ((14, 5), (26, 2)): d.rounded_rectangle((m * S, m * S, w - m * S, h - m * S), 22 * S, outline=OR, width=e * S)
    R = 150 * S; d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(245, 232, 205), outline=OR, width=6 * S)
    for a in np.linspace(0, 1, 2600):                      # spirale, plus épaisse vers l'extérieur
        an = a * 3.1 * 2 * np.pi - np.pi / 2; q = (10 + 112 * a) * S; e = (6 + 7 * a) * S
        px, py = cx + q * np.cos(an), cy + q * np.sin(an); d.ellipse((px - e, py - e, px + e, py + e), fill=(206, 52, 22))
    from PIL import ImageFont
    for txt, yy, sz in (('NARUTO', 92, 58), ('KAYOU', 560, 34)):
        fn = ImageFont.truetype(gen_pack.FB, sz * S); d.text((cx - d.textlength(txt, font=fn) / 2, yy * S), txt, font=fn, fill=OR)
    im.resize((480, 670), Image.LANCZOS).save(os.path.join(HERE, 'images', 'nk-back.webp'), quality=88, method=6)


if __name__ == '__main__':
    if sys.argv[1:] == ['decor']: porte(); dos(); sys.exit()
    for k in sys.argv[1:] or PACKS: make(k)
