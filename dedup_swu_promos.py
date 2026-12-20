"""Écarte les promos Star Wars Unlimited en double (même illustration, seul le tampon change : Top 8, Champion, Judge…).
Usage : python3 dedup_swu_promos.py DOSSIER_IMAGES   (images téléchargées depuis les URL de games/swu.json, nommées SET_NUM.png)
Écrit games/swu_promos_skip.json (identifiants écartés) ; relancer ensuite gen_swu.py. Version gardée : Champion, sinon la 1re ★, sinon la 1re."""
import collections, json, sys
from PIL import Image
D = sys.argv[1]
P = json.load(open('games/swu.json', encoding='utf-8'))['sets']['PR']['cards']
def h(r):
    im = Image.open(D + '/' + r[3].split('/cards/')[1].replace('/', '_')).convert('RGBA').convert('L')
    if im.width > im.height: im = im.rotate(90, expand=True)
    return list(im.resize((12, 16)).get_flattened_data())
H = {r[0]: h(r) for r in P}
by = collections.defaultdict(list)
for r in P: by[r[1]].append(r)
skip = []
for rs in by.values():
    used = set()
    for i, a in enumerate(rs):
        if a[0] in used: continue
        grp = [a] + [b for b in rs[i + 1:] if b[0] not in used and sum(abs(x - y) for x, y in zip(H[a[0]], H[b[0]])) / 192 < 12]
        used.update(b[0] for b in grp)
        if len(grp) < 2: continue
        keep = next((b for b in grp if 'Champion' in b[4]), None) or next((b for b in grp if b[2] == 'Promo ★'), grp[0])
        skip += [b[0] for b in grp if b is not keep]
json.dump(sorted(skip), open('games/swu_promos_skip.json', 'w'), indent=0)
print(len(P), 'promos,', len(skip), 'doublons écartés')
