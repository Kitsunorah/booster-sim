"""Sachet FFTCG à partir de l'illustration officielle du set (page fftcg.square-enix-games.com/na/releases).
Usage : python3 gen_ff_pack.py ILLUSTRATION packs/ff/N.webp "Nom du set" [cadrage 0-1]"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import gen_pack
W,H=gen_pack.W,gen_pack.H
logo=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'images/ff-logo.png')).convert('RGBA')
def make(src,out,name,focus=0.5):
    art=Image.open(src).convert('RGB');s=max(W/art.width,H/art.height);art=art.resize((int(art.width*s)+1,int(art.height*s)+1),Image.LANCZOS)
    x0=int((art.width-W)*focus);art=art.crop((x0,0,x0+W,H)).convert('RGBA')
    g=Image.new('L',(1,H));[g.putpixel((0,y),int(max(0,(y-H*.55)/(H*.45))**1.4*215)) for y in range(H)]
    art=Image.alpha_composite(art,Image.merge('RGBA',[Image.new('L',(W,H),0)]*3+[g.resize((W,H))]))
    lg=logo.resize((400,int(400*logo.height/logo.width)),Image.LANCZOS);art.alpha_composite(lg,((W-lg.width)//2,int(H*.66)))
    d=ImageDraw.Draw(art);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',38)
    while d.textlength(name,font=f)>W-60:f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',f.size-2)
    y=int(H*.66)+lg.height+8;tw=d.textlength(name,font=f)
    d.text(((W-tw)/2+2,y+2),name,font=f,fill=(0,0,0,200));d.text(((W-tw)/2,y),name,font=f,fill=(255,236,190,255))
    f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20);t='BOOSTER PACK';tw=d.textlength(t,font=f2);d.text(((W-tw)/2,H-70),t,font=f2,fill=(255,255,255,200))
    d.ellipse((W/2-16,30,W/2+16,62),fill=(0,0,0,0))   # trou de suspension
    m=gen_pack.mask();hole=ImageDraw.Draw(m);hole.ellipse((W/2-16,30,W/2+16,62),fill=0)
    art.putalpha(Image.composite(art.getchannel('A'),Image.new('L',(W,H),0),m));art.save(out,quality=88,method=6)
if __name__=='__main__':make(sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]) if len(sys.argv)>4 else .5)
