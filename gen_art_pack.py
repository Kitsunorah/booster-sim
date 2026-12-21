"""Sachet « illustration recadrée » (même méthode que les sachets FFTCG), pour les sets sans photo officielle de sachet propre.
Deux modes :
  cover : l'illustration remplit le sachet (cadrage horizontal FOCUS 0-1), titre du jeu en haut, nom du set en bas.
  panel : l'image (bannière officielle qui porte déjà les logos) est posée en entier en bas, sur un fond flou tiré d'elle-même.
Usage : python3 gen_art_pack.py SOURCE packs/<jeu>/<set>.webp "JEU" "Nom du set" [cover|panel] [FOCUS] [x0,y0,x1,y1 (recadrage de la source)] [échelle du mode panel]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
import gen_pack
W, H = gen_pack.W, gen_pack.H
FB, FS = gen_pack.FB, gen_pack.FS


def fit_font(d, text, path, size, maxw, minsize=20):
    f = ImageFont.truetype(path, size)
    while d.textlength(text, font=f) > maxw and size > minsize:
        size -= 2; f = ImageFont.truetype(path, size)
    return f


def shadow_text(d, xy, text, font, fill):
    d.text((xy[0] + 2, xy[1] + 3), text, font=font, fill=(0, 0, 0, 190))
    d.text(xy, text, font=font, fill=fill)


def make(src, out, game, name, mode='cover', focus=.5, box=None, vfocus=0., scale=None):
    art = Image.open(src).convert('RGB')
    if box: art = art.crop(box)
    if mode == 'panel':
        bg = ImageOps.fit(art, (W, H), Image.LANCZOS, centering=(.5, .5)).filter(ImageFilter.GaussianBlur(26))
        bg = ImageEnhance.Brightness(bg).enhance(.6).convert('RGBA')
        p = art.copy(); s = scale or max(W / p.width, min(1.6 * W / p.width, (H - 200) / p.height))   # assez grand, en gardant le haut libre
        p = p.resize((round(p.width * s), round(p.height * s)), Image.LANCZOS).convert('RGBA')
        x0 = int((p.width - W) * focus); p = p.crop((x0, 0, x0 + W, p.height))
        y = H - p.height - 40
        fade = Image.new('L', p.size, 255); fd = ImageDraw.Draw(fade)
        for i in range(40): fd.line((0, i, p.width, i), fill=int(255 * i / 40))
        p.putalpha(fade)
        canvas = bg; canvas.alpha_composite(p, (0, y))
        d = ImageDraw.Draw(canvas)
        if game:
            f = fit_font(d, game, FB, 34, W - 60); tw = d.textlength(game, font=f)
            shadow_text(d, ((W - tw) / 2, 88), game, f, (255, 255, 255, 245))
        if name:
            f = fit_font(d, name, FB, 40, W - 60); tw = d.textlength(name, font=f)
            shadow_text(d, ((W - tw) / 2, 140), name, f, (255, 236, 190, 255))
    else:
        s = max(W / art.width, H / art.height)
        art = art.resize((max(W, round(art.width * s)), max(H, round(art.height * s))), Image.LANCZOS)
        x0 = int((art.width - W) * focus); y0 = int((art.height - H) * vfocus)
        canvas = art.crop((x0, y0, x0 + W, y0 + H)).convert('RGBA')
        g = Image.new('L', (1, H))
        for y in range(H):
            v = max(0, (y - H * .58) / (H * .42)) ** 1.3 * 225 + max(0, (H * .14 - y) / (H * .14)) * 150
            g.putpixel((0, y), int(min(255, v)))
        canvas = Image.alpha_composite(canvas, Image.merge('RGBA', [Image.new('L', (W, H), 0)] * 3 + [g.resize((W, H))]))
        d = ImageDraw.Draw(canvas)
        f = fit_font(d, game, FB, 30, W - 80); tw = d.textlength(game, font=f)
        shadow_text(d, ((W - tw) / 2, 78), game, f, (255, 255, 255, 240))
        size = 46
        while True:
            fn = ImageFont.truetype(FB, size)
            lines = gen_pack.wrap(d, name, fn, W - 60)
            if (len(lines) <= 2 and all(d.textlength(l, font=fn) <= W - 60 for l in lines)) or size <= 24: break
            size -= 2
        lh = int(size * 1.12); y = H - 120 - lh * len(lines)
        for i, l in enumerate(lines):
            tw = d.textlength(l, font=fn); shadow_text(d, ((W - tw) / 2, y + i * lh), l, fn, (255, 236, 190, 255))
        f2 = ImageFont.truetype(FS, 20); t = 'BOOSTER PACK'; tw = d.textlength(t, font=f2)
        d.text(((W - tw) / 2, H - 78), t, font=f2, fill=(255, 255, 255, 210))
    # bandes serties et reflet, comme les autres sachets
    d = ImageDraw.Draw(canvas)
    for x in range(0, W, 5):
        for y0, y1 in ((0, gen_pack.CR), (H - gen_pack.CR, H)):
            d.line((x, y0, x, y1), fill=(255, 255, 255, 34), width=2)
    gl = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(gl)
    for i in range(W + H):
        v = max(0, 1 - abs(i - (W + H) * .32) / 90) * 45 + max(0, 1 - abs(i - (W + H) * .62) / 40) * 28
        if v > 0: gd.line((i, 0, i - H, H), fill=int(v), width=2)
    canvas = Image.alpha_composite(canvas, Image.merge('RGBA', (Image.new('L', (W, H), 255),) * 3 + (gl,)))
    m = gen_pack.mask(); ImageDraw.Draw(m).ellipse((W / 2 - 16, 30, W / 2 + 16, 62), fill=0)   # trou de suspension
    canvas.putalpha(m)
    canvas.save(out, quality=88, method=6)


if __name__ == '__main__':
    a = sys.argv[1:]
    make(a[0], a[1], a[2], a[3], a[4] if len(a) > 4 else 'cover', float(a[5]) if len(a) > 5 else .5,
         tuple(int(v) for v in a[6].split(',')) if len(a) > 6 and a[6] else None, scale=float(a[7]) if len(a) > 7 else None)
