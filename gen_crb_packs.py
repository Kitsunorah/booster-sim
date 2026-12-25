"""Sachets, dos de carte et bannière de CookieRun: Braverse.
Usage : python3 gen_crb_packs.py BS1=698577 [...]  -> packs/crb/<clé>.webp : photo TCGplayer « Booster Pack » (numéro du produit), sans son ombre portée
        python3 gen_crb_packs.py decor             -> images/games/crb.webp (bannière), tirée du sachet packs/crb/BS1.webp
        python3 gen_crb_packs.py dos IMAGE         -> images/crb-back.webp (dos de carte, image choisie par Norah)
Sachets faits : BS1=698577 BS3=698587 BS5=698578 BS8=698573 BS10=705394 BS12=718118. À venir : BS13=736179 (pas encore de photo au 2026-12-25)."""
import os, sys
from PIL import Image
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
if len(sys.argv) < 3: sys.exit(__doc__)
im = Image.open(sys.argv[2]).convert('RGB'); w, h = im.size         # liseré clair retiré, puis très léger étirement au format des cartes
im.crop((3, 3, w - 3, h - 3)).resize((480, 670), Image.LANCZOS).save('images/crb-back.webp', quality=92, method=6)
