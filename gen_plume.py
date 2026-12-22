"""Plume dorée de la mise en scène des cartes signées (images/plume-or.webp), tirée de la plume de Norah.
usage : python3 gen_plume.py CHEMIN/planche-4-decor-et-sons.png      (demande numpy et scipy)
Détoure la plume (sans l'encrier) et la redore : la bordeaux devient or, le métal ne change pas. Imprime la place de la pointe (NIB dans template.html)."""
import os,sys
import numpy as np
from PIL import Image
from scipy import ndimage
im=Image.open(sys.argv[1]);W=(1310-35)/5;H=(737-23)/3
im=im.crop((int(35+W),int(23+H),int(35+2*W),int(23+2*H))).convert('RGBA')
c=np.array(im).astype(float)
if c[...,3].min()>250:                                            # planche sur fond blanc
    m=c[...,:3].min(2);z,n=ndimage.label(m>215);bord=set(np.unique(np.r_[z[0],z[-1],z[:,0],z[:,-1]]))-{0}
    f=np.isin(z,list(bord));f|=ndimage.binary_dilation(f,iterations=2)&(m>120)
    a=np.where(f,1-m/255,1);k=np.clip(a,.05,1)[...,None];c[...,:3]=np.clip((c[...,:3]-255*(1-k))/k,0,255);c[...,3]=np.clip((a-.05)/.95,0,1)*255
z,n=ndimage.label(c[...,3]>60);s=ndimage.sum(z>0,z,range(1,n+1));g=np.argsort(s)[::-1][:2]+1
b=[ndimage.find_objects(z)[i-1] for i in g];p=g[int(np.argmin([q[0].start for q in b]))]                # la plume monte plus haut que l'encrier
c[...,3]*=ndimage.binary_dilation(z==p,iterations=2)
rgb=c[...,:3];lum=rgb@[.35,.45,.2];rouge=np.clip((rgb[...,0]-rgb[...,1]-(rgb[...,1]-rgb[...,2]).clip(0)*1.0)/40,0,1)[...,None]
t=np.clip((lum-20)/115,0,1);X=[0,.35,.7,1];or_=np.dstack([np.interp(t,X,v) for v in ([58,176,244,255],[26,112,196,244],[8,34,92,196])])
c[...,:3]=rgb*(1-rouge)+or_*rouge
c[...,:3]*=np.where(c[...,3]<225,.3,1)[...,None];c[...,3]=np.clip((c[...,3]-50)/205,0,1)*255              # contour : pas de liseré blanc
o=Image.fromarray(c.round().clip(0,255).astype('uint8'),'RGBA');o=o.crop(o.getchannel('A').point(lambda v:255*(v>30)).getbbox())
o.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'images/plume-or.webp'),quality=92,alpha_quality=95)
A=np.array(o)[...,3]>120;y=np.where(A.any(1))[0].max();x=np.where(A[y])[0].mean()
print(o.size,'pointe : %.3f %.3f'%(x/o.width,y/o.height))
