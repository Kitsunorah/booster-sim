"""Sachets Weiss Schwarz « illustration », recomposés comme celui de Persona 30th : une grande image, le logo du jeu, le nom du set.
Décrits dans ws_sachets.json : clé du set -> [mode, source, options].
  display : photo de display du site officiel (fronton remis à plat ; 2733 x 2456 ou réduite, toujours le même gabarit)
  face    : boîte Premium/Extra du site officiel (face avant remise à plat ; 1500 x 1894)
  affiche : visuel entier entre deux bandeaux (petite image, titre en haut ou groupe à ne pas rogner)
  cover   : visuel de la licence venu d'une autre source, en plein sachet
Options : box [x0,y0,x1,y1] (recadrage de la source en fractions, modes cover et affiche), quad (coins relevés sur la source : hg, bg, bd, hd) avec ratio (largeur / hauteur à plat),
          cut (fraction de la face gardée), wide (fronton entier, épaules comprises), focus [x,y] (cadrage, 0 à 1), col (couleur de fond imposée), nom (nom imposé).
Usage : python3 gen_ws_art_packs.py [CLÉ ...]   (télécharge dans .ws_src/, écrit packs/ws/<clé>.webp)"""
import hashlib,json,os,re,sys,urllib.request
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageStat
import gen_pack
W,H,FB,FS,CR=gen_pack.W,gen_pack.H,gen_pack.FB,gen_pack.FS,gen_pack.CR
SRC=os.path.join(HERE,'.ws_src')
QD=((1324,124),(1324,1408),(2446,1536),(2446,124))      # fronton, sur 2733 x 2456
QW=((1180,124),(1180,1390),(2622,1554),(2622,124))      # fronton avec ses épaules, quand le logo du set y déborde
QF=((189,202),(229,1652),(1020,1856),(1022,286))        # face avant, sur 1500 x 1894
def source(u):
    if not u.startswith('http'):return os.path.join(HERE,u)
    os.makedirs(SRC,exist_ok=True);p=os.path.join(SRC,hashlib.md5(u.encode()).hexdigest()[:12]+os.path.splitext(u.split('?')[0].split('/revision')[0])[1])
    if not os.path.exists(p):
        b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (booster-sim, usage perso)'}),timeout=100).read()
        open(p,'wb').write(b)
    return p
def rgb(im,col='white'):
    im=im.convert('RGBA');f=Image.new('RGBA',im.size,col);f.alpha_composite(im);return f.convert('RGB')
def warp(im,quad,size):
    """Remise à plat en vraie perspective : quad = coins haut-gauche, bas-gauche, bas-droit, haut-droit."""
    import numpy as np
    w,h=size;A=[];B=[]
    for (x,y),(u,v) in zip(((0,0),(0,h),(w,h),(w,0)),quad):
        A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];B+=[u,v]
    return im.transform(size,Image.PERSPECTIVE,tuple(np.linalg.solve(np.array(A,float),np.array(B,float))),Image.BICUBIC)
def font(d,t,p,s,maxw):
    f=ImageFont.truetype(p,s)
    while d.textlength(t,font=f)>maxw and s>14:s-=1;f=ImageFont.truetype(p,s)
    return f
def names(st,opt):
    n=opt.get('nom') or re.sub(r'^(\[EX\]\s*)?((Premium|Extra) (Booster|Set)\s+|Booster Pack\s+)?','',st['n'])
    return re.sub(r'\s+',' ',n.replace('・',' ').replace('【','').replace('】','').replace('♭','')).strip()
def title(c,t,sub,y0,y1,ink,shade):
    """Nom du set centré entre y0 et y1, sur trois lignes au plus, et la ligne du type de sachet."""
    d=ImageDraw.Draw(c);s=40
    while True:
        f=ImageFont.truetype(FB,s);L=gen_pack.wrap(d,t,f,W-64)
        if (len(L)*s*1.14+34<=y1-y0 and len(L)<=3 and all(d.textlength(l,font=f)<=W-64 for l in L)) or s<=18:break
        s-=1
    lh=s*1.14;y=y0+(y1-y0-lh*len(L)-30)/2
    def put(x,y,t,f):
        if shade:d.text((x+2,y+2),t,font=f,fill=shade)
        d.text((x,y),t,font=f,fill=ink)
    for l in L:put((W-d.textlength(l,font=f))/2,y,l,f);y+=lh
    f=ImageFont.truetype(FS,17);put((W-d.textlength(sub,font=f))/2,y+8,sub,f)
def logo(c,w,cy):
    l=Image.open(os.path.join(HERE,'images','ws-logo.webp')).convert('RGBA');l=l.resize((w,round(w*l.height/l.width)),Image.LANCZOS)
    x,y=(W-w)//2,round(cy-l.height/2);sh=Image.new('RGBA',c.size,(0,0,0,0));sh.paste((0,0,0,110),(x+2,y+5),l.getchannel('A'))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)));c.alpha_composite(l,(x,y))
def finish(c,out):
    d=Image.new('RGBA',(W,H),(0,0,0,0));dd=ImageDraw.Draw(d)
    for x in range(0,W,5):
        for y0,y1 in((0,CR),(H-CR,H)):dd.line((x,y0,x,y1),fill=(255,255,255,46),width=2);dd.line((x+2,y0,x+2,y1),fill=(0,0,0,40),width=1)
    c.alpha_composite(d)
    g=Image.new('L',(W,H),0);gd=ImageDraw.Draw(g)
    for i in range(W+H):
        v=max(0,1-abs(i-(W+H)*.32)/90)*55+max(0,1-abs(i-(W+H)*.62)/40)*32
        if v>0:gd.line((i,0,i-H,H),fill=int(v),width=2)
    c.alpha_composite(Image.merge('RGBA',(Image.new('L',(W,H),255),)*3+(g,)))
    v=Image.new('L',(W,H),0);vd=ImageDraw.Draw(v)
    for i in range(18):vd.rectangle((i,i,W-1-i,H-1-i),outline=int(90*(1-i/18)))
    c.alpha_composite(Image.merge('RGBA',(Image.new('L',(W,H),0),)*3+(v,)))
    c.putalpha(gen_pack.mask());c.save(out,quality=87,method=6)
def base(col):
    """Fond uni un peu dégradé, avec l'encre lisible dessus."""
    g=Image.new('RGBA',(1,H))
    for y in range(H):
        k=1.06-.3*abs(y/H-.45);g.putpixel((0,y),tuple(min(255,int(v*k)) for v in col)+(255,))
    light=.3*col[0]+.59*col[1]+.11*col[2]>150
    return g.resize((W,H)),((24,20,30),None) if light else ((255,255,255),(0,0,0,150))
def med(im):return tuple(int(v) for v in ImageStat.Stat(im.convert('RGB')).median)
def framed(art,col,out,name,sub):
    """Illustration pleine largeur entre un bandeau au logo et un bandeau au nom, fondue dans la couleur de la boîte."""
    c,(ink,shade)=base(col);h=round(W*art.height/art.width);h=min(h,700);a=art.resize((W,round(W*art.height/art.width)),Image.LANCZOS).crop((0,0,W,h)).convert('RGBA')
    y=160;m=Image.new('L',(W,h),255);md=ImageDraw.Draw(m)
    for i in range(26):
        md.line((0,i,W,i),fill=int(255*i/26));md.line((0,h-1-i,W,h-1-i),fill=int(255*i/26))
    a.putalpha(m);c.alpha_composite(a,(0,y));logo(c,240,102);title(c,name,sub,y+h+2,H-CR-14,ink,shade);finish(c,out)
def make(key,st,mode,src,opt):
    out=os.path.join(HERE,'packs','ws',key+'.webp');raw=Image.open(source(src));im=rgb(raw);name=names(st,opt)
    sub='EXTRA BOOSTER' if 'Extra Booster' in st['n'] or opt.get('extra') else 'PREMIUM BOOSTER' if st.get('x') else 'BOOSTER PACK'
    if mode=='display':
        k=im.width/2733;wide=opt.get('wide');q=[(x*k,y*k) for x,y in(QW if wide else QD)]
        col=tuple(opt['col']) if 'col' in opt else med(im.crop(tuple(int(v*k) for v in(130,1760,330,1880))))
        art=warp(rgb(raw,col),q,(W*2,round(W*2*(.94 if wide else 1.21))))
        framed(art,col,out,name,sub)
    elif mode=='face':
        q=opt.get('quad',QF);cut=opt.get('cut',.8);fh=round(W/opt.get('ratio',.54))
        a=warp(im,q,(W*2,fh*2)).resize((W,fh),Image.LANCZOS);col=tuple(opt['col']) if 'col' in opt else med(a.crop((8,int(fh*.86),20,int(fh*.95))))
        if opt.get('framed'):return framed(a.crop((0,0,W,int(fh*cut))),col,out,name,sub)
        c,(ink,shade)=base(col);y=CR+6;h=int(fh*cut);a=a.crop((0,0,W,h)).convert('RGBA');m=Image.new('L',(W,h),255);md=ImageDraw.Draw(m)
        for i in range(18):md.line((0,h-1-i,W,h-1-i),fill=int(255*i/18))
        a.putalpha(m);c.alpha_composite(a,(0,y));y+=h
        if H-y>330:logo(c,300,y+88);y+=160          # place libre sous l'illustration : le logo du jeu y va
        title(c,name,sub,y,H-CR-10,ink,shade);finish(c,out)
    else:
        if 'quad' in opt:im=warp(im,opt['quad'],(W*2,round(W*2/opt['ratio'])))
        if 'box' in opt:x0,y0,x1,y1=opt['box'];im=im.crop((int(x0*im.width),int(y0*im.height),int(x1*im.width),int(y1*im.height)))
        if mode=='affiche':
            e=im.resize((40,40));col=tuple(opt['col']) if 'col' in opt else tuple(int(v*.8) for v in med(e.crop((0,33,40,40))))
            return framed(im,col,out,name,sub)
        s=max(W/im.width,H/im.height);im=im.resize((max(W,round(im.width*s)),max(H,round(im.height*s))),Image.LANCZOS)
        fx,fy=opt.get('focus',(.5,.3));x,y=int((im.width-W)*fx),int((im.height-H)*fy);c=im.crop((x,y,x+W,y+H)).convert('RGBA')
        g=Image.new('L',(1,H))
        for y in range(H):g.putpixel((0,y),int(min(235,max(0,(y-H*.66)/(H*.2))**1.2*215+max(0,1-y/(H*.2))*95)))
        dark=tuple(int(v*.22) for v in med(c.crop((0,int(H*.8),W,H))))
        c.alpha_composite(Image.merge('RGBA',[Image.new('L',(W,H),v) for v in dark]+[g.resize((W,H))]))
        logo(c,240,104);title(c,name,sub,H-215,H-CR-14,(255,255,255),(0,0,0,170));finish(c,out)
def main(keys):
    spec=json.load(open(os.path.join(HERE,'ws_sachets.json'),encoding='utf-8'))
    s=open(os.path.join(HERE,'index.html'),encoding='utf-8').read();ws=json.JSONDecoder().raw_decode(s[s.index('id="donnees">')+13:])[0]['ws']
    for k in keys or spec:
        mode,src,*o=spec[k]
        try:make(k,ws[k],mode,src,o[0] if o else {});print(k,'ok')
        except Exception as e:print(k,'ÉCHEC',repr(e))
if __name__=='__main__':main(sys.argv[1:])
