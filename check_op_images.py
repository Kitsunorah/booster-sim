"""Vérifie les images One Piece de Limitless TCG (le site officiel Bandai interdit l'affichage de ses images sur un autre site :
en-tête Cross-Origin-Resource-Policy: same-site). Pour chaque parallèle et chaque promo de games/op.json, compare l'image
Limitless (règle : <dossier = préfixe du numéro>/<id>_EN.webp) à l'image officielle ; si elle diffère ou manque, cherche
le bon numéro (_p1 à _p12, _r1, _r2) chez Limitless. Écrit games/op_img_fix.json {id: url ou null}, lu par gen_op.py.
Usage : python3 check_op_images.py   (quelques minutes ; puis relancer gen_op.py)"""
import io, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
C = 'https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/one-piece/'
g = json.load(open('games/op.json', encoding='utf-8'))
def bare(i): return i[3:] if i.startswith('PR-') else i
off = {r[0]: 'https://en.onepiece-cardgame.com/images/cardlist/card/' + bare(r[0]) + '.png' for s in g['sets'].values() for r in s['cards']}   # image officielle
def lim(b): return C + b.split('-')[0] + '/' + b + '_EN.webp'
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (booster-sim)'}), timeout=60).read()
    except Exception: return None
def h(d): return list(Image.open(io.BytesIO(d)).convert('L').resize((12, 16)).get_flattened_data())
def dist(a, b): return sum(abs(x - y) for x, y in zip(a, b)) / 192
def check(i):
    o = get(off[i]); l = get(lim(bare(i)))
    if not o: return i, lim(bare(i))
    ho = h(o)
    if l and dist(ho, h(l)) <= 12: return i, lim(bare(i))
    base = bare(i).split('_')[0]; best = None
    for k in [''] + [f'_p{n}' for n in range(1, 13)] + ['_r1', '_r2']:
        d = get(lim(base + k))
        if d:
            dd = dist(ho, h(d))
            if dd < 8 and (best is None or dd < best[0]): best = (dd, lim(base + k))
    return i, best[1] if best else None
ids = [i for i in off if '_' in i or i.startswith('PR-')]
with ThreadPoolExecutor(12) as ex: res = dict(ex.map(check, ids))
fix = {i: u for i, u in res.items() if u != lim(bare(i))}
json.dump(fix, open('games/op_img_fix.json', 'w'), indent=0)
print(len(ids), 'vérifiées,', len(fix), 'corrigées,', sum(1 for u in fix.values() if not u), 'sans image')
