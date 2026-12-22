"""Décors de la boutique à l'aube, en plein jour et au couchant, repeints à partir des décors de nuit de Norah.
usage : python3 gen_lumiere.py DOSSIER [tenue ...]   (DOSSIER contient fond-boutique-pc.png, fond-boutique-<tenue>-tel.png… ; tenue de base = "base")
Sortie : images/lumiere/<tenue>-<phase>-<pc|tel>.webp. La nuit, ce sont les décors d'origine (images/boutique-*.webp).

Le ciel derrière les vitraux est remplacé (plombs, bougies et guirlandes gardés), puis la lumière des fenêtres se répand dans la pièce.
       python3 gen_lumiere.py DOSSIER --voir [tenue ...]   vérifie le cadrage : contours des fenêtres dessinés sur le décor, dans DOSSIER/voir-<tenue>-<pc|tel>.png
Nouvelle tenue (décor de nuit seulement) : lancer --voir ; si le dessin reprend le cadrage d'un décor existant, rien à régler ; sinon ajouter ses fenêtres dans PLANS (clé "<tenue>-pc" ou "<tenue>-tel").
Le ciel de nuit doit être bleu ou violet, sans feu d'artifice. Paysage détaillé dehors : une ligne dans SCENES. Sans ces images : nolum:1 dans SKINS."""
import glob, os, re, sys
import cv2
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
    "lunaire-tel": dict(sym=864, c=(360, 427, 718, 430, 363), l=(261, 300, 722, 420, 370), r=(432, 328, 34, 40), rl=(260, 335, 21, 32),
                        p=[[(235, 360), (244, 378), (248, 395), (254, 410), (254, 726), (237, 726), (237, 500), (244, 475), (240, 455), (246, 440), (240, 415), (231, 378)],
                           [(387, 322), (393, 350), (380, 358), (365, 382), (372, 350)], [(418, 380), (446, 380), (432, 402)], [(289, 345), (297, 382), (284, 362)]],
                        lune=(448, 430, 494, 482)),
    # une seule fenêtre : vitraux latéraux et rosaces latérales hors de l'image
    "lapin-tel": dict(sym=864, c=(322, 425, 736, 338, 256), l=(-60, -40, 700, 330, 270), r=(432, 214, 53, 47), rl=(-60, 240, 10, 10),
                      p=[[(-60, 300), (-50, 300), (-50, 400)], [(365, 206), (347, 226), (335, 252), (327, 282), (345, 260), (372, 243)], [(414, 272), (450, 272), (432, 304)]],
                      lune=(460, 340, 522, 408)),
    "pilier-tel": dict(sym=864, c=(317, 425, 777, 372, 278), l=(191, 235, 436, 330, 287), r=(432, 233, 55, 51), rl=(190, 247, 22, 38),
                       p=[[(158, 300), (182, 330), (182, 440), (158, 400)], [(365, 226), (345, 248), (332, 275), (323, 305), (342, 282), (370, 266)], [(414, 294), (450, 294), (432, 328)]],
                       lune=(462, 372, 526, 442)),
    "exorciste-tel": dict(sym=864, c=(317, 425, 757, 352, 258), l=(191, 235, 416, 310, 267), r=(432, 215, 55, 49), rl=(190, 229, 22, 36),
                          p=[[(158, 280), (182, 310), (182, 420), (158, 380)], [(365, 208), (345, 230), (332, 257), (323, 287), (342, 264), (370, 248)], [(414, 276), (450, 276), (432, 310)]],
                          lune=(462, 346, 526, 418)),
    "gala-tel": dict(sym=864, c=(324, 425, 730, 338, 256), l=(205, 244, 420, 312, 259), r=(432, 214, 52, 47), rl=(202, 224, 22, 38),
                     p=[[(167, 272), (189, 309), (189, 392), (167, 345)], [(367, 209), (343, 236), (328, 278), (349, 257), (374, 245)], [(412, 274), (452, 274), (432, 309)]],
                     lune=(458, 340, 522, 408)),
}
# Paysage détaillé derrière les vitraux (arbres, monuments…) : il est rééclairé au lieu d'être réduit à une silhouette.
# (x0, x1, haut, bas) : colonne de ciel vide, à lire entre ces hauteurs ; le paysage commence sous « haut » ; seuils d'écart au ciel, si besoin
SCENES = {"lapin-pc": (683, 694, 300, 372), "lapin-tel": (453, 463, 535, 640), "pilier-pc": (683, 694, 298, 352), "pilier-tel": (453, 463, 495, 625),
          "gala-pc": (624, 632, 272, 360, .06, .13), "gala-tel": (449, 482, 470, 598, .07, .14),
          "lunaire-pc": (686, 692, 262, 372), "lunaire-tel": (444, 451, 530, 622),
          "exorciste-pc": (683, 690, 300, 352), "exorciste-tel": (453, 463, 478, 630)}
# feux d'artifice, invisibles en plein jour : rectangles de ciel à vider
FEUX = {"gala-pc": [(596, 225, 668, 275), (623, 225, 668, 304), (678, 215, 752, 374), (478, 235, 530, 305), (815, 235, 868, 345)],
        "gala-tel": [(330, 385, 418, 474), (377, 385, 418, 568), (446, 440, 535, 510), (446, 440, 491, 592), (446, 580, 468, 600)]}
# plombs dorés (clairs) du vitrail central : x des montants, y des traverses, y des losanges ; au-dessus de « haut », ils sont trouvés à leur couleur
DORES = {"gala-tel": dict(x=(333, 374, 415, 448, 488, 530), y=(420, 496, 571, 648, 719), los=((374, 488), (420, 571, 648)), haut=388)}
CLAIR = {"gala-tel": .3}             # pièce déjà claire (marbre) : part de l'éclaircissement à garder
plan_of = lambda skin, fmt: f"{skin}-{fmt}" if f"{skin}-{fmt}" in PLANS else fmt
# ciel : couleurs du haut à l'horizon ; soleil : (couleur, force) ; piece : multiplicateur R, V, B et relèvement des ombres ; jour : couleur et force de la lumière qui entre
PHASES = {
    "aube": dict(ciel=[(98, 112, 176), (186, 146, 186), (244, 176, 158), (255, 214, 160)], soleil=((255, 226, 170), .45), piece=((1.42, 1.18, 1.26), .024), jour=((255, 188, 172), .42), rais=.20, verre=1.75, vue=(3.0, 2.6, 2.1)),
    "jour": dict(ciel=[(88, 146, 206), (126, 178, 222), (176, 208, 230), (222, 230, 228)], soleil=((255, 255, 240), .10), piece=((1.72, 1.86, 1.78), .05), jour=((226, 236, 240), .46), rais=.26, verre=2.05, vue=(2.9, 3.5, 2.5)),
    "couchant": dict(ciel=[(92, 72, 134), (190, 92, 112), (244, 130, 78), (255, 196, 96)], soleil=((255, 214, 120), .55), piece=((1.62, 1.16, .86), .018), jour=((255, 146, 74), .50), rais=.28, verre=1.75, vue=(2.9, 1.8, 1.1)),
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


def dores(src, P, D):
    """masque des plombs dorés du vitrail central"""
    a = f32(src); chaud = smooth(a[..., 0] - a[..., 2], .0, .06); l = img(lum(a))
    fin = f32(ImageChops.subtract(l, l.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(7))))
    m = Image.new("L", src.size); d = ImageDraw.Draw(m); x0, x1, bas, _, haut = P["c"]
    for x in D["x"]: d.line((x, D["haut"], x, bas), fill=255, width=7)
    for y in D["y"]: d.line((x0, y, P["sym"] - x0, y), fill=255, width=7)
    for x in D["los"][0]:
        for y in D["los"][1]: d.line([(x, y - 13), (x + 9, y), (x, y + 13), (x - 9, y), (x, y - 13)], fill=255, width=6)
    yy = np.arange(src.height)[:, None]
    m = chaud * np.where(yy < D["haut"], smooth(fin, .03, .09), f32(m)).astype(np.float32)
    a0, b0, a1, b1 = P["lune"]                                         # le bord de la lune n'est pas un plomb
    m[b0:b1, a0:a1] *= np.abs(np.arange(a0, a1)[:, None] - np.array(D["x"])).min(1) < 5
    return m


def scene(src, P, S, feux=(), dore=None):
    """paysage sans les plombs, et sa présence (0 = ciel, 1 = paysage), d'après l'écart à la couleur du ciel de la même hauteur"""
    a = np.asarray(src); l = (lum(f32(src)) * 255).astype(np.uint8); w = max(5, round((P["c"][1] - P["c"][0]) * .07)) | 1
    trou = cv2.morphologyEx(l, cv2.MORPH_CLOSE, np.ones((w, w), np.uint8)).astype(int) - l
    plomb = cv2.dilate(((trou > 14) & (l < 36)).astype(np.uint8), np.ones((3, 3), np.uint8))
    if dore is not None: plomb |= cv2.dilate((dore > .25).astype(np.uint8), np.ones((5, 5), np.uint8))
    x0, x1, bas, _, haut = P["c"]; zone = np.s_[haut:bas, :]; b = a.copy(); b[zone] = cv2.inpaint(a[zone], plomb[zone], 3, cv2.INPAINT_TELEA)
    b = b.astype(np.float32) / 255; ys = np.arange(S[2] - 20, S[3]); ref = np.median(b[ys][:, S[0]:S[1]], 1)
    ref = np.stack([np.convolve(np.pad(ref[:, i], 7, "edge"), np.ones(15) / 15, "valid") for i in range(3)], 1)
    yy = np.arange(len(b)); ciel = np.stack([np.interp(yy, ys, ref[:, i]) for i in range(3)], 1)[:, None]
    m = smooth(np.abs(b - ciel).max(-1), *(S[4:] or (.035, .085))) * smooth(yy, S[2] - 8, S[2] + 4)[:, None]
    m = np.maximum(m, smooth(yy, S[3] + (bas - S[3]) * .25, S[3] + (bas - S[3]) * .5)[:, None])     # tout en bas : plus de ciel
    for a0, b0, a1, b1 in feux: m[b0:b1, a0:a1] = 0
    return b, f32(img(m).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(.6)))[..., None]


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
    src = Image.open(f"{folder}/fond-boutique-{'' if skin == 'base' else skin + '-'}{fmt}.png").convert("RGB"); P = PLANS[plan_of(skin, fmt)]
    if skin == "lunaire":                                              # la lune passe sur un plomb et l'efface : on reprend le vitrail voisin
        x0, y0, x1, y1 = P["lune"]; b = np.array(src); b[y0:y1, x0:x1] = b[y0:y1, P["sym"] - np.arange(x0, x1)]; src = Image.fromarray(b)
    a = f32(src)
    c, o = shapes(P, src.size); l = lum(a); cold = smooth(a[..., 2] - a[..., 0], .0, .06)
    glass = smooth((l + f32(img(l).filter(ImageFilter.MinFilter(3)))) / 2, .08, .165); k = max(3, round((P["c"][1] - P["c"][0]) * .1) * 2 + 1)
    soft = lambda m: f32(m.filter(ImageFilter.GaussianBlur(.6)))
    if skin == "nouvelan":                                             # feu d'artifice des vitraux latéraux : du verre, malgré ses couleurs chaudes
        d = P["l"]; m = Image.new("L", src.size); q = ImageDraw.Draw(m)
        for x0, x1 in ((d[0], d[1]), (P["sym"] - d[1], P["sym"] - d[0])): q.rectangle((x0, d[4], x1, d[3] + (d[2] - d[3]) * .42), fill=255)
        cold = np.maximum(cold, f32(m))
    feux = FEUX.get(f"{skin}-{fmt}", ()); dore = dores(src, P, DORES[f"{skin}-{fmt}"]) if f"{skin}-{fmt}" in DORES else None
    if dore is not None: glass = glass * (1 - dore)
    elif feux:                                                         # la lueur des feux éclaircit les plombs : ceux du décor habituel, au même cadrage
        b = lum(f32(Image.open(f"{folder}/fond-boutique-{fmt}.png").convert("RGB")))
        b = smooth((b + f32(img(b).filter(ImageFilter.MinFilter(3)))) / 2, .08, .165)
    for x0, y0, x1, y1 in feux:
        cold[y0:y1, x0:x1] = 1
        if dore is None: glass[y0:y1, x0:x1] = b[y0:y1, x0:x1]
    A = np.maximum(soft(c) * glass, soft(o) * glass * cold)            # le verre
    lat = Image.new("L", src.size); d = ImageDraw.Draw(lat)            # vitraux latéraux : du ciel aussi, rosaces et petits verres : colorés
    for poly in (arch(*P["l"]), P["p"][0]):
        d.polygon(poly, fill=255); d.polygon([(P["sym"] - x, y) for x, y in poly], fill=255)
    ciel = np.maximum(soft(c.filter(ImageFilter.MinFilter(k))), soft(lat.filter(ImageFilter.MinFilter(max(3, k - 4)))))
    S = SCENES.get(f"{skin}-{fmt}"); t = np.ones_like(l) if feux else paysage(skin, fmt, src, P, folder)
    if S: vue, la = scene(src, P, S, feux, dore); t = 1 + (t - 1) * (1 - smooth(np.arange(len(t)), S[2] - 30, S[2]))[:, None]
    W = img(A); H, w = l.shape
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
        if S:                                                          # paysage rééclairé, un peu fondu dans la brume de l'horizon
            q = (1 - np.exp(-vue * np.array(F["vue"], np.float32))); q = q + (np.array(F["ciel"][3]) / 255 - q) * .16
            view = view + (q - view) * la
        light, amt = np.array(F["jour"][0], np.float32) / 255, F["jour"][1]
        stain = np.clip(a * F["verre"], 0, 1); stain = stain + (light - stain) * .22
        pane = stain + (view - stain) * ciel[..., None]
        mul, lift = F["piece"]; k = CLAIR.get(f"{skin}-{fmt}", 1); teinte = np.array(mul, np.float32); teinte /= lum(teinte)
        mul, lift = teinte * (1 + (lum(np.array(mul, np.float32)) - 1) * k), lift * k
        room = a * np.array(mul, np.float32) + lift; room = 1 - (1 - np.clip(room, 0, 1)) * (1 - light * (((far * .55 + near * .35) * amt + R * F["rais"] * .5) * k)[..., None])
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
