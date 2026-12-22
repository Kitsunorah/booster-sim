"""Habitués détourés pour les visites à la boutique : même planche de Norah que gen_habitues.py, fond parchemin et ornements retirés.
Usage : python3 gen_visiteurs.py habitues-planche.png      (original : /mnt/project-files/simulateur/tournoi/)
-> images/habitues/<id>-buste.webp, 414 x 480, fond transparent. Le bas du buste, arrondi sur la planche, est coupé : il se cache derrière le comptoir.
Dépendances : pillow, numpy, scipy"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

IDS = ["renard", "hibou", "souris", "chatte", "blaireau", "serpent", "corbeau", "biche"]   # de gauche à droite, puis de haut en bas
CX, TOP, W, H = (160, 437, 716, 995), (42, 440), 276, 320
ARC = (138, 237, 113)                      # médaillon : centre et rayon ; les ornements sont dehors
SEUIL = {"serpent": 12}                    # blanc sur parchemin : écart de couleur plus fin
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images", "habitues")
im = Image.open(sys.argv[1]).convert("RGB")
yy, xx = np.mgrid[:H, :W]
inside = (yy < 215) | ((xx - ARC[0]) ** 2 + (yy - ARC[1]) ** 2 < ARC[2] ** 2)
for i, n in enumerate(IDS):
    x, y = CX[i % 4] - W // 2, TOP[i // 4]
    c = im.crop((x, y, x + W, y + H))
    a = np.asarray(c).astype(int)
    bg = np.median(a[:6].reshape(-1, 3), 0)
    lab, _ = nd.label(np.abs(a - bg).max(2) < SEUIL.get(n, 22))
    edge = (set(lab[0]) | set(lab[:, 0]) | set(lab[:, -1])) - {0}
    out = np.isin(lab, list(edge)) | ~inside            # le fond, atteint depuis les bords : le blanc du serpent, cerné d'un trait, reste
    fg = nd.binary_opening(~out, iterations=3)
    l2, k = nd.label(fg)
    fg = l2 == 1 + int(np.argmax(nd.sum(fg, l2, range(1, k + 1))))
    fg = nd.binary_dilation(fg, iterations=2) & ~out
    core = nd.binary_erosion(fg, iterations=2, border_value=1)   # liseré : il prend la couleur de l'intérieur, plus de halo clair
    idx = nd.distance_transform_edt(~core, return_distances=False, return_indices=True)
    rgb = Image.fromarray(np.where(core[..., None], a, a[idx[0], idx[1]]).astype("uint8"))
    soft = nd.gaussian_filter(np.pad(fg, ((0, 9), (0, 0)), mode="edge").astype(float), 1.7)[:H]   # contour lissé, coupé un rien à l'intérieur
    al = Image.fromarray((np.clip((soft - .42) / .36, 0, 1) * 255).astype("uint8"))
    r = Image.merge("RGBA", (*rgb.split(), al)).resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS)
    r.save(os.path.join(dst, n + "-buste.webp"), quality=88, method=6)
