"""Habitués du tournoi du samedi : découpe la planche de Norah en huit portraits (fond parchemin gardé).
Usage : python3 gen_habitues.py habitues-planche.png      (original : /mnt/project-files/simulateur/tournoi/)
-> images/habitues/<id>.webp, 396 x 558. Le haut carré du portrait sert de jeton : la tête doit y tenir.
Dépendance : pillow"""
import os, sys
from PIL import Image

IDS = ["renard", "hibou", "souris", "chatte", "blaireau", "serpent", "corbeau", "biche"]   # de gauche à droite, puis de haut en bas
CX, TOP, W, H = (160, 437, 716, 995), (42, 440), 264, 372
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images", "habitues")
os.makedirs(dst, exist_ok=True)
im = Image.open(sys.argv[1]).convert("RGB")
for i, n in enumerate(IDS):
    x, y = CX[i % 4] - W // 2, TOP[i // 4]
    im.crop((x, y, x + W, y + H)).resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS).save(os.path.join(dst, n + ".webp"), quality=86, method=6)
