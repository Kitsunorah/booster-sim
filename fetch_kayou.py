#!/usr/bin/env python3
"""Récupère les listes de cartes MLP Kayou (cartes à collectionner) depuis data.mlpmerch.com -> kayou_cards.json.
Une page par série. À relancer quand une série est ajoutée ou corrigée sur le site :
  python3 fetch_kayou.py [CLÉ ...]   (sans clé : toutes les séries ; avec : seulement celles-là, les autres sont gardées)
Pour ajouter une série : complète SERIES ci-dessous et la recette dans kc_recipes.json."""
import re, json, html, collections, os, sys, urllib.request, time
BASE = "https://data.mlpmerch.com/kayou-cards/subset/"
SERIES = {  # clé : (chemin de la page, édition, série, produit)
    "moon3": ("moon-edition/series-3", "Moon", "Série 3", "003B"),
    "moon4": ("moon-edition/series-4", "Moon", "Série 4", "004A"),
    "fun4": ("fun-moments-edition/series-4", "Fun Moments", "Série 4", "004A"),
    "rainbow2": ("rainbow-edition/series-2", "Rainbow", "Série 2", "002A"),
    "moon1": ("moon-edition/series-1", "Moon", "Série 1", "001"),
    "moon2": ("moon-edition/series-2", "Moon", "Série 2", "002"),
    "fun1": ("fun-moments-edition/series-1", "Fun Moments", "Série 1", "001"),
    "fun2": ("fun-moments-edition/series-2", "Fun Moments", "Série 2", "002"),
    "fun3": ("fun-moments-edition/series-3", "Fun Moments", "Série 3", "003"),
    "rainbow1": ("rainbow-edition/series-1", "Rainbow", "Série 1", "001"),
    "star1": ("star-edition/series-1", "Star", "Série 1", "001"),
}
out = json.load(open("kayou_cards.json", encoding="utf-8")) if sys.argv[1:] and os.path.exists("kayou_cards.json") else {}
for key in sys.argv[1:] or SERIES:
    path, ed, ser, prod = SERIES[key]
    req = urllib.request.Request(BASE + path + "/", headers={"User-Agent": "Mozilla/5.0 (usage personnel)"})
    s = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
    cards = []
    for b in s.split("<div class='data-item-long'>")[1:]:
        hrefs = re.findall(r"<a href='(https://blogger\.googleusercontent\.com/img/[^']+/s1600/[^']+)'", b)
        m = re.search(r"<div class='data-bottom'><b><a href='[^']*'>(.*?)</a></b> \(<a href='[^']*'>(.*?)</a>\)", b, re.S)
        code = re.search(r"<span class='data-smallt'>([^<]+)</span>", b)
        if not (m and code and hrefs):
            continue
        front = [h for h in hrefs if not h.endswith("-Back.jpg")]
        back = [h for h in hrefs if h.endswith("-Back.jpg")]
        cards.append({"code": code.group(1).strip(), "name": html.unescape(m.group(1)).strip(),
                      "rar": html.unescape(m.group(2)).strip(),
                      "img": front[0] if front else None, "back": back[0] if back else None})
    out[key] = {"edition": ed, "series": ser, "product": prod, "cards": cards}
    print(key, len(cards), dict(collections.Counter(c["rar"] for c in cards)))
    time.sleep(1.5)
json.dump(out, open("kayou_cards.json", "w", encoding="utf-8"), ensure_ascii=False)
print("-> kayou_cards.json")
