#!/usr/bin/env python3
"""Génère index.html : un simulateur de boosters unique pour Weiss Schwarz 🎴, My Little Pony (jeu de cartes) 🦄
et MLP Kayou (cartes à collectionner) 🌈.

Usage :
  git clone https://github.com/CCondeluci/WeissSchwarz-ENG-DB.git
  git clone https://github.com/oleg4016/MLP-DB.git
  python3 build.py                       # cherche WeissSchwarz-ENG-DB/DB et MLP-DB à côté du script
  python3 build.py --ws chemin/DB --mlp chemin/MLP-DB --out dossier_de_sortie

Chaque série est facultative : si un dépôt est introuvable, l'autre est généré seul (le bouton de la
série absente disparaît). Écrit dans le dossier de sortie : index.html, images.txt (liste d'images WS
pour download_images.py) et, pour le MLP, cards/ + packs/ (images embarquées, ~52 Mo).
Mise à jour : `git pull` dans le dépôt concerné, puis relancer ce script.
Les taux MLP viennent de MLP-DB/public/pack_config.json ; pour les sets sans config (BP02…), la recette
de BP01 est réutilisée — remplace-la au besoin dans packs_override.json (même format que pack_config.json)."""
import argparse, collections, copy, glob, json, os, re, shutil, sys

here = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--ws", default=None, help="dossier DB du dépôt WeissSchwarz-ENG-DB")
ap.add_argument("--mlp", default=None, help="dossier du dépôt MLP-DB")
ap.add_argument("--out", default=here, help="dossier de sortie (défaut : dossier du script)")
a = ap.parse_args()


def first_existing(*paths):
    for p in paths:
        if p and os.path.isdir(p):
            return p
    return None


ws_dir = first_existing(a.ws, os.path.join(here, "WeissSchwarz-ENG-DB", "DB"), "WeissSchwarz-ENG-DB/DB")
mlp_dir = first_existing(a.mlp, os.path.join(here, "MLP-DB"), "MLP-DB")
out = a.out
os.makedirs(out, exist_ok=True)
data = {}
img_lines = []      # lignes « clé<TAB>url » pour download_images.py

# ------------------------------------------------------------------ Weiss Schwarz
if ws_dir:
    BASE = "https://en.ws-tcg.com/cardlist/cardimages/"
    KEEP = re.compile(r"^(C|CC|U|R|CR|RR|RR\+|RRR|SR|SP|.*SP.*)$")      # pool « booster » (hors TD / PR / N / etc.)
    ws = {}
    for f in sorted(glob.glob(os.path.join(ws_dir, "*.json"))):
        key = os.path.basename(f)[:-5]
        cards = json.load(open(f, encoding="utf-8"))
        rows, nrows = [], []
        for c in cards:
            r = (c.get("rarity") or "").replace("Ｒ", "R").strip()
            img = c.get("image") or ""
            if img.startswith(BASE):
                img = img[len(BASE):]
            row = [c["code"], c["name"], r, img, (c.get("color") or "")[:1]]
            if KEEP.match(r):
                rows.append(row)
            elif r == "N":
                nrows.append(row)
        exp = cards[0].get("expansion", key)
        if len(rows) >= 40:            # vrai booster standard
            ws[key] = {"n": exp, "c": rows}
        elif len(nrows) >= 20:         # set EX / Premium Booster : cartes N uniquement
            ws[key] = {"n": exp, "c": nrows, "x": 1}
    data["ws"] = ws
    for k, v in ws.items():
        for r in v["c"]:
            if r[3]:
                img_lines.append(f"{k}\t{r[3] if r[3].startswith('http') else BASE + r[3]}")
    print(f"WS  : {len(ws)} sets, {sum(len(v['c']) for v in ws.values())} cartes")
else:
    print("WS  : dépôt introuvable -> série ignorée (--ws chemin/vers/DB)")

# ------------------------------------------------------------------ My Little Pony
if mlp_dir:
    pub = os.path.join(mlp_dir, "public")
    NAMES = {"BP01": "Fantasy Wonderland", "BP02": "Discord!!!", "BP03": "Nightmare Night", "BP04": "Hearth's Warming Eve"}
    COLORS = {"BP01": ["#9be15d", "#3b8f2f"], "BP02": ["#a98bff", "#4631b8"], "BP03": ["#a14bd8", "#e87d1e"], "BP04": ["#e04b4b", "#2f8f4a"]}
    cards = json.load(open(os.path.join(pub, "MLP-DB.json"), encoding="utf-8"))
    cfg = json.load(open(os.path.join(pub, "pack_config.json"), encoding="utf-8"))
    override_path = os.path.join(here, "packs_override.json")
    if os.path.exists(override_path):
        for p in json.load(open(override_path, encoding="utf-8")).get("packs", []):
            cfg["packs"] = [x for x in cfg["packs"] if x["setCode"] != p["setCode"]] + [p]

    # [id, nom, rareté, type, coût, puissance, effet, sous-types, paysage?, deck]
    rows = []
    for c in cards:
        rows.append([c["id"], c["name"], c["rarity"], c["type"], c.get("cost"), c.get("power"),
                     (c.get("ability") or "").strip(), " · ".join(c.get("subtype") or []),
                     1 if c["type"] == "Story" else 0, c["deck"]])

    packs = {p["setCode"]: p for p in cfg["packs"]}
    base = packs.get("BP01")
    decks = sorted({c["deck"] for c in cards})
    for d in decks:                                   # recette de BP01 réutilisée pour les BP sans config
        if not d.startswith("BP") or d in packs or not base:
            continue
        p = copy.deepcopy(base)
        p["setCode"] = d
        p["assumed"] = True
        p["artUrl"] = None
        for pool in p["pools"].values():
            if "deck" in pool:
                pool["deck"] = d
        rarities = {c["rarity"] for c in cards if c["deck"] == d}
        if "ER" in rarities:
            p["pools"]["ER_base"] = {"deck": d, "rarity": "ER"}
            p["pools"]["ER_alt"] = {"deck": d, "rarity": "※ER"}
        packs[d] = p
    # Taux ※ER : le tableau de pull rates donne 1:20 (95 % ER / 5 % ※ER) ; la config du dépôt est à 1:21.
    ER_ALT_WEIGHT = 5
    for p in packs.values():
        for s in p["slots"]:
            if s.get("type") == "weighted":
                names = {o.get("pool") for o in s["options"]}
                if {"ER_base", "ER_alt"} <= names:
                    for o in s["options"]:
                        o["weight"] = ER_ALT_WEIGHT if o["pool"] == "ER_alt" else 100 - ER_ALT_WEIGHT
    for d, p in packs.items():
        p["name"] = NAMES.get(d, p.get("name", d))
        p["colors"] = COLORS.get(d, ["#8a6bff", "#4631b8"])
        p["artUrl"] = ("packs/" + os.path.basename(p["artUrl"])) if p.get("artUrl") else None
        if not p["artUrl"] and os.path.exists(os.path.join(out, "packs", f"{d}-a2.webp")):
            p["artUrl"] = f"packs/{d}-a2.webp"        # photo du sachet ajoutée à la main dans packs/
    data["mlp"] = {"cards": rows, "packs": packs, "decks": decks}

    os.makedirs(os.path.join(out, "cards"), exist_ok=True)
    os.makedirs(os.path.join(out, "packs"), exist_ok=True)
    n = 0
    for f in os.listdir(os.path.join(pub, "cards")):
        if f.endswith(".webp"):
            dst = os.path.join(out, "cards", f.replace("※", "a_"))
            if not os.path.exists(dst):
                shutil.copy2(os.path.join(pub, "cards", f), dst)
                n += 1
    for f in os.listdir(os.path.join(pub, "packs")):
        shutil.copy2(os.path.join(pub, "packs", f), os.path.join(out, "packs", f))
    print(f"MLP : {len(rows)} cartes, {len(packs)} boosters ({', '.join(packs)}), {n} images copiées")
else:
    print("MLP : dépôt introuvable -> série ignorée (--mlp chemin/vers/MLP-DB)")

# ------------------------------------------------------------------ MLP Kayou (cartes à collectionner)
kc_cards = os.path.join(here, "kayou_cards.json")
kc_rec = os.path.join(here, "kc_recipes.json")
if os.path.exists(kc_cards) and os.path.exists(kc_rec):
    raw = json.load(open(kc_cards, encoding="utf-8"))
    rec = json.load(open(kc_rec, encoding="utf-8"))
    sets = {}
    for key, r in rec.items():
        if key.startswith("_") or r["source"] not in raw:
            continue
        cards = raw[r["source"]]["cards"]
        have = collections.Counter(c["rar"] for c in cards)
        N = r["boxPacks"]
        assert sum(t["n"] for t in r["types"]) == N, f"{key} : la somme des packs par type != boxPacks"
        used = set()
        for t in r["types"]:
            for slots in [t["slots"]]:
                assert len(slots) == r["packSize"], f"{key} : un type de pack n'a pas {r['packSize']} slots"
                for opts in slots:
                    for x in opts:
                        used.add(x)
                        assert have[x], f"{key} : rareté {x} absente des cartes"
        off = {x: have[x] for x in have if x not in used}
        back = next((c["back"] for c in cards if c["rar"] == "R" and c["back"]), None)
        sets[key] = {"name": r["name"], "short": r["short"], "colors": r["colors"], "boxPacks": N,
                     "packSize": r["packSize"], "types": r["types"], "off": off, "est": r.get("est", 0), "weights": r.get("weights", {}),
                     "back": back.replace("/s1600/", "/s300/") if back else None,
                     "cards": [[c["code"], c["name"], c["rar"], c["img"], ] for c in cards if c["img"]]}
        for c in cards:
            if c["img"]:
                img_lines.append(f"kc_{key}\t" + c["img"].replace("/s1600/", "/s640/"))
        print(f"KC  : {key} — {len(cards)} cartes, box de {N} packs de {r['packSize']} cartes, hors recette : {off or 'aucune'}")
    if sets:
        data["kc"] = {"sets": sets}
else:
    print("KC  : kayou_cards.json / kc_recipes.json introuvables -> série ignorée")

if not data:
    sys.exit("Aucun dépôt trouvé : rien à générer.")

pwa_dir = os.path.join(here, "pwa")
if os.path.isdir(pwa_dir):                       # manifest, service worker, icônes (mode installable)
    for f in os.listdir(pwa_dir):
        shutil.copy2(os.path.join(pwa_dir, f), os.path.join(out, f))

if img_lines:
    with open(os.path.join(out, "images.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(dict.fromkeys(img_lines)) + "\n")

# jeux supplémentaires décrits par des données : games/<id>.json (même format que les sets Kayou, voir LISEZMOI)
games_dir = os.path.join(here, "games")
if os.path.isdir(games_dir):
    data["games"] = {}
    for fn in sorted(os.listdir(games_dir)):
        if fn.endswith(".json") and not fn.startswith("_"):
            g = json.load(open(os.path.join(games_dir, fn), encoding="utf-8"))
            data["games"][fn[:-5]] = g
            print(f"JEU : {fn[:-5]} — {len(g.get('sets', {}))} sets")

# visuels de boosters : packs/<jeu>/<set>.webp (générés ou photos), utilisés s'ils existent
data["packArt"] = {g: sorted(f[:-5] for f in os.listdir(os.path.join(out, "packs", g)) if f.endswith(".webp"))
                   if os.path.isdir(os.path.join(out, "packs", g)) else [] for g in ("ws", "kc", *data.get("games", {}))}

tpl = open(os.path.join(here, "template.html"), encoding="utf-8").read()
assert "/*DATA*/null" in tpl
html = tpl.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
dst = os.path.join(out, "index.html")
open(dst, "w", encoding="utf-8").write(html)
print(f"-> {dst} ({os.path.getsize(dst)//1024} Ko)")
