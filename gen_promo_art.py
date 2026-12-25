"""Carte promo exclusive à partir d'un visuel fourni par Norah (pleine illustration + cadre doré).
usage: gen_promo_art.py DOSSIER_VISUELS [id ...]   (fichiers <id>.jpg/.png, id = themes.json)"""
import json,os,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
REPO=os.path.dirname(os.path.abspath(__file__));SRC=sys.argv[1]
TH=json.load(open(REPO+'/themes.json',encoding='utf-8'))
# cartes du croupier (succès communs, CROUPIER dans index.html)
TH+=[{'id':'croupier_tour','name':'Tour de table','sub':'16 jeux visités'},{'id':'croupier_touche','name':'Touche-à-tout','sub':'14 jeux, une collection terminée dans chacun'},{'id':'croupier_biblio','name':'Bibliothèque infernale','sub':'10 000 cartes différentes'},{'id':'croupier_fidele','name':'Client fidèle','sub':'100 bonus du jour'},{'id':'croupier_habitues','name':'La table des habitués','sub':'Les huit habitués, deux affaires chacun'},{'id':'croupier_fauteuil','name':'Le second fauteuil','sub':'Deux tasses, une place libre'}]
F=lambda n,s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+n,s)
GN={'ga':'Grand Archive','sve':'Shadowverse: Evolve','vg':'Cardfight!! Vanguard','bss':'Battle Spirits Saga','ws':'Weiss Schwarz','mlp':'My Little Pony TCG','kc':'MLP Kayou','nk':'Naruto Kayou','crb':'CookieRun: Braverse','rb':'Riftbound','lc':'Disney Lorcana','ff':'Final Fantasy TCG','swu':'Star Wars Unlimited','op':'One Piece Card Game','dg':'Digimon Card Game','fw':'Dragon Ball Fusion World','ua':'Union Arena','gd':'Gundam Card Game'}
W,H=600,840
# visuels larges recadrés en portrait : centre horizontal du sujet (0 = gauche, 1 = droite)
FOCUS={'sve_gourmet':.5,'fw_famille_son':.5,'fw_ginyu':.5,'ua_black_clover':.5,'ua_fma':.5,'dg_chevaliers':.5,'lc_sherwood':.5,'mlp_royals':.4,'mlp_pie':.5,'swu_rogue_one':.5,'swu_bad_batch':.5,'swu_resistance':.5,'swu_andor':.42,'swu_solo':.5,'swu_conseil_jedi':.5,'swu_jabba':.3,'swu_clone_wars':.5,'swu_premier_ordre':.5,'ff6_rebelles':.22,'ff5_cristal':.42,'ff16_bouclier':.62,'p5_thieves':.47,'rb_demacia':.42,'rb_noxus':.27,'rb_ionia_masters':.33,'rb_shurima':.5,'mlp_pillars':.5,'rb_shadow_isles':.4,'rb_freljord':.5}
def cover(im,w,h,bias=.3):
    s=max(w/im.width,h/im.height);im=im.resize((max(w,round(im.width*s)),max(h,round(im.height*s))),Image.LANCZOS)
    l=(im.width-w)//2;t=int((im.height-h)*bias);return im.crop((l,t,l+w,t+h))
def art(im,fx=None):
    r=im.width/im.height
    if fx is not None:
        s=max(W/im.width,H/im.height);big=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
        if s>1.6:big=big.filter(ImageFilter.UnsharpMask(2,80,2))
        l=min(max(0,round(big.width*fx-W/2)),big.width-W);t=(big.height-H)//2;return big.crop((l,t,l+W,t+H))
    if .5<=r<=.95:return cover(im,W,H)
    bg=cover(im,W,H,.5).filter(ImageFilter.GaussianBlur(22));bg=Image.blend(bg,Image.new('RGB',(W,H),(10,6,12)),.35)
    s=min(W/im.width,(H-150)/im.height);fg=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    bg.paste(fg,((W-fg.width)//2,max(40,(H-150-fg.height)//2+30)));return bg
for th in TH:
    if len(sys.argv)>2 and th['id'] not in sys.argv[2:]:continue
    fn=next((os.path.join(SRC,th['id']+e) for e in ('.jpg','.jpeg','.png','.webp') if os.path.exists(os.path.join(SRC,th['id']+e))),None)
    if not fn:print('absent',th['id']);continue
    low=52 if 'sub' in th else 0                       # cartes du croupier : image 3:4 entière, titre plus bas pour ne rien cacher
    if low:src=Image.open(fn).convert('RGB');img=Image.new('RGB',(W,H),(8,4,10));img.paste(cover(src,W,800),(0,0));img=img.convert('RGBA')
    else:img=art(Image.open(fn).convert('RGB'),FOCUS.get(th['id'])).convert('RGBA')
    ov=Image.new('RGBA',(W,H),(0,0,0,0));od=ImageDraw.Draw(ov)
    for y in range(64):od.line([(0,y),(W,y)],fill=(0,0,0,int(170*(1-y/64))))
    y0=660 if low else 560
    for y in range(y0,H):t=(y-y0)/(H-y0);od.line([(0,y),(W,y)],fill=(8,4,10,int(235*min(1,t*1.6))))
    img=Image.alpha_composite(img,ov)
    hv=Image.new('RGBA',(W,H),(0,0,0,0));hd=ImageDraw.Draw(hv)
    for k in range(-H,W,110):hd.polygon([(k,0),(k+46,0),(k+46+H*.5,H),(k+H*.5,H)],fill=(255,255,255,12))
    img=Image.alpha_composite(img,hv).convert('RGB');d=ImageDraw.Draw(img)
    f=F('DejaVuSans-Bold.ttf',15);s='PROMO EXCLUSIVE · BOUTIQUE DU LIÈVRE';d.text(((W-d.textlength(s,font=f))/2,24),s,font=f,fill=(255,214,140))
    name=th['name'];sz=44
    while d.textlength(name,font=F('DejaVuSerif-Bold.ttf',sz))>W-80:sz-=2
    f=F('DejaVuSerif-Bold.ttf',sz);d.text(((W-d.textlength(name,font=f))/2,676+low),name,font=f,fill=(255,240,215),stroke_width=2,stroke_fill=(20,8,14))
    f=F('DejaVuSans.ttf',15);s=th['sub']+' · Carte du croupier' if 'sub' in th else ('My Little Pony' if th.get('gs') else GN[th['g']])+' · Récompense de collection';d.text(((W-d.textlength(s,font=f))/2,734+low-6),s,font=f,fill=(235,205,215))
    f=F('DejaVuSans-Bold.ttf',13);d.text((40,784+low//3),'EX · '+th['id'].upper().replace('_','-'),font=f,fill=(255,210,90))
    s2='N° 001/001';d.text((W-40-d.textlength(s2,font=f),784+low//3),s2,font=f,fill=(255,210,90))
    for i,cc in enumerate([(120,80,20),(255,214,120),(180,130,40),(255,230,160)]):d.rounded_rectangle([i*3,i*3,W-1-i*3,H-1-i*3],radius=26-i*3,outline=cc,width=3)
    img.save(REPO+'/images/promo/'+th['id']+'.webp',quality=88,method=6);print('ok',th['id'],os.path.basename(fn))
