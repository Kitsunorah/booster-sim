"""Mascotte (lièvre croupier) : prépare toutes les images à partir des originaux de Norah.
Usage : python3 gen_mascotte.py sprite.png planche.png logo.png reaction.gif
        python3 gen_mascotte.py tenue <id> tenue.png sprite.png planche-tenue.png [planche.png]
          (tenue dessinée sur la même pose que le sprite, planche sur la même grille que l'originale ;
          si une taille diffère, tout est recalé sur l'original, d'où planche.png)
- images/demon-<id>.webp et demon-<id>-<humeur>.webp : la même chose dans une autre tenue (à déclarer dans SKINS, index.html et template.html)
- images/demon.webp : sprite en pied (fond déjà transparent)
- images/demon-<humeur>.webp : bustes détourés de la planche d'expressions
- images/demon-pixel.webp (animé) et demon-pixel-fixe.webp : tête pixel des réactions aux tirages
- icônes de l'appli, images/logo.webp
Dépendances : pillow, numpy, opencv-python-headless"""
import os, sys
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "images")
W, H = 864, 1152                       # cadre commun à tous les sprites : pas de saut de mise en page
K = 3                                  # agrandissement de la planche
# humeur -> cadre dans la planche (x0, y0, x1, y1)
CROPS = {"charmant": (70, 92, 300, 431), "heureux": (322, 92, 552, 431), "surpris": (575, 92, 850, 431),
         "calcul": (860, 92, 1092, 431), "arrogant": (75, 470, 300, 800), "triste": (322, 470, 552, 800),
         "agace": (573, 545, 852, 800), "seducteur": (862, 466, 1092, 803)}
POCKETS = {"agace": [(660, 652), (764, 650), (649, 658)]}   # bouts de fond enfermés entre les bras et la tête
# manches coupées sans trait en bas du buste : (x0, x1, y) à garder pleines
SLEEVES = {"charmant": (88, 280, 405), "heureux": (339, 540, 405), "arrogant": (92, 286, 775), "triste": (342, 538, 775)}


def cut(sheet, name):
    x0, y0, x1, y1 = CROPS[name]
    im = sheet[y0:y1, x0:x1]
    h, w = im.shape[0] * K, im.shape[1] * K
    bg = np.median(np.concatenate([im[:, :4].reshape(-1, 3), im[:, -4:].reshape(-1, 3)]), 0)
    up = cv2.resize(im, (w, h), interpolation=cv2.INTER_LANCZOS4)
    dist = np.abs(up.astype(np.int16) - bg).max(-1).astype(np.float32)
    free = (cv2.GaussianBlur(dist, (0, 0), 1.0) < 15).astype(np.uint8)
    if name in SLEEVES:
        a, b, y = SLEEVES[name]
        free[(y - y0) * K:, (a - x0) * K:(b - x0) * K] = 0
    _, lab = cv2.connectedComponents(free, connectivity=4)
    keep = set(lab[:, [0, -1]].ravel()) | set(lab[0]) | {lab[(y - y0) * K, (x - x0) * K] for x, y in POCKETS.get(name, [])}
    keep.discard(0)
    out = np.isin(lab, list(keep)).astype(np.uint8)
    # bord : transparence déduite du mélange trait sombre / fond clair, puis fond retiré de la couleur
    k3 = np.ones((3, 3), np.uint8)
    band = cv2.dilate(out, k3, iterations=5)
    if name in SLEEVES:
        band[(y - y0) * K:, (a - x0) * K:(b - x0) * K] = 0
    soft = np.clip((bg.mean() - up.mean(-1) - 4) / (bg.mean() - 90), 0, 1)
    alpha = np.where(out > 0, 0, np.where(band > 0, soft, 1)).astype(np.float32)
    col = np.clip((up - (1 - alpha[..., None]) * bg) / np.maximum(alpha[..., None], .15), 0, 255)
    # moustaches (traits fins) éclaircies : sinon invisibles sur le fond sombre
    body = cv2.morphologyEx((alpha > .35).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    _, bl, st, _ = cv2.connectedComponentsWithStats(body)
    main = (bl == 1 + st[1:, 4].argmax()).astype(np.uint8)
    thin = cv2.dilate(main, k3, iterations=3) == 0
    col[thin] = (205, 212, 220)
    alpha[thin] *= .8
    # miettes loin du corps, puis fondu en bas du buste
    _, cl, st, _ = cv2.connectedComponentsWithStats((alpha > .02).astype(np.uint8))
    far = (cv2.dilate(main, k3, iterations=60) == 0) | (np.arange(h)[:, None] > h * .75)
    alpha[(cl != 1 + st[1:, 4].argmax()) & far] = 0
    f = np.clip((np.where(main.any(1))[0].max() - 4 - np.arange(h)) / (.11 * h), 0, 1)
    alpha *= (f * f * (3 - 2 * f))[:, None]
    return Image.fromarray(cv2.cvtColor(np.dstack([col, alpha * 255]).astype(np.uint8), cv2.COLOR_BGRA2RGBA))


def realign(new, ref, box):
    """Retrouve dans `new` (autre taille, autre cadrage) la zone `box` de l'image d'origine `ref`, et la rend à l'échelle d'origine."""
    x0, y0, x1, y1 = box
    g = lambda im: cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 1)
    t, best = g(ref[y0:y1, x0:x1]), None
    for k in np.arange(1.0, 1.301, .005) if new.shape != ref.shape else [1.0]:
        big = cv2.resize(new, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
        if big.shape[0] < t.shape[0] or big.shape[1] < t.shape[1]:
            continue
        _, v, _, (x, y) = cv2.minMaxLoc(cv2.matchTemplate(g(big), t, cv2.TM_CCOEFF_NORMED))
        if best is None or v > best[0]:
            best = (v, k, big[y:y + t.shape[0], x:x + t.shape[1]])
    print("recalage", box, "échelle %.3f, ressemblance %.3f" % (best[1], best[0]))
    return best[2]


def frame(im, margin=0):
    """Pose l'image en bas du cadre commun, à la plus grande taille possible."""
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
    r = min((W - 2 * margin) / im.width, (H - 2 * margin) / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    c = Image.new("RGBA", (W, H))
    c.paste(im, ((W - im.width) // 2, H - margin - im.height))
    return c


def pixel_head(path):
    g, out = Image.open(path), []
    for i in range(g.n_frames):
        g.seek(i)
        a = np.array(g.convert("RGB"))[:, 130:506]                       # carré autour de la tête, oreilles ouvertes comprises
        free = (np.abs(a.astype(np.int16) - a[0, 0]).max(-1) < 22).astype(np.uint8)
        # les traits du visage ont la couleur du fond : on n'enlève que ce qui touche une large zone de fond
        wide = cv2.erode(free, np.ones((13, 13), np.uint8), borderValue=1)
        _, lab = cv2.connectedComponents(wide, connectivity=4)
        keep = (set(lab[:, [0, -1]].ravel()) | set(lab[0])) - {0}
        out_ = cv2.dilate(np.isin(lab, list(keep)).astype(np.uint8), np.ones((17, 17), np.uint8)) & free
        alpha = np.where(out_ > 0, 0, 255).astype(np.uint8)
        out.append(Image.fromarray(np.dstack([a, alpha])).resize((188, 180), Image.BOX))
    d = g.info["duration"]
    out[0].save(f"{IMG}/demon-pixel.webp", save_all=True, append_images=out[1:], duration=d, loop=0, quality=82, method=6)
    out[0].save(f"{IMG}/demon-pixel-fixe.webp", quality=90, method=6)


def icons(path):
    logo = Image.open(path).convert("RGB")
    for name, s in (("icon-192", 192), ("icon-512", 512), ("apple-touch-icon", 180)):
        logo.resize((s, s), Image.LANCZOS).save(f"{HERE}/{name}.png", optimize=True)
    # icône « maskable » : Android rogne en rond, la tête doit tenir dans le cercle central (80 %)
    m = Image.new("RGB", (1024, 1024), logo.getpixel((0, 0)))
    m.paste(logo.resize((800, 800), Image.LANCZOS), (112, 112))
    m.resize((512, 512), Image.LANCZOS).save(f"{HERE}/icon-maskable-512.png", optimize=True)
    logo.resize((256, 256), Image.LANCZOS).save(f"{IMG}/logo.webp", quality=88, method=6)


def outfit(path, sprite):
    """Tenue sur fond blanc, même pose que le sprite : on reprend la transparence du sprite."""
    a = np.array(Image.open(sprite).convert("RGBA"))
    n = np.array(Image.open(path).convert("RGB"))
    if a.shape[:2] != n.shape[:2]:
        ref = np.where(a[..., 3:] > 0, (a[..., :3] * (a[..., 3:] / 255.) + 255 - a[..., 3:]), 255).astype(np.uint8)
        x0, y0, x1, y1 = Image.fromarray(np.where(a[..., 3] > 8, 255, 0).astype(np.uint8)).getbbox()
        a = a[y0:y1, x0:x1]
        n = realign(n[..., ::-1].copy(), ref[..., ::-1].copy(), (x0, y0, x1, y1))[..., ::-1]
    a, n = a.astype(np.float32), n.astype(np.float32)
    al = a[..., 3:] / 255
    col = np.clip((n - (1 - al) * 255) / np.maximum(al, .15), 0, 255)
    col = np.where(al < .6, a[..., :3], col)                    # bords et moustaches : couleurs du sprite, sans liseré blanc
    return Image.fromarray(np.dstack([col, a[..., 3]]).astype(np.uint8), "RGBA")


def busts(sheet, prefix, ref=None):
    s = cv2.imread(sheet)
    if ref and s.shape != (r := cv2.imread(ref)).shape:              # planche d'une autre taille : chaque buste est recalé sur l'original
        v = np.full_like(r, np.median(s[:20].reshape(-1, 3), 0).astype(np.uint8))
        for x0, y0, x1, y1 in CROPS.values():
            v[y0:y1, x0:x1] = realign(s, r, (x0, y0, x1, y1))
        s = v
    for n in CROPS:
        frame(cut(s, n)).resize((648, 864), Image.LANCZOS).save(f"{IMG}/{prefix}-{n}.webp", quality=86, method=6)


if __name__ == "__main__":
    if sys.argv[1] == "tenue":
        frame(outfit(sys.argv[3], sys.argv[4]), 16).save(f"{IMG}/demon-{sys.argv[2]}.webp", quality=88, method=6)
        busts(sys.argv[5], f"demon-{sys.argv[2]}", sys.argv[6] if len(sys.argv) > 6 else None)
        sys.exit()
    sprite, sheet, logo, gif = sys.argv[1:5]
    frame(Image.open(sprite).convert("RGBA"), 16).save(f"{IMG}/demon.webp", quality=88, method=6)
    busts(sheet, "demon")
    pixel_head(gif)
    icons(logo)
