"""Découpe les planches d'icônes de Norah (fond transparent) et les range dans images/icones.webp.
usage : python3 gen_icones.py DOSSIER      DOSSIER contient planche-1-boutique.png et planche-2-jeux.png
La grille (5 colonnes, cases de 160 px) suit l'ordre de ICONES ci-dessous : le même que ICO_NAMES dans index.html et template.html.
Nouvelle icône : l'ajouter À LA FIN d'une planche ou d'une nouvelle planche, puis dans ICO_NAMES et ICO_CHAR."""
import os,sys
from PIL import Image
CASE,COLS,MARGE=160,5,3
# planche : (fichier, colonnes, lignes, zone utile x0 y0 x1 y1, noms de gauche à droite puis de haut en bas)
ICONES=[('planche-1-boutique.png',4,2,(0,300,864,860),'boutique collection missions calendrier de piece booster clef'),
        ('planche-2-jeux.png',6,3,(20,355,850,815),'gilet ws mlp kc rb lc ff swu op dg ga fw ua gd sve vg bss')]
src=sys.argv[1];here=os.path.dirname(os.path.abspath(__file__));out=[]
for f,nc,nl,(x0,y0,x1,y1),noms in ICONES:
    im=Image.open(os.path.join(src,f)).convert('RGBA');w,h=(x1-x0)/nc,(y1-y0)/nl
    for i,nom in enumerate(noms.split()):
        c,l=i%nc,i//nc
        t=im.crop((round(x0+c*w),round(y0+l*h),round(x0+(c+1)*w),round(y0+(l+1)*h)))
        a=t.getchannel('A').point(lambda v:0 if v<10 else v);t.putalpha(a)          # poussière presque invisible autour des icônes
        t=t.crop(a.point(lambda v:255 if v>=24 else 0).getbbox())                   # cadrage sur le dessin, halo compris
        k=(CASE-2*MARGE)/max(t.size);t=t.convert('RGBa').resize((round(t.width*k),round(t.height*k)),Image.LANCZOS).convert('RGBA')
        out.append((nom,t))
S=Image.new('RGBA',(CASE*COLS,CASE*-(-len(out)//COLS)))
for i,(nom,t) in enumerate(out):S.paste(t,(i%COLS*CASE+(CASE-t.width)//2,i//COLS*CASE+(CASE-t.height)//2))
dst=os.path.join(here,'images','icones.webp');S.save(dst,quality=88,method=6)
print(len(out),'icônes',S.size,os.path.getsize(dst)//1024,'Ko :',' '.join(n for n,_ in out))
