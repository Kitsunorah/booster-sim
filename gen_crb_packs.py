"""Sachets, dos de carte et bannière de CookieRun: Braverse.
Usage : python3 gen_crb_packs.py BS1=698577 [...]  -> packs/crb/<clé>.webp : photo TCGplayer « Booster Pack » (numéro du produit), sans son ombre portée
        python3 gen_crb_packs.py decor             -> images/games/crb.webp (bannière), tirée du sachet packs/crb/BS1.webp
        python3 gen_crb_packs.py dos               -> images/crb-back.webp, dos PROVISOIRE dessiné ici (ce n'est pas le vrai dos du jeu)
        python3 gen_crb_packs.py dos IMAGE         -> images/crb-back.webp d'après une vraie image du dos
Sachets faits : BS1=698577 BS3=698587 BS5=698578 BS8=698573 BS10=705394 BS12=718118. À venir : BS13=736179 (pas encore de photo au 2026-12-25)."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
W, H, Z = 480, 670, 3
if sys.argv[1:] == ['decor']:
    im = Image.open('packs/crb/BS1.webp').convert('RGB')
    im.crop((0, 432, 511, 432 + 258)).resize((480, 242), Image.LANCZOS).save('images/games/crb.webp', quality=88, method=6); sys.exit()
if sys.argv[1:] and sys.argv[1] != 'dos':
    import numpy as np
    from gen_tcgp_pack import fetch
    os.makedirs('packs/crb', exist_ok=True)
    for k, pid in (a.split('=') for a in sys.argv[1:]):
        im = fetch(pid).convert('RGB'); sat = np.asarray(im.convert('HSV'))[..., 1]     # le sachet est coloré jusqu'au bord, l'ombre est grise
        x = np.flatnonzero(np.median(sat, 0) > 60); y = np.flatnonzero(np.median(sat, 1) > 60)
        im.crop((x[0] + 1, y[0] + 1, x[-1], y[-1])).resize((511, 1010), Image.LANCZOS).save(f'packs/crb/{k}.webp', quality=88, method=6); print(k, im.size, x[0], x[-1], y[0], y[-1])
    sys.exit()
if sys.argv[1:] == []: sys.exit(__doc__)
if sys.argv[2:]:
    ImageOps.fit(Image.open(sys.argv[2]).convert('RGB'), (W, H), Image.LANCZOS).save('images/crb-back.webp', quality=90, method=6); sys.exit()
w, h = W * Z, H * Z; cx, cy = w / 2, h / 2
im = Image.new('RGB', (w, h), '#5a2f16'); d = ImageDraw.Draw(im)
d.rounded_rectangle((14 * Z, 14 * Z, w - 14 * Z, h - 14 * Z), 22 * Z, fill='#17408f', outline='#ffd98a', width=4 * Z)
rays = Image.new('L', (w, h), 0); rd = ImageDraw.Draw(rays)
for i in range(16):
    a = i * math.pi / 8; rd.polygon([(cx, cy)] + [(cx + 1.2 * h * math.cos(a + s), cy + 1.2 * h * math.sin(a + s)) for s in (-.1, .1)], fill=80)
m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((18 * Z, 18 * Z, w - 18 * Z, h - 18 * Z), 18 * Z, fill=255)
im.paste('#4fb4ee', (0, 0), Image.composite(rays, Image.new('L', (w, h), 0), m)); d = ImageDraw.Draw(im)
for i in range(26):                                        # perles de sucre
    a = i * 2.39996; r = (178 + 5.6 * i) * Z; x, y = cx + r * math.cos(a) * .72, cy + r * math.sin(a)
    if 34 * Z < x < w - 34 * Z and 34 * Z < y < h - 34 * Z: q = (3 + i % 3 * 2) * Z; d.ellipse((x - q, y - q, x + q, y + q), fill=['#ffd98a', '#ff8fb8', '#ffffff'][i % 3])
R = 148 * Z
sh = Image.new('L', (w, h), 0); ImageDraw.Draw(sh).ellipse((cx - R, cy - R + 12 * Z, cx + R, cy + R + 12 * Z), fill=150)
im.paste('#07153a', (0, 0), sh.filter(ImageFilter.GaussianBlur(10 * Z))); d = ImageDraw.Draw(im)
d.ellipse((cx - R, cy - R, cx + R, cy + R), fill='#a85f24'); d.ellipse((cx - R + 5 * Z, cy - R + 3 * Z, cx + R - 5 * Z, cy + R - 9 * Z), fill='#d08a3f')
pts = [(cx + (124 + 7 * math.cos(14 * t)) * Z * math.cos(t), cy + (124 + 7 * math.cos(14 * t)) * Z * math.sin(t)) for t in (i * math.tau / 720 for i in range(721))]
d.line(pts, fill='#fff6e4', width=6 * Z, joint='curve')     # glaçage
for a, r, s in ((.5, 96, 11), (2.4, 100, 13), (3.7, 92, 10), (5.4, 98, 12), (1.45, 100, 9), (4.6, 104, 9)):
    x, y = cx + r * Z * math.cos(a), cy + r * Z * math.sin(a); s *= Z; d.ellipse((x - s, y - s, x + s, y + s), fill='#5a2f16'); d.ellipse((x - s * .55, y - s * .65, x, y - s * .1), fill='#8a5530')
F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s * Z)
for t, s, y, c in (('COOKIERUN', 34, -14, '#fff6e4'), ('BRAVERSE', 22, 22, '#ffd98a')):
    d.text((cx, cy + y * Z), t, font=F(s), fill=c, anchor='mm', stroke_width=4 * Z, stroke_fill='#5a2f16')
im.resize((W, H), Image.LANCZOS).save('images/crb-back.webp', quality=90, method=6)
