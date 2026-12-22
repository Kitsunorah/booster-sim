"""Sachet Persona 30th Anniversary, d'après le vrai sachet : illustration du fronton de la boîte officielle, bandes noires, liseré rouge.
(Le vrai sachet n'existe qu'en 138 px de large sur la fiche produit.)
Usage : python3 gen_p30_pack.py BP-box_P30.png packs/ws/PRS_S138.webp"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont
import gen_pack
W,H,FB,FS=gen_pack.W,gen_pack.H,gen_pack.FB,gen_pack.FS
box=Image.open(sys.argv[1]).convert('RGBA')
flat=Image.new('RGBA',box.size,'white');flat.alpha_composite(box)
# fronton remis à plat (coins relevés sur l'image 2733 x 2456)
art=flat.transform((1390,1390),Image.QUAD,(1250,120,1250,1405,2630,1560,2630,120),Image.BICUBIC).convert('RGB')
w=600;art=art.resize((w,round(w*1.06)),Image.LANCZOS)
c=Image.new('RGB',(W,H),'white');c.paste(art,((W-w)//2+4,205))
d=ImageDraw.Draw(c)
for y0,y1 in((0,150),(H-62,H)):d.rectangle((0,y0,W,y1),fill=(24,19,20))
for x in range(0,W,5):
    for y0,y1 in((0,34),(H-34,H)):d.line((x,y0,x,y1),fill=(70,62,64),width=2)
d.rectangle((0,158,W,196),fill=(222,20,34))
def mid(y,t,p,s,col):
    f=ImageFont.truetype(p,s);d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=col)
mid(66,'WEISS SCHWARZ',FB,40,'white');mid(164,'Booster Pack Persona 30th Anniversary',FS,21,'white')
mid(H-128,'PERSONA 30TH',FB,38,(24,19,20));mid(H-54,'8 CARTES',FS,16,'white')
c=c.convert('RGBA')
g=Image.new('L',(W,H),0);gd=ImageDraw.Draw(g)                # reflet et volume, comme les autres sachets
for i in range(W+H):
    v=max(0,1-abs(i-(W+H)*.32)/90)*60+max(0,1-abs(i-(W+H)*.62)/40)*35
    if v>0:gd.line((i,0,i-H,H),fill=int(v),width=2)
c.alpha_composite(Image.merge('RGBA',(Image.new('L',(W,H),255),)*3+(g,)))
v=Image.new('L',(W,H),0);vd=ImageDraw.Draw(v)
for i in range(18):vd.rectangle((i,i,W-1-i,H-1-i),outline=int(90*(1-i/18)))
c.alpha_composite(Image.merge('RGBA',(Image.new('L',(W,H),0),)*3+(v,)))
c.putalpha(gen_pack.mask());c.save(sys.argv[2],quality=86,method=6)
