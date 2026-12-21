"""Remplace les images Digimon anglaises (filigrane SAMPLE) par celles du site officiel japonais (sans filigrane), quand elles existent.
usage : python3 dg_jp.py          vérifie chaque carte sur digimoncard.com, écrit games/dg_jp.json (ids trouvés) puis met à jour games/dg.json
        python3 dg_jp.py --apply  réapplique games/dg_jp.json sans rien télécharger (gen_dg.py le fait aussi)
Même nom de fichier des deux côtés ; les variantes parallèles propres à l'anglais restent en anglais."""
import json, os, sys, subprocess, concurrent.futures as cf
here = os.path.dirname(os.path.abspath(__file__))
EN, JP = 'https://world.digimoncard.com/images/cardlist/card/', 'https://digimoncard.com/images/cardlist/card/'
G, L = os.path.join(here, 'games', 'dg.json'), os.path.join(here, 'games', 'dg_jp.json')
d = json.load(open(G, encoding='utf-8'))
ids = sorted({c[3][len(EN):] for s in d['sets'].values() for c in s['cards'] if c[3].startswith((EN, JP))} |
             {c[3][len(JP):] for s in d['sets'].values() for c in s['cards'] if c[3].startswith(JP)})
ids = [i for i in ids if not i.startswith('http')]
if '--apply' not in sys.argv:
    def ok(f):
        r = subprocess.run(['curl', '-s', '-o', '/dev/null', '-I', '-A', 'Mozilla/5.0 booster-sim (usage perso)', '-w', '%{http_code}', '--max-time', '20', JP + f], capture_output=True, text=True).stdout
        return f, r == '200'
    with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(ok, ids))
    json.dump(sorted(f for f, y in res if y), open(L, 'w', encoding='utf-8'), indent=0)
have = set(json.load(open(L, encoding='utf-8')))
n = 0
for s in d['sets'].values():
    for c in s['cards']:
        f = c[3].rsplit('/', 1)[-1]
        c[3] = (JP if f in have else EN) + f
        n += f in have
json.dump(d, open(G, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(f'{n} cartes en japonais sur {sum(len(s["cards"]) for s in d["sets"].values())}')
