"""Découpe le comptoir de l'ouverture dans les décors de la boutique (images de Norah).
usage : python3 gen_comptoir.py DOSSIER            (dossier qui contient fond-boutique-pc.png et fond-boutique-<tenue>-pc.png)
Sorties : images/comptoir/lanterne.webp, bougie.webp, flamme.webp et bord-<tenue>.webp (« bord-base » pour le décor habituel).
Nouvelle tenue avec un décor au même cadrage : relancer le script, puis une ligne CSS body[data-skin=<id>]{--bord:…}."""
import glob
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = f"{HERE}/images/comptoir"
SRC = sys.argv[1]


def cutout(im, box, zoom, draw, name, scale=2):
    """Détoure au tracé : `draw` dessine le masque dans le repère de la zone `box` agrandie `zoom` fois."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    m = Image.new("L", (w * zoom, h * zoom))
    draw(ImageDraw.Draw(m))
    c = im.crop(box).resize((w * scale, h * scale), Image.LANCZOS)
    c.putalpha(m.resize(c.size, Image.LANCZOS))
    c = c.crop(c.getchannel("A").getbbox())
    c.save(f"{OUT}/{name}.webp", quality=90, method=6)
    print(name, c.size)


def lantern(d):
    mir = lambda pts: [(510 - x, y) for x, y in pts]
    d.polygon([(172, 238), (225, 212), (285, 212), (342, 238), (335, 250), (318, 256), (318, 275), (332, 290), (334, 300), (360, 300), (395, 320),
               (415, 360), (428, 500), (442, 650), (440, 700), (410, 730), (372, 745), (384, 790), (407, 805), (405, 832), (370, 852), (255, 860),
               (150, 855), (105, 832), (102, 800), (124, 785), (128, 745), (85, 715), (66, 680), (75, 560), (95, 380), (105, 330), (140, 302),
               (180, 298), (180, 290), (195, 275), (195, 255), (178, 250)], fill=255)
    hole = [(158, 345), (165, 372), (187, 385), (186, 412), (165, 440), (148, 490), (142, 560), (152, 620), (165, 648), (118, 636), (128, 560), (138, 440), (146, 360)]
    d.polygon(hole, fill=0)
    d.polygon(mir(hole), fill=0)
    d.line([(116, 335), (106, 300), (125, 265), (142, 180), (160, 110), (200, 80), (255, 58), (320, 85), (370, 120), (388, 180), (392, 260), (410, 300), (404, 335)],
           fill=255, width=15, joint="curve")
    d.ellipse((221, 155, 291, 222), outline=255, width=16)


def candle(d):
    d.polygon([(315, 298), (332, 294), (352, 304), (372, 298), (395, 311), (419, 311), (416, 430), (411, 540), (414, 604), (476, 630), (460, 655),
               (410, 676), (385, 690), (350, 690), (320, 672), (270, 650), (264, 620), (318, 604), (317, 430)], fill=255)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    base = Image.open(f"{SRC}/fond-boutique-pc.png").convert("RGB")
    cutout(base, (1010, 430, 1140, 660), 4, lantern, "lanterne")
    cutout(base, (315, 235, 385, 345), 8, candle, "bougie", 3)
    # flamme seule : opacité tirée de la luminosité, donc aucun reste du décor autour
    f = base.crop((352, 244, 370, 270)).resize((72, 104), Image.LANCZOS)
    a = np.asarray(f).astype(float)
    y, x = np.mgrid[0:104, 0:72]
    soft = np.clip(1.25 - np.hypot((x - 36) / 30, (y - 62) / 52), 0, 1)
    al = np.clip((a[..., 0] - 150) / 80, 0, 1) * np.clip(soft * 3, 0, 1)
    Image.fromarray(np.dstack([a, al * 255]).astype(np.uint8)).save(f"{OUT}/flamme.webp", quality=92, method=6)
    for p in sorted(glob.glob(f"{SRC}/fond-boutique*-pc.png")):
        skin = re.search(r"fond-boutique-?(.*)-pc", p).group(1) or "base"
        im = Image.open(p).convert("RGB")
        assert im.size == (1344, 756), "décor à ramener au cadrage d'origine"
        x = 60 if skin in ("noel", "nouvelan") else 80                                 # sans guirlande, les rideaux se verraient aux deux bouts
        im.crop((x, 683, 1346 - x, 756)).save(f"{OUT}/bord-{skin}.webp", quality=90, method=6)
        print("bord", skin)
