#!/usr/bin/env python3
"""Télécharge les images des cartes dans ./images pour jouer hors ligne.
Usage :
  python3 download_images.py                      # tout (attention : plusieurs Go)
  python3 download_images.py --sets P3_SE46 P3_S* # seulement certains sets (jokers * acceptés)
Relançable : les fichiers déjà présents sont ignorés.
Puis dans le simulateur : Options -> cocher « Images locales »."""
import sys, os, fnmatch, argparse, urllib.request, time
from concurrent.futures import ThreadPoolExecutor

ap = argparse.ArgumentParser()
ap.add_argument("--sets", nargs="*", help="clés de sets (ex. P3_SE46), jokers acceptés")
ap.add_argument("--list", default="images.txt")
ap.add_argument("--out", default="images")
ap.add_argument("--workers", type=int, default=6)
a = ap.parse_args()

os.makedirs(a.out, exist_ok=True)
todo = []
for line in open(a.list, encoding="utf-8"):
    k, url = line.rstrip("\n").split("\t")
    if a.sets and not any(fnmatch.fnmatch(k, p) for p in a.sets):
        continue
    tail = url.split("cardimages/")[-1] if "cardimages/" in url else url.split("/")[-1]
    dest = os.path.join(a.out, tail.replace("/", "_"))
    if not os.path.exists(dest):
        todo.append((url, dest))
todo = list(dict(todo).items())
print(f"{len(todo)} images à télécharger")

def get(item):
    url, dest = item
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r, open(dest + ".part", "wb") as f:
                f.write(r.read())
            os.replace(dest + ".part", dest)
            return True
        except Exception:
            time.sleep(1 + i)
    return False

ok = 0
with ThreadPoolExecutor(a.workers) as ex:
    for i, r in enumerate(ex.map(get, todo), 1):
        ok += r
        if i % 100 == 0:
            print(f"  {i}/{len(todo)}")
print(f"terminé : {ok} réussies, {len(todo) - ok} échecs (relance pour réessayer)")
