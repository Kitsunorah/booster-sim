"""Décors de la boutique à l'aube, en plein jour et au couchant, repeints à partir des décors de nuit de Norah.
usage : python3 gen_lumiere.py DOSSIER [tenue ...]   (DOSSIER contient fond-boutique-pc.png, fond-boutique-<tenue>-tel.png… ; tenue de base = "base")
Sortie : images/lumiere/<tenue>-<phase>-<pc|tel>.webp. La nuit, ce sont les décors d'origine (images/boutique-*.webp).

Le ciel derrière les vitraux est remplacé (plombs, bougies et guirlandes gardés), puis la lumière des fenêtres se répand dans la pièce.
       python3 gen_lumiere.py DOSSIER --voir [tenue ...]   vérifie le cadrage : contours des fenêtres dessinés sur le décor, dans DOSSIER/voir-<tenue>-<pc|tel>.png
Nouvelle tenue (décor de nuit seulement) : lancer --voir ; si le dessin reprend le cadrage d'un décor existant, rien à régler ; sinon ajouter ses fenêtres dans PLANS (clé "<tenue>-pc" ou "<tenue>-tel").
Le ciel de nuit doit être bleu ou violet, sans feu d'artifice ni gros objet devant les vitraux du milieu. Sans ces images : nolum:1 dans SKINS."""
import glob, os, re, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
# Fenêtres, en pixels de l'original. sym : x + x' de la symétrie ; c : vitrail central gauche, l : vitrail latéral gauche (x0, x1, bas, naissance de l'arc, haut) ;
# r, rl : rosaces (cx, cy, rx, ry) ; p : autres verres ; lune : zone à effacer
PLANS = {
    "pc": dict(sym=1345, c=(595, 667, 460, 202, 139), l=(485, 527, 466, 195, 143), r=(672.5, 105, 37, 37), rl=(482, 111, 23, 29),
               p=[[(474, 186), (470, 172), (463, 148), (455, 130), (449, 140), (456, 165), (460, 182), (466, 195), (458, 215), (459, 232), (452, 262), (452, 468), (475, 465)],
                  [(626, 100), (601, 153), (630, 129), (627, 116)], [(660, 150), (685, 150), (672.5, 176)], [(513, 117), (525, 152), (508, 135)], [(475, 143), (490, 147), (482, 162)]],
               lune=(688, 198, 738, 246)),
    "tel": dict(sym=755, c=(277, 370, 839, 383, 281), l=(167, 205, 482, 346, 292), r=(377.5, 234, 47, 47), rl=(167, 247, 18, 38),
                p=[[(140, 310), (154, 330), (157, 350), (157, 448), (141, 448)], [(317, 220), (285, 292), (322, 262)], [(360, 302), (395, 302), (377.5, 336)], [(192, 262), (203, 305), (188, 285)]],
                lune=(400, 380, 460, 456)),
    "velvet-tel": dict(sym=864, c=(364, 427, 797, 337, 267), l=(266, 304, 798, 330, 273), r=(432, 232, 33, 33), rl=(265, 237, 20, 31),
                       p=[[(240, 268), (250, 285), (259, 310), (259, 798), (245, 798), (244, 530), (253, 500), (250, 430), (240, 410), (232, 385), (235, 330)],
                          [(391, 226), (374, 282), (397, 262)], [(420, 284), (444, 284), (432, 305)], [(291, 250), (300, 285), (287, 268)]],
                       lune=(450, 384, 492, 442)),
    "nouvelan-tel": dict(sym=863, c=(343, 427, 734, 386, 307), l=(221, 270, 740, 386, 322), r=(431.5, 268, 44, 44), rl=(220, 268, 28, 37),
                         p=[[(180, 305), (192, 318), (207, 365), (207, 390), (180, 368)], [(377, 272), (344, 338), (388, 310)], [(418, 324), (446, 324), (432, 354)], [(253, 290), (268, 330), (250, 312)]],
                         lune=(454, 384, 502, 442)),
}
plan_of = lambda skin, fmt: f"{skin}-{fmt}" if f"{skin}-{fmt}" in PLANS else fmt
# ciel : couleurs du haut à l'horizon ; soleil : (couleur, force) ; piece : multiplicateur R, V, B et relèvement des ombres ; jour : couleur et force de la lumière qui entre
PHASES = {
    "aube": dict(ciel=[(98, 112, 176), (186, 146, 186), (244, 176, 158), (255, 214, 160)], soleil=((255, 226, 170), .45), piece=((1.42, 1.18, 1.26), .024), jour=((255, 188, 172), .42), rais=.20, verre=1.75),
    "jour": dict(ciel=[(88, 146, 206), (126, 178, 222), (176, 208, 230), (222, 230, 228)], soleil=((255, 255, 240), .10), piece=((1.72, 1.86, 1.78), .05), jour=((226, 236, 240), .46), rais=.26, verre=2.05),
    "couchant": dict(ciel=[(92, 72, 134), (190, 92, 112), (244, 130, 78), (255, 196, 96)], soleil=((255, 214, 120), .55), piece=((1.62, 1.16, .86), .018), jour=((255, 146, 74), .50), rais=.28, verre=1.75),
}
f32 = lambda im: np.asarray(im, np.float32) / 255
img = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def lum(a):
    return a @ np.array([.3, .5, .2], np.float32)


def arch(x0, x1, bas, nais, haut):
    w, h, m = x1 - x0, nais - haut, (x0 + x1) / 2
    left = [(x0, bas), (x0, nais), (x0 + .04 * w, nais - .3 * h), (x0 + .15 * w, nais - .58 * h), (x0 + .32 * w, nais - .84 * h)]
    return left + [(m, haut)] + [(2 * m - x, y) for x, y in left[::-1]]


def shapes(P, size):
    """centre (vitraux du milieu), verres (tout le reste) : masques L"""
    c, o = Image.new("L", size), Image.new("L", size)
    dc, do = ImageDraw.Draw(c), ImageDraw.Draw(o)
    mir = lambda pts: [(P["sym"] - x, y) for x, y in pts]
    for poly, d in [(arch(*P["c"]), dc), (arch(*P["l"]), do)] + [(p, do) for p in P["p"]]:
        d.polygon(poly, fill=255); d.polygon(mir(poly), fill=255)
    for cx, cy, rx, ry in (P["r"], P["rl"], (P["sym"] - P["rl"][0],) + P["rl"][1:]):
        do.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=255)
    return c, o


def relief(src, P):
    """éclat du paysage par rapport au ciel de la même hauteur : 1 = ciel, moins = toits, plus = nuages"""
    # plombs bouchés, puis étoiles, lune et fenêtres allumées effacées
    l = f32(img(lum(f32(src))).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(13)).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1.3)))
    x0, x1, bas, _, haut = P["c"]; m = round(.14 * (x1 - x0))
    cols = np.r_[x0 + m:x1 - m, round(P["sym"] - x1) + m:round(P["sym"] - x0) - m]
    ref = np.array([np.percentile(l[y, cols], 72) for y in range(haut + 45, bas - 8)])
    ref = np.convolve(np.pad(ref, 20, "edge"), np.ones(41) / 41, "valid")
    ys = np.arange(l.shape[0]); t = l / np.interp(ys, np.arange(haut + 45, bas - 8), ref)[:, None]
    a, b, c, d = P["lune"]; m = Image.new("L", src.size); ImageDraw.Draw(m).rectangle((a, b, c, d), fill=255)
    m = f32(m.filter(ImageFilter.GaussianBlur(5))); miroir = t[:, np.clip(P["sym"] - np.arange(t.shape[1]), 0, t.shape[1] - 1)]
    t = t + (miroir - t) * m                                           # à la place de la lune : le ciel du vitrail voisin
    haut_ciel = np.interp(ys, (haut, haut + (bas - haut) * .45), (.25, 1))[:, None]
    return np.clip(1 + (t - 1) * haut_ciel, .3, 1.16)


def paysage(skin, fmt, src, P, folder):
    if skin != "nouvelan": return relief(src, P)
    # feu d'artifice : on reprend le paysage du décor habituel, recalé sur ces fenêtres
    B = PLANS["pc"]; t = relief(Image.open(f"{folder}/fond-boutique-pc.png").convert("RGB"), B)
    if fmt == "pc": return t
    sx = (B["c"][1] - B["c"][0]) / (P["c"][1] - P["c"][0]); sy = (B["c"][2] - B["c"][4]) / (P["c"][2] - P["c"][4])
    im = Image.fromarray(t).transform(src.size, Image.AFFINE, (sx, 0, B["sym"] / 2 - sx * P["sym"] / 2, 0, sy, B["c"][2] - sy * P["c"][2]), Image.BILINEAR)
    t = np.asarray(im).copy(); t[t == 0] = 1
    return t


def rays(mask, P):
    """rais de lumière : la forme des vitraux s'étire vers le comptoir depuis un point placé au-dessus d'eux"""
    w, h = mask.width // 4, mask.height // 4; small = mask.resize((w, h), Image.BILINEAR)
    x0, x1, bas, _, haut = P["c"]; ox, oy = (P["sym"] / 2 - (x1 - x0) * 1.2) / 4, (haut - (bas - haut) * .9) / 4
    acc = np.zeros((h, w), np.float32); n = 40
    for i in range(n):
        z = 1 + i / n * .85
        acc += f32(small.transform((w, h), Image.AFFINE, (1 / z, 0, ox - ox / z, 0, 1 / z, oy - oy / z), Image.BILINEAR)) * (1 - i / n)
    return f32(img(acc / acc.max()).filter(ImageFilter.GaussianBlur(3)).resize(mask.size, Image.BICUBIC))


def paint(skin, fmt, folder):
    src = Image.open(f"{folder}/fond-boutique-{'' if skin == 'base' else skin + '-'}{fmt}.png").convert("RGB"); a = f32(src); P = PLANS[plan_of(skin, fmt)]
    c, o = shapes(P, src.size); l = lum(a); cold = smooth(a[..., 2] - a[..., 0], .0, .06)
    glass = smooth((l + f32(img(l).filter(ImageFilter.MinFilter(3)))) / 2, .08, .165); k = max(3, round((P["c"][1] - P["c"][0]) * .1) * 2 + 1)
    soft = lambda m: f32(m.filter(ImageFilter.GaussianBlur(.6)))
    if skin == "nouvelan":                                             # feu d'artifice des vitraux latéraux : du verre, malgré ses couleurs chaudes
        d = P["l"]; m = Image.new("L", src.size); q = ImageDraw.Draw(m)
        for x0, x1 in ((d[0], d[1]), (P["sym"] - d[1], P["sym"] - d[0])): q.rectangle((x0, d[4], x1, d[3] + (d[2] - d[3]) * .42), fill=255)
        cold = np.maximum(cold, f32(m))
    A = np.maximum(soft(c) * glass, soft(o) * glass * cold)            # le verre
    lat = Image.new("L", src.size); d = ImageDraw.Draw(lat)            # vitraux latéraux : du ciel aussi, rosaces et petits verres : colorés
    for poly in (arch(*P["l"]), P["p"][0]):
        d.polygon(poly, fill=255); d.polygon([(P["sym"] - x, y) for x, y in poly], fill=255)
    ciel = np.maximum(soft(c.filter(ImageFilter.MinFilter(k))), soft(lat.filter(ImageFilter.MinFilter(max(3, k - 4)))))
    t = paysage(skin, fmt, src, P, folder); W = img(A); H, w = l.shape
    near = f32(W.resize((w // 4, H // 4)).filter(ImageFilter.GaussianBlur(w / 130)).resize(src.size, Image.BICUBIC))
    far = f32(W.resize((w // 4, H // 4)).filter(ImageFilter.GaussianBlur(w / 28)).resize(src.size, Image.BICUBIC))
    R = rays(ImageChops.multiply(c, W), P)
    x0, x1, bas, _, haut = P["c"]; yy, xx = np.mgrid[0:H, 0:w].astype(np.float32); v = np.clip((yy - haut) / ((bas - haut) * .8), 0, 1)
    out = {}
    for name, F in PHASES.items():
        sky = np.stack([np.interp(v, np.linspace(0, 1, 4), [q[i] / 255 for q in F["ciel"]]) for i in range(3)], -1)
        sun, s = F["soleil"]; g = np.exp(-(((xx - P["sym"] / 2 - (x1 - x0) * .3) / (x1 - x0)) ** 2 + ((yy - haut - (bas - haut) * .66) / (x1 - x0)) ** 2))[..., None]
        sky = sky + (np.array(sun) / 255 - sky) * g * s
        tt = t[..., None]; roof = np.array(F["ciel"][0]) / 255 * .62                      # toits : teinte du haut du ciel, assombrie
        view = np.where(tt < 1, roof + (sky - roof) * smooth(tt, .42, .97), sky + (1 - sky) * (tt - 1) * 1.6)
        light, amt = np.array(F["jour"][0], np.float32) / 255, F["jour"][1]
        stain = np.clip(a * F["verre"], 0, 1); stain = stain + (light - stain) * .22
        pane = stain + (view - stain) * ciel[..., None]
        mul, lift = F["piece"]
        room = a * np.array(mul, np.float32) + lift; room = 1 - (1 - np.clip(room, 0, 1)) * (1 - light * ((far * .55 + near * .35) * amt + R * F["rais"] * .5)[..., None])
        out[name] = img(room + (pane - room) * A[..., None])
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    folder, only = sys.argv[1], [x for x in sys.argv[2:] if x != "--voir"]; dst = os.path.join(HERE, "images", "lumiere"); os.makedirs(dst, exist_ok=True)
    for p in sorted(glob.glob(f"{folder}/fond-boutique-*.png")):
        skin, fmt = re.search(r"fond-boutique-(?:(.+)-)?(pc|tel)\.png$", p).groups(); skin = skin or "base"
        if only and skin not in only: continue
        if "--voir" in sys.argv:
            im = Image.open(p).convert("RGB"); edge = ImageChops.lighter(*shapes(PLANS[plan_of(skin, fmt)], im.size)).filter(ImageFilter.FIND_EDGES)
            im.paste((0, 255, 90), mask=edge); im.save(f"{folder}/voir-{skin}-{fmt}.png"); print(f"{folder}/voir-{skin}-{fmt}.png", im.size); continue
        for name, im in paint(skin, fmt, folder).items():
            f = f"{dst}/{skin}-{name}-{fmt}.webp"; im.save(f, quality=84, method=6); print(os.path.relpath(f, HERE), os.path.getsize(f) // 1024, "Ko")
