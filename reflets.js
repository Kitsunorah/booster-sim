/* Reflets de rareté et variantes des cartes (choisis par Norah le 2026-12-25).
   Un seul contexte WebGL dessine la lumière, recopiée dans des calques posés sur l'illustration. Il ne lit jamais l'image :
   les cartes hébergées ailleurs marchent aussi. Calques : matière (.ma en hard-light, .mo en incrustation) et éclats (.ec).
   Sans WebGL 2, RFX.on est faux et les anciens effets en CSS (template.html) restent en place.
   Une carte n'est habillée qu'une fois retournée et visible à l'écran : rien ne la trahit avant. */
var RFX=(()=>{
const FRAG=`#version 300 es
precision highp float;
uniform vec2 R,L;uniform float T,S,F;uniform int A,B,P,X;uniform vec3 C;out vec4 o;
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec2 h2(vec2 p){float n=h1(p);return vec2(n,h1(p+n+7.1));}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+1.),f.x),f.y);}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*ns(p);p=mat2(1.6,1.2,-1.2,1.6)*p+3.1;a*=.5;}return s;}
vec3 sp(float x){return .5+.5*cos(6.2832*(x+vec3(0.,.33,.67)));}
vec2 vor(vec2 p,out vec2 id){vec2 n=floor(p),f=fract(p);float d=9.,e=9.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),r=g+h2(n+g)*.9-f;float q=dot(r,r);if(q<d){e=d;d=q;id=n+g;}else if(q<e)e=q;}return sqrt(vec2(d,e));}
float seg(float x,float w){return exp(-x*x/(w*w));}
/* croix lumineuse */
float star(vec2 q,float s){vec2 a=abs(q)/s;return exp(-dot(q,q)/(s*s*.012))+.8*exp(-a.x*60.-a.y*5.)+.8*exp(-a.y*60.-a.x*5.);}
/* paillettes : chaque grain a sa propre inclinaison et ne s'allume que face à la lumière */
float glit(vec2 p,vec2 q,float d,float w){vec2 g=p*d,i=floor(g),f=fract(g)-.5;vec2 r=h2(i+3.7);vec2 n=(r-.5)*2.;float k=exp(-dot(n-q*1.6,n-q*1.6)*w);vec2 c=(h2(i+9.)-.5)*.5;return k*smoothstep(.26,.05,length(f-c));}
float stars(vec2 p,float d,float den,out float tw){vec2 g=p*d,i=floor(g),f=fract(g)-.5;float r=h1(i+S);vec2 c=(h2(i+2.3)-.5)*.6;tw=.55+.45*sin(T*(1.+3.*h1(i+5.))+r*40.);return r>den?star(f-c,.35+.6*h1(i+8.)):0.;}
/* pétale de cerisier */
float petal(vec2 q,float s){q/=s;float r=length(q*vec2(1.55,1.)),n=smoothstep(.0,.22,abs(q.x)+(q.y+.86)*.55);return smoothstep(1.,.9,r)*n;}
void eff(int k,vec2 u,vec2 p,vec2 q,vec2 t,float sh,inout vec3 d,inout vec4 g){
 float e=min(min(u.x,1.-u.x),min(p.y,R.y/R.x-p.y));
 if(k==1){ /* léger : nacre */
  float f=fb(p*2.3+t*.35)*1.7+dot(p,vec2(.5,.8))+dot(t,vec2(1.1,.8));
  vec3 c=mix(vec3(.5),sp(f*.8),.26)*vec3(.98,.97,1.05);d+=(c-.47)*(.36+.60*sh)+.17*sh*sh;g+=vec4(1.,.97,1.,1.)*glit(p,q,46.,13.)*.55;
 }else if(k==2){ /* argent brossé */
  float b=ns(vec2(p.x*2.5+7.,p.y*300.))*.6+ns(vec2(p.x*5.,p.y*620.))*.4;
  float a=seg(q.y+q.x*.28+(b-.5)*.22,.17),c=seg(q.y+q.x*.28+.62+(b-.5)*.3,.13)+seg(q.y+q.x*.28-.62+(b-.5)*.3,.13);
  d+=vec3(.93,.98,1.06)*((a*.46+c*.20)*(.55+.75*b)+(b-.5)*.16-.05);
 }else if(k==3){ /* feuille d'or froissée */
  vec2 w=p*3.2;float a=fb(w),bx=fb(w+vec2(.06,0.)),by=fb(w+vec2(0.,.06));vec2 n=vec2(bx-a,by-a)*9.;
  float s=exp(-dot(n-q*.9,n-q*.9)*3.2);vec3 c=mix(vec3(.62,.36,.06),vec3(1.,.86,.42),s);
  d+=(c-.45)*(.28+.70*s);
  float x=glit(p,q,34.,9.);g+=vec4(1.,.88,.5,1.)*x*.95;
 }else if(k==4){ /* saphir : taille en triangles */
  vec2 w=mat2(1.,0.,-.577,1.155)*p*5.4;vec2 i=floor(w),f=fract(w);float z=step(1.,f.x+f.y);vec2 id=i+z*.37;
  vec2 n=(h2(id)-.5)*1.7;float s=exp(-dot(n-q*1.1,n-q*1.1)*2.8);
  float ed=min(min(f.x,f.y),abs(f.x+f.y-1.)*.7);ed=min(ed,min(1.-f.x,1.-f.y));
  d+=(mix(vec3(.10,.24,.78),vec3(.62,.86,1.),s)-.5)*(.30+.78*s)+vec3(.5,.75,1.)*smoothstep(.03,.0,ed)*(.03+.17*sh);
  g+=vec4(.85,.95,1.,1.)*pow(s,14.)*.55;
 }else if(k==5){ /* émeraude : taille à degrés */
  vec2 c=vec2(.5,R.y/R.x*.5),a=(p-c)/vec2(.5,R.y/R.x*.5);vec2 b=abs(a);float cu=(b.x+b.y)*.70,m=max(max(b.x,b.y),cu);
  float ri=floor(m*6.),fr=fract(m*6.);vec2 n=m==cu?normalize(sign(a)):(b.x>b.y?vec2(sign(a.x),0.):vec2(0.,sign(a.y)));
  n*=.25+.17*ri;n+=(h1(vec2(ri,dot(sign(n),vec2(3.,5.))))-.5)*.3;float s=ri<1.?sh*.35:exp(-dot(n-q*1.25,n-q*1.25)*2.4);
  d+=(mix(vec3(.04,.45,.28),vec3(.62,1.,.80),s)-.5)*(.32+.80*s)+vec3(.55,1.,.8)*smoothstep(.05,.0,min(fr,1.-fr))*(.03+.17*sh)*step(.5,ri);
  g+=vec4(.88,1.,.94,1.)*pow(s,16.)*.45;
 }else if(k==6){ /* rubis : éclats taillés */
  vec2 id;vec2 v=vor(p*5.2+S,id);vec2 n=(h2(id)-.5)*1.7;float s=exp(-dot(n-q*1.1,n-q*1.1)*2.8);float ed=v.y-v.x;
  d+=(mix(vec3(.72,.03,.14),vec3(1.,.66,.70),s)-.5)*(.30+.78*s)+vec3(1.,.6,.65)*smoothstep(.05,.0,ed)*(.03+.18*sh);
  g+=vec4(1.,.9,.88,1.)*pow(s,14.)*.55;
 }else if(k==7){ /* arc-en-ciel : trame de losanges */
  vec2 w=mat2(.707,.707,-.707,.707)*p*17.;vec2 i=floor(w),f=abs(fract(w)-.5);float m=max(f.x,f.y);
  float c=mod(i.x+i.y,2.);float x=dot(p,vec2(.95,.55))+dot(t,vec2(1.5,1.1))+c*.055+m*.12;
  float s=.35+.65*seg(dot(q,vec2(.8,.6)),.42);
  d+=(sp(x)-.44)*(.26+.42*s)*(1.-.35*smoothstep(.43,.5,m));
  g+=vec4(1.)*glit(p+.3,q,26.,12.)*.8;
 }else if(k==8){ /* poussière d'étoiles, trois profondeurs */
  float v=fb(p*2.1+t*.25);d+=(mix(vec3(.36,.18,.85),vec3(1.,.52,.86),smoothstep(.3,.7,v))-.5)*(.16+.22*sh)+(sp(v*2.+dot(t,vec2(1.)))-.5)*.14;
  float w,a=0.;a+=stars(p+t*.05,9.,.80,w)*w*.7;a+=stars(p+t*.13+4.,5.5,.80,w)*w;a+=stars(p+t*.26+9.,3.3,.84,w)*w*1.2;
  g+=vec4(.97,.93,1.,1.)*min(a,1.)+vec4(1.,.9,1.,1.)*glit(p,q,42.,10.)*.8;
 }else if(k==11){ /* holo : gravure circulaire façon disque laser */
  vec2 c=p-vec2(.5,.62);float r=length(c),a=atan(c.y,c.x),la=atan(L.y*R.y/R.x-.62+.001,L.x-.5+.001);
  float w=pow(abs(cos(a-la)),26.)+.7*pow(abs(cos(a-la-1.15)),40.)+.6*pow(abs(cos(a-la+1.0)),34.);
  float x=r*2.6-dot(t,vec2(1.2,1.));vec3 co=mix(sp(x),vec3(.62,.90,1.),.42);
  float gr=.86+.14*sin(r*420.);d+=(co-.34)*w*.62*gr*smoothstep(.0,.12,r)+(co-.5)*.10+vec3(-.02,.02,.05);
  g+=vec4(.92,.98,1.,1.)*exp(-r*r*260.)*.35;
 }else if(k==12){ /* gravée : sillons qui suivent des courbes de niveau */
  float w=p.y+.030*sin(p.x*8.+1.)+.012*sin(p.x*19.+p.y*4.);float l=sin(w*430.);vec2 n=normalize(vec2(-.24*cos(p.x*8.+1.),1.));
  float b=seg(dot(q,n),.24);d+=vec3(1.,.985,.95)*(l*(.05+.24*b)+b*.16);
 }else if(k==13){ /* noir : grain de pellicule et poussières dans le faisceau */
  d+=(h1(floor(p*R.x*.55)+floor(T*14.))-.5)*.10-.16*(1.-sh);
  float w,x=0.;for(int i=0;i<3;i++){float s=5.+3.*float(i);vec2 m=p*s+vec2(T*.10*(1.+float(i)*.4),-T*.13)+float(i)*7.;vec2 j=floor(m);x+=smoothstep(.07,.0,length(fract(m)-.5-(h2(j)-.5)*.7))*step(.45,h1(j+1.));}
  g+=vec4(1.,.95,.84,1.)*x*sh*.75;
 }else if(k==14){ /* sakura : pétales à trois profondeurs */
  d+=vec3(.20,-.02,.08)*(.35+.65*sh)+vec3(.10,.0,.05)*u.y;
  for(int i=0;i<3;i++){float fi=float(i),s=7.4-fi*1.9;vec2 m=p+t*(.05+.09*fi);m.y-=T*(.05+.035*fi);m.x+=T*(.012+.01*fi)+.05*sin(m.y*5.+T*.6+fi*2.);
   m*=s;vec2 j=floor(m),f=fract(m)-.5;vec2 r=h2(j+fi*13.);if(r.x>.40){vec2 c=(h2(j+4.)-.5)*.42;float an=r.y*6.28+T*(.5+r.x)*(r.y>.5?1.:-1.);vec2 z=mat2(cos(an),-sin(an),sin(an),cos(an))*(f-c);
   float tn=.45+.55*abs(cos(T*.9*(.6+r.y)+r.x*9.));z.x/=tn;float si=.20+.08*r.y,a=petal(z,si);float hi=clamp(.55+z.y/si*.35+.3*tn,0.,1.);
   vec3 co=mix(vec3(.93,.34,.60),vec3(1.,.83,.91),hi);a*=(i==0?.62:i==1?.88:.96);g=vec4(co*a,a)+g*(1.-a);}}
 }else if(k==15){ /* négatif : film iridescent */
  float b=u.x+u.y*.35-(L.x*1.35);d+=(sp(b*2.2+.35)-.5)*.13;
  float c=abs(abs(b)-.17);g+=vec4(.62,1.,.80,1.)*(seg(c,.006)*.95+seg(c,.035)*.28);
 }else if(k==16){ /* cosmos : la carte devient un hublot */
  vec2 w=p*1.7+t*.18;float n1=fb(w+vec2(T*.012,0.)),n2=fb(w*1.5+vec2(5.,2.)+n1*1.3+t*.1);
  vec3 c=vec3(.58,.14,.92)*smoothstep(.34,.82,n1)*1.25+vec3(.08,.40,1.)*smoothstep(.38,.85,n2)*1.05+vec3(1.,.28,.62)*pow(smoothstep(.45,.9,n1*n2*2.6),2.)*.75;
  d+=c*.66-.12;
  float z,a=0.;a+=stars(p+t*.04,17.,.62,z)*z*.55;a+=stars(p+t*.12+2.,9.,.74,z)*z*.85;a+=stars(p+t*.27+6.,4.2,.80,z)*z*1.25;
  float cy=fract(T/5.5);vec2 s0=vec2(-.25,.18)+vec2(1.6,.62)*smoothstep(.0,.26,cy);vec2 di=normalize(vec2(1.6,.62)),m=p-s0;float al=dot(m,-di),pe=abs(dot(m,vec2(-di.y,di.x)));
  a+=step(0.,al)*exp(-al*7.)*exp(-pe*pe*30000.)*step(cy,.27)*1.5;
  g+=vec4(.95,.96,1.,1.)*min(a,1.);
 }else if(k==17){ /* néon : un vrai tube fait le tour de la carte et l'éclaire de l'intérieur */
  float as=R.y/R.x;vec2 c=vec2(.5,as*.5),b=abs(p-c)-(c-.05-.055);float D=abs(length(max(b,0.))+min(max(b.x,b.y),0.)-.055);
  float m=smoothstep(.15,.85,u.x*.62+u.y*.38+.12*sin(T*.5)+t.x*.35);vec3 co=mix(vec3(.05,.95,1.),vec3(1.,.12,.78),m);
  float cy=fract(T/7.3),pa=m>.5?1.-.75*step(.90,cy)*step(.45,fract(cy*70.)):1.;pa*=.94+.06*sin(T*31.);
  d+=(co-.25)*(exp(-D*9.)*.42+exp(-D*3.4)*.10)*pa-.05+co*sh*.05;
  float tu=smoothstep(.0095,.0055,D),ha=exp(-D*42.)*.55*pa;vec3 tc=mix(co*1.05,vec3(1.),smoothstep(.0075,.0,D)*.9)*(.25+.75*pa);
  g+=vec4(co*ha,ha)*(1.-tu)+vec4(tc*tu,tu);
 }else if(k==18){ /* glitch : lignes et blocs */
  float s=floor(T*9.),z=step(.80,h1(vec2(floor(T*1.6),2.)));float l=.5+.5*sin(p.y*R.x*1.5);d-=l*.10;
  vec2 b=floor(p*vec2(7.,26.));float r=h1(b+s);float a=step(.965-.05*z,r);vec3 c=r>.985?vec3(0.,1.,.95):vec3(1.,.05,.35);
  g+=vec4(c*a,a)*.62*(.35+.65*z);float y=fract(p.y*.72-T*.16);d+=vec3(.1,.22,.24)*seg(y-.5,.035);
 }else if(k==19){ /* aurore : rideaux de lumière */
  for(int i=0;i<3;i++){float fi=float(i);float x=p.x*(1.5+fi*.5)+t.x*(.25+.2*fi)+T*.03*(1.+fi)+fi*3.7;
   float y0=.62+fi*.16+.20*sin(x*2.1+T*.22+fi)+.13*(ns(vec2(x*3.,T*.12))-.5)-t.y*.10;float v=y0-p.y;
   float ra=.45+.55*ns(vec2(x*15.+v*.9,T*.35+fi));ra*=.6+.4*ns(vec2(x*44.,T*.5));
   float a=smoothstep(-.015,.05,v)*exp(-max(v,0.)*(2.5-.3*fi))*ra;
   vec3 c=mix(vec3(.12,1.,.62),vec3(.55,.30,1.),smoothstep(.08,.62,v));c=mix(c,vec3(1.,.32,.72),smoothstep(.5,1.,v)*.7);
   d+=c*a*(.50-.06*fi);g+=vec4(.80,1.,.92,1.)*a*smoothstep(.10,.0,v)*.30;}
  d-=.05;
 }else if(k==20){ /* prismatique : discrète, de grandes facettes transparentes */
  vec2 id;vec2 v=vor(p*2.3+S*.7,id);vec2 n=(h2(id)-.5)*1.7;float s=exp(-dot(n-q,n-q)*4.);float ed=v.y-v.x;
  vec3 c=mix(vec3(.55),sp(h1(id)+dot(p,vec2(.5,.3))+dot(t,vec2(.9,.7))),.6);
  d+=(c-.44)*(.08+.42*s)+vec3(1.)*smoothstep(.018,.0,ed)*(.03+.20*sh);
  g+=vec4(1.)*pow(s,26.)*.32;
 }else if(k==21){ /* dorée : filigrane, braise d'or */
  float s=seg(dot(q,vec2(.86,.5)),.20);d+=vec3(1.,.78,.32)*s*.26+vec3(.03,.0,-.08);
  float z=.055;vec2 b=vec2(u.x<.5?u.x:1.-u.x,p.y<R.y/R.x*.5?p.y:R.y/R.x-p.y);float in1=step(e,z);
  float al=abs(b.x-b.y)<.001?0.:(b.x<b.y?b.y:b.x),ac=e/z-.52,wa=sin(al*58.)*.25;float mo=max(seg(ac-wa,.085),seg(ac+wa,.085))+.8*seg(length(vec2(fract(al*58./3.14159+.5)-.5,ac*1.05)),.13);float li=.35+1.0*exp(-dot(q,q)*2.2)+.25*mo;
  vec3 co=mix(vec3(.42,.24,.03),vec3(1.,.90,.52),clamp(li*(.30+.70*mo),0.,1.));float aa=in1*.94+seg(e-z-.007,.0028)*.9;co=mix(co,vec3(1.,.93,.62),seg(e-z,.004)+seg(e,.006));
  g+=vec4(co*aa,aa);
  for(int i=0;i<3;i++){float fi=float(i);vec2 m=(p+t*(.06+.08*fi))*(11.-fi*3.);m.y+=T*(.42+.12*fi);m.x+=.4*sin(m.y*.8+fi);vec2 j=floor(m),r=h2(j+fi*5.);float x=smoothstep(.13,.0,length(fract(m)-.5-(r-.5)*.6))*step(.66,r.x)*(.35+.65*pow(.5+.5*sin(T*3.+r.y*30.),2.));g+=vec4(1.,.86,.42,1.)*x*(1.-g.a)*.95;}
 }
}
void main(){vec2 u=gl_FragCoord.xy/R;u.y=1.-u.y;float as=R.y/R.x;vec2 p=vec2(u.x,u.y*as),q=vec2(L.x,L.y*as)-p,t=L-.5;float sh=exp(-dot(q,q)*3.4);
 vec3 d=vec3(0.),d2=vec3(0.);vec4 g=vec4(0.),g2=vec4(0.);
 if(A>0){eff(A,u,p,q,t,sh,d,g);d*=F;}
 if(B>0){eff(B,u,p,q,t,sh,d2,g2);float mu=B==17?.4:1.;d=d*.5*mu+d2;g=g2+g*.55*mu*(1.-g2.a);}
 if(X>0){float w,a=stars(p+t*.1+3.,6.,.82,w)*w;g+=vec4(1.,.98,.94,1.)*(min(a,1.)*.8+glit(p+.7,q,30.,6.)*.9)*(1.-g.a*.5);}   /* ※ Shining : paillettes en plus */
 /* liseré : le métal du bord s'éclaire du côté de la lumière */
 if(C.x>=0.&&B!=21&&B!=17){vec2 b=min(p,vec2(1.,as)-p);float rr=.046;float e=(b.x<rr&&b.y<rr)?rr-length(b-rr):min(b.x,b.y);float a=smoothstep(.017,.012,e)*(.62+.38*sh);vec3 c=mix(C*.72,vec3(1.),sh*sh*.75);g=vec4(c*a,a)+g*(1.-a);d+=(C-.35)*exp(-max(e,0.)*24.)*.28*(.5+sh);}
 if(P==0)o=vec4(clamp(.5+d,0.,1.),1.);else{float a=clamp(max(g.a,max(g.r,max(g.g,g.b))),0.,1.);o=vec4(min(g.rgb,vec3(a)),a);}
}`;
const CODE={shimmer:1,silver:2,gold:3,sapphire:4,emerald:5,ruby:6,rainbow:7,starlight:8,holo:11,etched:12,noir:13,sakura:14,negatif:15,cosmos:16,neon:17,glitch:18,aurora:19,prismatic:20};
const VGOLD=21;                                          // « gold » est à la fois une rareté et une variante
const BORD={shimmer:[.82,.92,1],silver:[.86,.90,.95],gold:[1,.82,.30],sapphire:[.30,.60,1],emerald:[.18,.86,.58],ruby:[1,.25,.40],rainbow:[1,.62,.88],starlight:[.70,.60,1]};
const DOUX=['holo','etched','prismatic','gold','neon'];  // incrustation : les noirs de l'image restent noirs
const MAX_VIF=24;                                        // au-delà, seule la carte sous la souris s'anime
const W=760,H=1060,cv=document.createElement('canvas');cv.width=W;cv.height=H;
const gl=cv.getContext('webgl2',{alpha:true,premultipliedAlpha:true,antialias:false});let U=null;
function init(){
  if(!gl)return;const pr=gl.createProgram();
  for(const [t,s] of [[gl.VERTEX_SHADER,'#version 300 es\nvoid main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}'],[gl.FRAGMENT_SHADER,FRAG]]){const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);gl.attachShader(pr,x)}
  gl.linkProgram(pr);if(!gl.getProgramParameter(pr,gl.LINK_STATUS)){if(!gl.isContextLost())console.warn('reflets :',gl.getProgramInfoLog(pr));U=null;return}
  gl.useProgram(pr);gl.bindVertexArray(gl.createVertexArray());U={};for(const k of 'RLTSABPCXF')U[k]=gl.getUniformLocation(pr,k);
}
init();
cv.addEventListener('webglcontextlost',e=>{e.preventDefault();U=null});
cv.addEventListener('webglcontextrestored',()=>{init();vis.forEach(r=>{r.ok=0});wake()});
const calm=()=>matchMedia('(prefers-reduced-motion:reduce)').matches,DPR=()=>Math.min(2,window.devicePixelRatio||1);
const on=!!U,vis=new Set(),recs=new WeakMap();let uid=0,T=0,last=0,tour=0,raf=0,saut=0;

/* r : host = élément qui porte data-foil / data-variant, box = où vont les calques, img = l'illustration, tilt = ce qui s'incline */
function dress(r){
  const {foil:f='',variant:v=''}=r.host.dataset,src=r.img.currentSrc||r.img.src,doux=!v||DOUX.includes(v),relief=v==='etched'||v==='gold',id='rfR'+(++uid);
  const L=document.createElement('span');L.className='rf';L.setAttribute('aria-hidden','true');
  const im=(c,p=L)=>{const i=document.createElement('img');i.className=c;i.alt='';i.referrerPolicy='no-referrer';i.draggable=false;i.src=src;p.appendChild(i);return i},sp=(c,p=L)=>{const e=document.createElement('span');e.className=c;p.appendChild(e);return e};
  const ca=c=>{const e=document.createElement('canvas');e.className=c;e.width=e.height=1;L.appendChild(e);return e};
  if(v==='noir')im('col');if(v==='negatif')im('pos');if(v==='gold')im('or');
  if(relief){L.insertAdjacentHTML('beforeend',`<svg width="0" height="0"><filter id="${id}" x="0" y="0" width="1" height="1" color-interpolation-filters="sRGB"><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .3 .59 .11 0 0"/><feGaussianBlur stdDeviation=".6"/><feDiffuseLighting surfaceScale="${v==='gold'?4:5}" diffuseConstant=".72" lighting-color="#fff"><feDistantLight azimuth="225" elevation="44"/></feDiffuseLighting></filter></svg>`);im('rel').style.filter=`url(#${id})`;r.dl=L.querySelector('feDistantLight')}
  if(v==='glitch'){const t=sp('rgb');im('r',t);im('g',t);im('bl',t);im('s1');im('s2')}
  r.ma=ca('ma'+(doux?' dx':''));r.mo=doux?ca('mo'):null;r.ec=ca('ec');sp('lu');
  r.A=CODE[f]||0;r.B=v==='gold'?VGOLD:CODE[v]||0;r.C=BORD[f]||null;r.X=r.host.dataset.shining?1:0;r.L=L;r.ok=0;
  r.img.after(L);r.host.dispatchEvent(new Event('rfx'));
}
const strip=r=>{if(r.L){r.L.remove();r.L=r.dl=null}};
function paint(r,q){
  const w0=r.box.offsetWidth,h0=r.box.offsetHeight;if(!w0||!U)return;   // F : reflet de rareté plus doux sur les petites cartes d'une grille
  const k=Math.min(DPR()*q,W/w0,H/h0),w=Math.max(1,Math.floor(w0*k)),h=Math.max(1,Math.floor(h0*k));
  for(const c of [r.ma,r.mo,r.ec])if(c&&(c.width!==w||c.height!==h)){c.width=w;c.height=h}
  gl.viewport(0,0,w,h);gl.uniform2f(U.R,w,h);gl.uniform2f(U.L,r.x,r.y);gl.uniform1f(U.T,T);gl.uniform1f(U.S,r.seed);gl.uniform1f(U.F,Math.min(1,Math.max(.62,w0/210)));gl.uniform1i(U.A,r.A);gl.uniform1i(U.B,r.B);gl.uniform1i(U.X,r.X);gl.uniform3fv(U.C,r.C||[-1,0,0]);
  for(const [i,c] of [[0,r.ma],[1,r.ec]]){
    gl.uniform1i(U.P,i);gl.drawArrays(gl.TRIANGLES,0,3);const x=c.getContext('2d');x.globalCompositeOperation='copy';x.drawImage(cv,0,H-h,w,h,0,0,w,h);
    if(!i&&r.mo){const y=r.mo.getContext('2d');y.globalCompositeOperation='copy';y.drawImage(r.ma,0,0)}
  }
  r.ok=1;
}
/* la lumière a du poids : elle rattrape la souris, et se promène seule quand on ne touche à rien */
function step(r,dt,vif){
  const h=r.tilt._lum&&r.tilt.classList.contains('tilting');
  if(h)[r.tx,r.ty]=r.tilt._lum;else if(vif){r.tx=.5+.4*Math.sin(T*.62+r.ph);r.ty=.45+.34*Math.sin(T*.47+r.ph*1.3)}
  const K=h?150:22,D=h?19:9;r.hot=h;
  r.vx+=((r.tx-r.x)*K-r.vx*D)*dt;r.vy+=((r.ty-r.y)*K-r.vy*D)*dt;r.x+=r.vx*dt;r.y+=r.vy*dt;r.k+=((h?1:0)-r.k)*Math.min(1,dt*9);
  const s=r.L.style;
  s.setProperty('--lx',(r.x*100).toFixed(1)+'%');s.setProperty('--ly',(r.y*100).toFixed(1)+'%');s.setProperty('--dx',(r.x-.5).toFixed(3));s.setProperty('--dy',(r.y-.5).toFixed(3));s.setProperty('--k',r.k.toFixed(2));
  if(r.dl&&(h||r.big)){const az=Math.round((Math.atan2(r.y-.5,r.x-.5)*180/Math.PI+360)%360/5)*5;if(az!==r.az){r.az=az;r.dl.setAttribute('azimuth',az)}}
}
const ready=r=>r.host.isConnected&&(r.big||r.host.classList.contains('flipped'))&&!r.host.classList.contains('missing')&&r.img.isConnected&&r.img.complete&&r.img.naturalWidth>0;
function frame(t){
  raf=0;if(!vis.size)return;
  const now=performance.now();let dt=Math.min(.05,(now-last)/1000);
  if(!saut&&![...vis].some(r=>r.hot)){saut=1;raf=requestAnimationFrame(frame);return}   // rien sous la souris : une image sur deux suffit
  saut=0;last=now;const still=calm();if(!still)T+=dt;
  const nu=[...vis].filter(r=>!r.L&&ready(r)).slice(0,6);nu.forEach(dress);
  const L=[...vis].filter(r=>r.L),vif=!still&&L.length<=MAX_VIF,lot=new Set(L.filter(r=>r.hot||r.big).concat(L.filter(r=>!r.ok).slice(0,6)));
  L.forEach(r=>{if(vif||r.big||!r.ok||r.k>.01||r.tilt.classList.contains('tilting'))step(r,Math.min(dt,.033),!still&&(vif||r.big));if(r.hot||r.k>.01)lot.add(r)});
  if(vif)for(let i=0;i<3&&i<L.length;i++)lot.add(L[tour++%L.length]);
  lot.forEach(r=>paint(r,r.hot||r.big?1:.8));
  raf=requestAnimationFrame(frame);
}
function wake(){if(on&&!raf&&vis.size){last=performance.now();raf=requestAnimationFrame(frame)}}
const rec=(host,box,img,tilt,big)=>{const a=Math.random();return {host,box,img,tilt,big,x:.3+.4*a,y:.3,tx:.3+.4*a,ty:.3,vx:0,vy:0,k:0,ph:a*9,seed:Math.floor(a*9),L:null}};
const io=on&&new IntersectionObserver(es=>{es.forEach(e=>{
  const r=recs.get(e.target);if(!r)return;clearTimeout(r.off);
  if(e.isIntersecting){vis.add(r);wake()}
  else r.off=setTimeout(()=>{vis.delete(r);strip(r)},1200);   // une page de classeur change souvent de parent : on ne déshabille pas tout de suite
})},{rootMargin:'60px'});
/* une carte ordinaire (.card), à appeler dès sa création */
function watch(el){
  if(!on||!(el.dataset.foil||el.dataset.variant))return;
  const box=el.querySelector('.front'),img=box&&box.querySelector('img');if(!img)return;
  el.classList.add('fx');recs.set(el,rec(el,box,img,el,false));io.observe(el);
}
/* la carte en grand : l'image et le reflet changent sur place */
let big=null;
function zoom(host,box,img){
  if(!on)return;if(big){vis.delete(big);strip(big)}big=null;
  if(!host)return;const any=host.dataset.foil||host.dataset.variant;host.classList.toggle('fx',!!any);if(!any)return;
  big=rec(host,box,img,box,true);vis.add(big);wake();
}
/* copie d'un élément : les calques d'une copie sont vides, on les redessine */
function copy(from,to){const a=from.querySelectorAll('.rf canvas'),b=to.querySelectorAll('.rf canvas');a.forEach((c,i)=>{if(b[i]&&c.width>1){b[i].width=c.width;b[i].height=c.height;b[i].getContext('2d').drawImage(c,0,0)}});return to}
if(on)document.body.insertAdjacentHTML('afterbegin',`<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<filter id="rfR" color-interpolation-filters="sRGB"><feColorMatrix values="1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0"/></filter><filter id="rfG" color-interpolation-filters="sRGB"><feColorMatrix values="0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0 0 0 1 0"/></filter><filter id="rfB" color-interpolation-filters="sRGB"><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0 0 1 0"/></filter>
<filter id="rfOr" color-interpolation-filters="sRGB"><feColorMatrix values=".3 .59 .11 0 0 .3 .59 .11 0 0 .3 .59 .11 0 0 0 0 0 1 0"/><feComponentTransfer><feFuncR type="table" tableValues=".10 .50 .84 1 1"/><feFuncG type="table" tableValues=".03 .27 .60 .84 .97"/><feFuncB type="table" tableValues=".01 .04 .16 .42 .82"/></feComponentTransfer></filter></defs></svg>`);
return {on,watch,zoom,copy,vis};
})();
