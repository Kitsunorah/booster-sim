"""Découpe la display (images de Norah, même cadrage : ouverte et vide, puis fermée et scellée) en couches superposables.
usage : python3 gen_display.py DOSSIER            (dossier qui contient display-ouverte.png et display-fermee.png)
Sorties dans images/display/, toutes au même cadre (BOX) :
  fond.webp      intérieur de la boîte ;   fronton.webp   panneau du fond, percé pour laisser voir l'illustration du set
  facade.webp    façade et rabats, devant les sachets ;   couvercle.webp   couvercle sans son sceau ;   sceau.webp"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = f"{HERE}/images/display"
SRC = sys.argv[1]
BOX = (186, 50, 967, 816)      # cadre commun (repris en % dans la CSS .dsp)
HINGE = 404                    # pli entre la boîte et le fronton
os.makedirs(OUT, exist_ok=True)


def cutout(name):
    """Retire le fond blanc ; le contour foncé garde son lissage."""
    im = Image.open(f"{SRC}/{name}.png").convert("RGB")
    g = im.convert("L").point(lambda v: 255 if v > 128 else 0)
    ImageDraw.floodfill(g, (2, 2), 77)
    out = g.point(lambda v: 255 if v == 77 else 0)
    band = np.array(out.filter(ImageFilter.MaxFilter(5))) > 0
    a = np.array(im).astype(np.float32)
    dark = np.where(band, np.clip((255 - a.min(2)) / 215, 0, 1), 1)
    rgb = np.where(band[..., None], np.clip(255 - (255 - a) / np.maximum(dark, .05)[..., None], 0, 255), a)
    return np.dstack([rgb, dark * 255]).astype(np.uint8)


def mask(size, *polys, blur=.6):
    m = Image.new("L", (size[0] * 4, size[1] * 4))
    d = ImageDraw.Draw(m)
    for p in polys:
        d.polygon([(x * 4, y * 4) for x, y in p], fill=255)
    return np.array(m.resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) / 255


def save(a, m, name):
    a = a.copy()
    a[..., 3] = (a[..., 3] * m).astype(np.uint8)
    Image.fromarray(a).crop(BOX).save(f"{OUT}/{name}.webp", quality=90, method=6)
    print(name, os.path.getsize(f"{OUT}/{name}.webp") // 1024, "Ko")


op, cl = cutout("display-ouverte"), cutout("display-fermee")
H, W = op.shape[:2]
mir = lambda p: [(1153 - x, y) for x, y in p]
notch = [(265, 604.5), (272, 606.5), (278, 612), (285, 626), (305, 665), (313, 675), (325, 680.5)]     # bord haut de la façade, moitié gauche
rim = notch + mir(notch)[::-1]
facade = [(0, 604)] + rim + [(W, 604), (W, H), (0, H)]
flap = [(180, HINGE), (328, HINGE), (328.5, 402), (258, 578), (196, 605), (180, 605)]
row = np.arange(H)[:, None]
below = np.broadcast_to((row >= HINGE).astype(np.float32), (H, W))

save(op, below, "fond")
save(op, np.maximum(mask((W, H), facade), mask((W, H), flap, mir(flap))) * below, "facade")

# fronton : l'intérieur du cadre doré est percé (rempli depuis le centre jusqu'aux dorures)
f = Image.fromarray(op[..., :3]).filter(ImageFilter.MedianFilter(3))
ref = np.array(f).astype(np.int16)
gold = ((ref[..., 1] > 95) | (ref.max(2) < 72)).astype(np.uint8) * 255
g = Image.fromarray(gold).copy()
gd = ImageDraw.Draw(g)
gd.rectangle((371, 137, 781, 340), outline=255)
ImageDraw.floodfill(g, (576, 240), 77)
hole = g.point(lambda v: 255 if v == 77 else 0).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.7))
save(op, (1 - below) * (1 - np.array(hole).astype(np.float32) / 255), "fronton")

# sceau, puis couvercle : la zone cachée par le sceau est refaite en tirant les lignes d'un bord à l'autre
S = [(600, 120), (670, 130), (720, 155), (770, 198), (850, 218), (900, 248), (930, 300), (940, 370), (970, 440), (990, 530), (982, 590), (940, 655),
     (915, 710), (895, 780), (860, 830), (800, 850), (750, 862), (700, 895), (650, 925), (600, 935), (540, 925), (480, 895), (430, 857), (370, 840),
     (310, 827), (265, 785), (245, 720), (230, 650), (190, 590), (163, 520), (173, 450), (208, 390), (233, 320), (248, 260), (290, 213), (350, 195),
     (420, 183), (480, 150), (540, 125)]
save(cl, mask((W, H), [(480 + x / 6, 530 + y / 6) for x, y in S], blur=.8), "sceau")
x0, x1 = 494, 660
t = np.linspace(0, 1, x1 - x0)[None, :, None]
lid = cl.copy()
l, r = cl[540:690, x0 - 4:x0].mean(1, keepdims=True), cl[540:690, x1:x1 + 4].mean(1, keepdims=True)
lid[540:690, x0:x1] = l * (1 - t) + r * t
save(lid, np.maximum(mask((W, H), [(0, HINGE), (W, HINGE), (W, 605), (0, 605)]), mask((W, H), rim)) * below, "couvercle")
