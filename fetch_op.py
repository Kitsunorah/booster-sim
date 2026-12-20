"""Télécharge la liste officielle des cartes One Piece Card Game (en.onepiece-cardgame.com/cardlist, pas de robots.txt) pour gen_op.py.
Usage : python3 fetch_op.py DOSSIER   -> DOSSIER/series.json + DOSSIER/<id>.html (boosters OP, EB, PRB + page des promos)"""
import html, json, os, re, sys, time, urllib.request

D = sys.argv[1] if len(sys.argv) > 1 else 'op_data'
os.makedirs(D, exist_ok=True)
U = 'https://en.onepiece-cardgame.com/cardlist/'
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (booster-sim, usage perso)'}), timeout=90).read().decode('utf-8')
first = get(U)
series = []
for v, label in re.findall(r'<option value="(\d+)"[^>]*>([^<]+)', first):
    label = re.sub(r'<br[^>]*>', ' ', html.unescape(label)).strip()
    if v.startswith('5691') or v.startswith('5692') or v.startswith('5693') or v == '569901':
        if v not in [s[0] for s in series]: series.append((v, label))
json.dump(series, open(os.path.join(D, 'series.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for v, label in series:
    open(os.path.join(D, v + '.html'), 'w', encoding='utf-8').write(get(f'{U}?search=true&series={v}'))
    print(v, label)
    time.sleep(1)
