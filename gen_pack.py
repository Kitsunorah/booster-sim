#!/usr/bin/env python3
"""Sachet de booster improvisé à partir de l'image officielle du set (boîte).
usage: gen_pack.py IMG OUT.webp "LIGNE DU HAUT" "Nom du set" "BOOSTER PACK"
"""
import sys, math
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont, ImageOps, ImageStat

W, H = 511, 1010
CR = 34              # hauteur des bandes serties
FB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
FS = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'

def mask():
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((0, 6, W - 1, H - 7), 18, fill=255)
    # dents de scie en haut et en bas
    t = 12
    for x in range(0, W + t, t):
        d.polygon([(x, 0), (x + t / 2, 7), (x + t, 0)], fill=0)
        d.polygon([(x, H), (x + t / 2, H - 7), (x + t, H)], fill=0)
    d.rectangle((0, 0, W, 4), fill=0); d.rectangle((0, H - 5, W, H), fill=0)
    return m

def dominant(im):
    s = im.convert('RGB').resize((40, 40))
    px = [p for p, a in zip(s.get_flattened_data(), im.convert('RGBA').resize((40, 40)).getchannel('A').get_flattened_data()) if a > 128]
    best, score = (90, 60, 160), -1
    for p in px:
        mx, mn = max(p), min(p)
        sat = (mx - mn) / (mx + 1)
        sc = sat * (0.4 + mx / 255)
        if sc > score and 40 < mx < 245: best, score = p, sc
    return best

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def main(src, out, top, name, bottom, *cards):
    art = Image.open(src).convert('RGBA')
    bb = art.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()
    if bb: art = art.crop(bb)
    col = dominant(art)
    # fond : image agrandie, floutée, saturée
    flat = Image.new('RGB', art.size, col); flat.paste(art, (0, 0), art)
    bg = ImageOps.fit(flat, (W, H), Image.LANCZOS, centering=(0.5, 0.35))
    bg = bg.filter(ImageFilter.GaussianBlur(22))
    bg = ImageEnhance.Color(bg).enhance(1.5)
    bg = ImageEnhance.Brightness(bg).enhance(0.72)
    tint = Image.new('RGB', (W, H), col)
    bg = Image.blend(bg, tint, 0.28)
    canvas = bg.convert('RGBA')
    d = ImageDraw.Draw(canvas)
    # bandes serties (stries verticales)
    dark = tuple(int(c * 0.45) for c in col)
    for y0 in (0, H - CR - 40):
        d.rectangle((0, y0, W, y0 + CR + 40), fill=dark + (255,))
    for x in range(0, W, 5):
        for y0, y1 in ((0, CR), (H - CR, H)):
            d.line((x, y0, x, y1), fill=(255, 255, 255, 38), width=2)
    # texte du haut
    f = ImageFont.truetype(FB, 30)
    tw = d.textlength(top, font=f)
    d.text(((W - tw) / 2, CR + 2), top, font=f, fill=(255, 255, 255, 245))
    # illustration : la boîte, avec ombre
    maxw, maxh = (W - 56, 400) if cards else (W - 56, 520)
    a = art.copy(); a.thumbnail((maxw, maxh), Image.LANCZOS)
    ax, ay = (W - a.width) // 2, 92 + (maxh - a.height) // 2
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 170), (ax + 6, ay + 14), a.getchannel('A'))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    canvas = Image.alpha_composite(canvas, sh)
    canvas.alpha_composite(a, (ax, ay))
    # éventail de cartes du set
    cs = []
    for c in cards[:3]:
        try:
            im = Image.open(c).convert('RGBA'); im.thumbnail((170, 240), Image.LANCZOS)
            if im.width > im.height: im = im.rotate(90, expand=True); im.thumbnail((170, 240))
            cs.append(im)
        except Exception: pass
    if cs:
        angs = {1: [0], 2: [-8, 8], 3: [-14, 0, 14]}[len(cs)]
        offs = {1: [0], 2: [-70, 70], 3: [-125, 0, 125]}[len(cs)]
        order = [0, 2, 1] if len(cs) == 3 else list(range(len(cs)))
        cy = ay + a.height + 115
        for i in order:
            im = cs[i]
            fr = Image.new('RGBA', (im.width + 8, im.height + 8), (255, 255, 255, 255)); fr.alpha_composite(im, (4, 4))
            r = fr.rotate(-angs[i], expand=True, resample=Image.BICUBIC)
            x = W // 2 + offs[i] - r.width // 2; y = cy - r.height // 2 + (abs(angs[i]) * 2)
            sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (x + 5, y + 10), r.getchannel('A'))
            canvas = Image.alpha_composite(canvas, sh.filter(ImageFilter.GaussianBlur(8)))
            canvas.alpha_composite(r, (x, y))
    d = ImageDraw.Draw(canvas)
    # nom du set
    size = 44
    while True:
        fn = ImageFont.truetype(FB, size)
        lines = wrap(d, name, fn, W - 60)
        if (len(lines) <= 3 and all(d.textlength(l, font=fn) <= W - 60 for l in lines)) or size <= 22: break
        size -= 2
    lh = int(size * 1.12)
    y = H - CR - 40 - 30 - lh * len(lines) - 14
    plate = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(plate).rounded_rectangle((22, y - 16, W - 22, y + lh * len(lines) + 12), 16, fill=(0, 0, 0, 120))
    canvas = Image.alpha_composite(canvas, plate)
    d = ImageDraw.Draw(canvas)
    for i, l in enumerate(lines):
        tw = d.textlength(l, font=fn)
        d.text(((W - tw) / 2 + 2, y + i * lh + 3), l, font=fn, fill=(0, 0, 0, 160))
        d.text(((W - tw) / 2, y + i * lh), l, font=fn, fill=(255, 255, 255, 255))
    fs = ImageFont.truetype(FS, 22)
    tw = d.textlength(bottom, font=fs)
    d.text(((W - tw) / 2, H - CR - 34), bottom, font=fs, fill=(255, 255, 255, 230))
    # reflet métallisé
    gl = Image.new('L', (W, H), 0)
    gd = ImageDraw.Draw(gl)
    for i in range(W + H):
        v = max(0, 1 - abs(i - (W + H) * 0.32) / 90) * 70 + max(0, 1 - abs(i - (W + H) * 0.62) / 40) * 40
        if v > 0: gd.line((i, 0, i - H, H), fill=int(v), width=2)
    canvas = Image.alpha_composite(canvas, Image.merge('RGBA', (Image.new('L', (W, H), 255),) * 3 + (gl,)))
    # bords légèrement plus sombres (volume)
    vg = Image.new('L', (W, H), 0); vd = ImageDraw.Draw(vg)
    for i in range(18): vd.rectangle((i, i, W - 1 - i, H - 1 - i), outline=int(110 * (1 - i / 18)))
    canvas = Image.alpha_composite(canvas, Image.merge('RGBA', (Image.new('L', (W, H), 0),) * 3 + (vg,)))
    canvas.putalpha(Image.composite(mask(), Image.new('L', (W, H), 0), mask()))
    canvas.save(out, quality=84, method=6)

if __name__ == '__main__':
    main(*sys.argv[1:])
