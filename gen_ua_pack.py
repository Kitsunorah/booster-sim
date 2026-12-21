"""Sachets Union Arena : photos officielles des produits anglais (img_item01.png des fiches de unionarena-tcg.com/na, pas de robots.txt : display à gauche,
sachet à droite ; on garde le sachet. img_pillow.png est le sachet « Box Promotion Pack », pas le booster)
-> packs/ua/<SET>.webp (511×1010). La fiche se déduit du code série des cartes (HTR-1 -> htr-1.php, BLC-2 -> ex_blc.php, BLC-3 -> ex_blc-3.php).
Usage : python3 gen_ua_pack.py DOSSIER_TCGCSV [SET ...]"""
import io, json, os, re, sys, urllib.request
from PIL import Image
from gen_tcgp_pack import crop_white

B = ['https://www.unionarena-tcg.com/na/images/products/boosters/{}/img_item01.png']
SLUG = {'UEX08BT': 'ex_blc-3'}   # Bleach Vol.3 : cartes BLC-4 mais fiche ex_blc-3
D = sys.argv[1]
want = set(sys.argv[2:])
os.makedirs('packs/ua', exist_ok=True)


def right_part(im):
    """Garde l'objet le plus à droite (le sachet) : colonnes séparées par une bande vide (transparente ou blanche), sinon les 45 % de droite."""
    im = im.convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    g = bg.convert('L').load()
    w, h = im.size
    filled = [sum(1 for y in range(0, h, 3) if g[x, y] < 236) > h / 30 for x in range(w)]
    x = w - 1
    while x > 0 and not filled[x]: x -= 1
    while x > 0 and filled[x]: x -= 1
    if x < w * .35: x = int(w * .55)
    return crop_white(bg.crop((x, 0, w, h)))


for g in json.load(open(os.path.join(D, 'groups.json'), encoding='utf-8')):
    ab = g.get('abbreviation') or ''
    if not re.fullmatch(r'UEX?\d+BT', ab) or (want and ab not in want): continue
    nums = [e['value'] for p in json.load(open(os.path.join(D, f"{g['groupId']}.json"), encoding='utf-8')) for e in p.get('extendedData', []) if e['name'] == 'Number']
    m = next((re.search(r'/([A-Z0-9]+)-(\d)-', n) for n in nums if re.search(r'/([A-Z0-9]+)-(\d)-', n)), None)
    if not m: continue
    s, v = m.group(1).lower(), m.group(2)
    slug = SLUG.get(ab) or (f'{s}-1' if v == '1' else (f'ex_{s}' if v == '2' else f'ex_{s}-{v}'))
    for u in B:
        try:
            data = urllib.request.urlopen(urllib.request.Request(u.format(slug), headers={'User-Agent': 'Mozilla/5.0 (booster-sim)'}), timeout=60).read()
        except Exception:
            continue
        (right_part(Image.open(io.BytesIO(data)))).save(f'packs/ua/{ab}.webp', quality=88, method=6)
        print(ab, slug, 'ok')
        break
    else:
        print(ab, slug, 'ÉCHEC')
