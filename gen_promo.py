import json,re,os,sys,hashlib,subprocess,io
from PIL import Image,ImageDraw,ImageFont,ImageFilter
REPO='/home/user/booster-sim';D=json.load(open('/tmp/data.json'));TH=json.load(open(REPO+'/themes.json'))
CACHE='/root/gen/cache';os.makedirs(CACHE,exist_ok=True);os.makedirs(REPO+'/images/promo',exist_ok=True)
PRI0={'ws':['SP','SSP','SR','RRR','RR','R','U','C','CR','CC'],'mlp':['SPR','SR','R','U','C'],'kc':['UR','SSR','LSR','HR','SR','R'],'rb':['Alt Art','Special Alt','Overnumber','Epic','Rare','Uncommon','Common'],'lc':['Enchanted','Epic','Iconic','Legendary','Super Rare','Rare','Uncommon','Common']}
def cards(g,sets):
    if g=='ws':
        for k in (sets or D['ws']):
            for c in D['ws'][k]['c']:yield c[1],c[2],c[3]
    elif g=='mlp':
        for c in D['mlp']['cards']:yield c[1],c[2],(c[10] or REPO+'/cards/'+c[0]+'.webp')
    elif g=='lc':
        LC=json.load(open(REPO+'/games/lc.json'))
        for k,s in LC['sets'].items():
            if sets and k not in sets:continue
            for c in s['cards']:yield c[1],c[2],c[3]
    elif g=='rb':
        RB=json.load(open(REPO+'/games/rb.json'))
        for k,s in RB['sets'].items():
            if sets and k not in sets:continue
            for c in s['cards']:yield c[1],c[2],c[3].split('?')[0]+'?w=700&fm=png'
    else:
        for k,s in D['kc']['sets'].items():
            for c in s['cards']:yield c[1],c[2],c[3]
PRI=PRI0
def rank(g,r):
    p=PRI[g];return p.index(r) if r in p else len(p)
def load(u):
    if not u.startswith('http'):return Image.open(u).convert('RGB')
    f=CACHE+'/'+hashlib.md5(u.encode()).hexdigest()
    if not os.path.exists(f):
        subprocess.run(['curl','-sSL','-A','Mozilla/5.0','-o',f,u],check=True)
    return Image.open(f).convert('RGB')
def cover(im,w,h,g):
    W,H=im.size
    # zone d'illustration : haut de la carte (WS/MLP), centre (Kayou)
    top,bot=(0.07,0.58) if g!='kc' else (0.12,0.70)
    im=im.crop((int(W*.06),int(H*top),int(W*.94),int(H*bot)))
    W,H=im.size;s=max(w/W,h/H);im=im.resize((max(w,int(W*s+.5)),max(h,int(H*s+.5))),Image.LANCZOS)
    W,H=im.size;l=(W-w)//2;t=int((H-h)*.25);return im.crop((l,t,l+w,t+h))
F=lambda n,s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+n,s)
def hexc(h):h=h.lstrip('#');return tuple(int(h[i:i+2],16) for i in (0,2,4))
GRID={3:(3,1),4:(2,2),5:(3,2),6:(3,2),8:(4,2),9:(3,3)}
for th in TH:
    if len(sys.argv)>1 and th['id'] not in sys.argv[1:]:continue
    g=th['g'];pool=list(cards(g,th['sets']));picks=[]
    for lab,rx in th['m']:
        r=re.compile(rx);cand=[c for c in pool if r.search(c[0]) and c[2] and (c[2].startswith('http') or os.path.exists(c[2]))]
        cand.sort(key=lambda c:rank(g,c[1]));picks.append((lab,cand[0]))
    W,H=600,840;col=hexc(th['color'])
    img=Image.new('RGB',(W,H),(20,10,18));d=ImageDraw.Draw(img)
    for y in range(H):
        t=y/H;c=tuple(int(col[i]*(.55-.4*t)+18*(1-t)) for i in range(3));d.line([(0,y),(W,y)],fill=c)
    cols,rows=GRID.get(len(picks),(3,(len(picks)+2)//3))
    ax,ay,aw,ah=36,74,W-72,540;gap=6;tw=(aw-gap*(cols-1))//cols;thh=(ah-gap*(rows-1))//rows
    for i,(lab,c) in enumerate(picks):
        x=ax+(i%cols)*(tw+gap);y=ay+(i//cols)*(thh+gap)
        try:img.paste(cover(load(c[2]),tw,thh,g),(x,y))
        except Exception as e:print('img fail',th['id'],lab,e)
        d.rectangle([x,y+thh-24,x+tw,y+thh],fill=(0,0,0))
        f=F('DejaVuSans-Bold.ttf',13);tl=d.textlength(lab,font=f);d.text((x+(tw-tl)/2,y+thh-20),lab,font=f,fill=(255,236,200))
    # reflet holo léger
    ov=Image.new('RGBA',(W,H),(0,0,0,0));od=ImageDraw.Draw(ov)
    for k in range(-H,W,90):od.polygon([(k,0),(k+40,0),(k+40+H*.5,H),(k+H*.5,H)],fill=(255,255,255,18))
    img=Image.alpha_composite(img.convert('RGBA'),ov).convert('RGB');d=ImageDraw.Draw(img)
    d.rectangle([ax-2,ay-2,ax+aw+1,ay+ah+1],outline=(255,210,90),width=2)
    f=F('DejaVuSans-Bold.ttf',15);s='PROMO EXCLUSIVE · BOUTIQUE DU LIÈVRE';d.text(((W-d.textlength(s,font=f))/2,36),s,font=f,fill=(255,214,140))
    name=th['name'];sz=44
    while d.textlength(name,font=F('DejaVuSerif-Bold.ttf',sz))>W-80:sz-=2
    f=F('DejaVuSerif-Bold.ttf',sz);d.text(((W-d.textlength(name,font=f))/2,640),name,font=f,fill=(255,240,215))
    f=F('DejaVuSans.ttf',15);s={'ws':'Weiss Schwarz','mlp':'My Little Pony TCG','kc':'MLP Kayou','rb':'Riftbound','lc':'Disney Lorcana'}[g]+' · Récompense de collection'
    d.text(((W-d.textlength(s,font=f))/2,700),s,font=f,fill=(235,205,215))
    f=F('DejaVuSans-Bold.ttf',13);s='EX · '+th['id'].upper().replace('_','-');d.text((40,784),s,font=f,fill=(255,210,90))
    s='🂠';f2=F('DejaVuSans.ttf',13);s2='N° 001/001';d.text((W-40-d.textlength(s2,font=f2),784),s2,font=f2,fill=(255,210,90))
    # cadre doré
    for i,cc in enumerate([(120,80,20),(255,214,120),(180,130,40),(255,230,160)]):d.rounded_rectangle([i*3,i*3,W-1-i*3,H-1-i*3],radius=26-i*3,outline=cc,width=3)
    img.save(REPO+'/images/promo/'+th['id']+'.webp',quality=88,method=6);print('ok',th['id'],[p[1][0] for p in picks])
