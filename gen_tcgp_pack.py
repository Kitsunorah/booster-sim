"""Sachets à partir des photos produit « Booster Pack » de TCGplayer (tcgplayer-cdn.tcgplayer.com, autorisé par Norah le 2026-12-21 ;
une photo par set, pas de copie en masse). Le sachet est recadré sur ses pixels non blancs (photos JPEG sur fond blanc), au format des autres sachets.
Usage : python3 gen_tcgp_pack.py JEU SET=ID_PRODUIT [SET=ID_PRODUIT ...]   -> packs/<JEU>/<SET>.webp (511×1010)"""
import io, os, sys, urllib.request
from PIL import Image
from gen_op_pack import W, H


def crop_white(im, thr=236):
    """Recadre sur le sachet : lignes et colonnes qui ont assez de pixels non blancs (photos JPEG sans transparence)."""
    im = im.convert('RGB')
    g = im.convert('L').point(lambda v: 255 if v < thr else 0)
    w, h = im.size
    gp = g.load()
    rows = [y for y in range(h) if sum(1 for x in range(0, w, 2) if gp[x, y]) > w / 10]
    cols = [x for x in range(w) if sum(1 for y in range(0, h, 2) if gp[x, y]) > h / 10]
    c = im.crop((cols[0], rows[0], cols[-1] + 1, rows[-1] + 1)).convert('RGBA')
    s = min(W / c.width, H / c.height)
    c = c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.alpha_composite(c, ((W - c.width) // 2, (H - c.height) // 2))
    return out


def fetch(pid):
    u = f'https://tcgplayer-cdn.tcgplayer.com/product/{pid}_in_1000x1000.jpg'
    return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (booster-sim)'}), timeout=60).read()))


if __name__ == '__main__':
    g = sys.argv[1]
    os.makedirs(f'packs/{g}', exist_ok=True)
    for a in sys.argv[2:]:
        k, pid = a.split('=')
        crop_white(fetch(pid)).save(f'packs/{g}/{k}.webp', quality=88, method=6)
        print(g, k, 'ok')
