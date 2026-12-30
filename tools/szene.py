"""Rendert Strandkulisse und alle Truhen. Aufruf: python3 szene.py ZIELORDNER [strand|0|1|... | oeffnen TEMPORDNER [0 1 ...]]"""
import sys,os,math,numpy as np
from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc,zoom
from PIL import Image
def fbm(h,w,cx,cy,o=6,seed=1):
    r=np.random.default_rng(seed);z=np.zeros((h,w),np.float32);a=1;t=0
    for i in range(o):
        ny,nx=int(cy*2**i)+3,int(cx*2**i)+3;g=r.random((ny,nx)).astype(np.float32);z+=a*zoom(g,(h/(ny-2),w/(nx-2)),order=1 if i>4 else 3)[:h,:w];t+=a;a*=.52
    return z/t
def c(s):return np.array([int(s[i:i+2],16)/255 for i in(1,3,5)],np.float32)**2.2
def mix(a,b,t):return a*(1-t[...,None])+b*t[...,None]
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def strand(z):
    WW,HH=1800,1000;y,x=np.mgrid[0:HH,0:WW].astype(np.float32);x/=WW/1.8;y/=HH;hor=.56;sx,sy=.50,.44
    t=np.clip(y/hor,0,1);im=mix(mix(c('#3f7fb0'),c('#f59a86'),ss(0,.62,t)),c('#ffd08a'),ss(.5,1,t));d=np.hypot(x-sx,(y-sy)*1.05)
    im+=np.exp(-(d/.34)**2)[...,None]*c('#ff9a4a')*.7
    n=fbm(HH,WW,5,9,7,3);n2=fbm(HH,WW,5,9,7,4);cl=ss(.5,.68,n+.10*np.sin(y*24+n2*5)*(1-t)-.10*(t-.4));li=np.clip((n-np.roll(n,(-14,int(10)),(0,1)))*7+.55,0,1)
    im=mix(im,mix(c('#b0607a'),c('#ffe6c4'),li),cl*.85);im+=(ss(.062,.052,d)*1.1+np.exp(-(d/.10)**2)*.5)[...,None]*c('#fff0c0')
    for k,(b,a,co) in enumerate(((.10,.17,'#b9788c'),(.06,.12,'#7f6078'),(.035,.075,'#3d5a5c'))):
        rn=np.random.default_rng(20+k);p=fbm(1,WW,7+3*k,1,7,30+k)[0];pr=np.arange(WW)/1000;env=np.exp(-((pr-(1.25+.12*k))/(.42-.07*k))**2)+(.0 if k else .35*np.exp(-((pr-.1)/.2)**2));top=hor-(b*.4+a*1.5*np.clip(p-.25,0,1))*env;m=np.clip((y-top[None])*HH*.7,0,1)*(y<hor)*(env[None]>.03)
        q=fbm(HH,WW,40,40,5,50+k);col=c(co)*(.55+.9*np.clip(q+(np.roll(q,-8,1)-q)*5,0,1.4))[...,None];col=mix(col,c('#f5a88c'),np.clip((y-top[None])/.13,0,1)*.45);im=mix(im,col,m)
    # Meer: Wellennormalen, Spiegelung des Himmels, Sonnenstraße
    w=y>=hor;p=np.clip(y-hor,1e-4,1);dep=.05/(p+.004);u=(x-.9)*dep*9
    wv=np.zeros_like(x);r=np.random.default_rng(7)
    for i in range(46):f=r.uniform(3,46);an=r.normal(0,.55);wv+=np.sin(f*(dep*3.2*math.cos(an)+u*.32*math.sin(an))*2+r.random()*6.28)*r.uniform(.4,1)/f**.55
    wv/=2.4;fade=np.clip(p*14,0.12,1);ry=np.clip(2*hor-y-.03-wv*.05*fade,0,hor-.004);rx=np.clip(x+wv*.012,0,1.799)
    ref=np.stack([mc(im[...,i],[ry*HH,rx*1000],order=1) for i in range(3)],-1);se=mix(c('#0a6d78'),c('#23b5ae'),ss(.03,.24,p)*.9);fr=np.clip(.72-p*1.5+wv*.32,.10,.9);sea=mix(se*(1+.35*wv[...,None]),ref,fr)
    gl=np.exp(-((x-sx)/(.035+p*.42))**2)*ss(.38,1.0,wv+.35*np.exp(-p*6));sea+=gl[...,None]*c('#ffe2a0')*2.2;im=np.where(w[...,None],sea,im)
    # Boot
    # Strand mit Brandung
    sh=.80-.055*np.sin(x*2.3+.6)+.012*np.sin(x*9)+.02*(fbm(HH,WW,9,2,4,8)-.5);g=fbm(HH,WW,260,260,3,9);g2=fbm(HH,WW,12,30,6,10);rp=np.sin((y*1.0+g2*.09+x*.05)*190)*np.clip((y-sh-.05)*8,0,1);sa=c('#e9b97c')*(.70+.34*g2+.34*(g-.5)+.055*rp)[...,None];wet=ss(.075,0,y-sh);sa=mix(sa,sa*.52+.26*np.array([1,.62,.45]),wet)
    r=np.random.default_rng(4);im=mix(im,sa,ss(-.002,.004,y-sh))
    for off,wd,al in((0,.016,1),(-.045,.010,.75),(-.095,.006,.5)):
        yy=y-(sh+off+.010*(fbm(HH,WW,24,1,4,int(60-off*100))-.5)*3);la=ss(.38,.62,fbm(HH,WW,90,150,4,int(70-off*200)));f=np.exp(-(yy/(wd*.35))**2)+ss(wd*2.2,0,abs(yy-wd))*la*.75;im=mix(im,np.array([1,.93,.86],np.float32),np.clip(f*al,0,.95))
    for _ in range(170):
        a,b=r.uniform(0,1.8),r.uniform(.88,1);q=r.uniform(.0012,.0045);m=np.zeros_like(x);X0,Y0=int(a*1000),int(b*HH);k=int(q*3000)+3;sl=np.s_[max(0,Y0-k):Y0+k,max(0,X0-k):X0+k];dd=np.hypot((x[sl]-a),(y[sl]-b)*1.5)/q;co=c(['#fff1dd','#d98f78','#8a6a58','#f3cfa8'][r.integers(4)]);ds=np.hypot(x[sl]-a-q*.7,(y[sl]-b-q*.5)*1.5)/q;im[sl]*=1-.4*ss(1.3,.6,ds)[...,None];im[sl]=mix(im[sl],co*(1.1-.5*((x[sl]-a)/q*.5+(y[sl]-b)/q*.5+.3))[...,None],ss(1,.75,dd))
    im=np.clip(im,0,None);bl=gf(np.clip(im-.75,0,2),(26,26,0));im=im+bl*.6;im=1-np.exp(-im*1.45)
    img=Image.fromarray((np.clip(im,0,1)**(1/2.2)*255).astype(np.uint8));palme(img,WW,HH);img.save(f'{z}/strand.jpg',quality=86,optimize=True)
def palme(img,WW,HH):
    import skia
    a=np.dstack([np.array(img),np.full((HH,WW),255,np.uint8)]);su=skia.Surface(WW,HH);k=su.getCanvas();k.drawImage(skia.Image.fromarray(a,skia.kRGBA_8888_ColorType),0,0);r=np.random.default_rng(3)
    def p(co,a=1,w=1.,bl=0):
        q=skia.Paint(AntiAlias=True,Color4f=skia.Color4f(*[float(min(1,max(0,v))) for v in co],a));q.setStyle(skia.Paint.kStroke_Style);q.setStrokeWidth(float(w));q.setStrokeCap(skia.Paint.kRound_Cap)
        if bl:q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,bl))
        return q
    def B(P0,P1,P2,t):return ((1-t)**2*P0[0]+2*t*(1-t)*P1[0]+t*t*P2[0],(1-t)**2*P0[1]+2*t*(1-t)*P1[1]+t*t*P2[1])
    # Boot
    bx,by=1010,556;P=lambda d:d
    def poly(pts,co,a=1):
        q=skia.Path();q.addPoly([skia.Point(*v) for v in pts],True);f=skia.Paint(AntiAlias=True,Color4f=skia.Color4f(*co,a));k.drawPath(q,f)
    poly([(bx,by-128),(bx+58,by-20),(bx,by-14)],(1,.93,.84));poly([(bx-5,by-112),(bx-5,by-14),(bx-42,by-18)],(.93,.78,.70));[k.drawLine(bx,by-128+i*18,bx+9*i,by-126+i*18,p((.8,.62,.52),.6,1)) for i in range(1,6)];k.drawLine(bx-2,by-138,bx-2,by-4,p((.25,.13,.1),1,3.2));poly([(bx-54,by-10),(bx+62,by-10),(bx+44,by+12),(bx-40,by+12)],(.42,.17,.13));k.drawLine(bx-54,by-10,bx+62,by-10,p((.95,.75,.5),1,2.5));k.drawLine(bx-46,by+1,bx+54,by+1,p((.25,.09,.07),.8,1.2));[k.drawLine(bx-40+r.uniform(0,86),by+13+i*2.2,bx-10+r.uniform(0,60),by+13+i*2.2,p((.3,.14,.14) if i<9 else (1,.88,.78),.35,1.6)) for i in range(32)]
    def baum(b0,b1,b2,s,seed):
        for i in range(70):
            t=i/70;x,y=B(b0,b1,b2,t);t2=(i+1.4)/70;x2,y2=B(b0,b1,b2,min(1,t2));w=s*(46-20*t);
            for j in range(15):
                u=j/14*2-1;v=.62-.30*u+r.normal(0,.07);k.drawLine(x+u*w/2,y+4*(1-u*u),x2+u*w/2,y2+4*(1-u*u),p((.52*v+.10,.33*v+.05,.24*v+.05),1,w/11))
            k.drawLine(x-w/2,y,x+w/2,y+2,p((.13,.06,.05),.75,2.2*s))
        cx,cy=b2
        for i in range(16):
            an=-180+i*24+r.uniform(-7,7);L=s*r.uniform(330,430);ax=math.cos(math.radians(an));ay=math.sin(math.radians(an));e=(cx+ax*L,cy+ay*L*.55+L*.42);m=(cx+ax*L*.62,cy+ay*L*.7-L*.22);back=i%2
            for j in range(92):
                t=.06+.94*j/92;x,y=B((cx,cy),m,e,t);x2,y2=B((cx,cy),m,e,min(1,t+.02));dx,dy=x2-x+1e-3,y2-y;l=math.hypot(dx,dy);dx/=l;dy/=l;ln=s*105*math.sin(math.pi*min(1,t*.93+.07))**.6
                for sg in(-1,1):
                    g=r.uniform(.55,1.1)*(.62 if back else 1)*(1.15 if sg*ax<0 else .8);q=(x+dx*ln*.55-dy*sg*ln*.6+r.normal(0,4),y+dy*ln*.55+dx*sg*ln*.6+ln*.42);pa=skia.Path();pa.moveTo(x,y);pa.quadTo((x+q[0])/2-dy*sg*5,(y+q[1])/2-ln*.1,q[0],q[1]);k.drawPath(pa,p((.17*g+.05*(t>.6),.42*g,.27*g),.96,s*3.6));k.drawPath(pa,p((.75,.72,.35),.16*g,s*.9))
            pa=skia.Path();pa.moveTo(cx,cy);pa.quadTo(*m,*e);k.drawPath(pa,p((.50,.55,.24),.9,s*3))
        for (ox,oy) in((-16,16),(12,20),(-2,30),(24,8)):
            for q in range(18):f=1-q/18;k.drawCircle(cx+(ox-4*(1-f))*s,cy+(oy-5*(1-f))*s,17*s*f,skia.Paint(AntiAlias=True,Color4f=skia.Color4f(.22+.4*(1-f),.12+.25*(1-f),.07+.15*(1-f),1)))
    baum((40,1010),(150,600),(150,235),1.0,1);baum((1770,1010),(1690,720),(1735,360),.62,2)
    img.paste(Image.fromarray(su.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3]))
# ---- Truhen: Raymarching
def n3(p,s):
    q=p*s;i=np.floor(q);f=q-i;f=f*f*(3-2*f);h=lambda a:np.modf(np.abs(np.sin(a@np.array([127.1,311.7,74.7]))*43758.5453))[0];o=0
    for d in range(8):e=np.array([d&1,d>>1&1,d>>2&1]);o=o+h(i+e)*np.prod(np.where(e,f,1-f),-1)
    return o
ST=[dict(w=['#7a4422','#c0793f'],m=[.80,.36,.07],g='#e8b23a'),dict(w=['#075862','#17a3a6'],m=[.78,.66,.52],g='#fff'),dict(w=['#8a1424','#d8323c'],m=[.92,.44,.07],g='#ff7a1c'),
 dict(w=['#120c10','#4a2a2c'],m=[.62,.17,.05],g='#ff3a10'),dict(w=['#0c1440','#3348a8'],m=[.66,.72,.86],g='#cfdcff'),dict(w=['#b9a78c','#fff6e2'],m=[1,.50,.09],g='#ff9ee0')]
PERLE,STERN=(1,4),(2,5)  # Form des Schlosses; 3 trägt einen geschliffenen Kristall
BX=np.array([1.35,.62,.82])
def sdb(p,b,r=.03):q=np.abs(p)-b+r;return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def deckel(p,g=0):
    a=np.hypot((p[...,1]-.62)*1.12,p[...,2])-.82-g;return np.maximum(np.maximum(a/1.12,abs(p[...,0])-1.35-g),.60-p[...,1])
def szene(p,k,w=0.):
    """w = Öffnungswinkel des Deckels (Bogenmaß), Scharnier hinten"""
    q=p
    if w:
        cy,cz=.62,-.82;c0,s0=math.cos(w),math.sin(w);y,z_=p[...,1]-cy,p[...,2]-cz;q=np.stack([p[...,0],cy+y*c0-z_*s0,cz+y*s0+z_*c0],-1)
    x=p[...,0];pl=np.abs(np.mod(p[...,1]+.62,.31)-.155);d=sdb(p-[0,0,0],BX)+.022*np.exp(-((pl-.155)/.018)**2)
    an=np.arctan2(q[...,1]-.62,q[...,2]);l=deckel(q)+.022*np.exp(-((np.abs(np.mod(an,.45)-.225)-.225)/.03)**2);bi,bo=sdb(p,BX+.05),deckel(q,.05)
    if w:
        inn=sdb(p-[0,.35,0],BX-[.09,.0,.09]);d=np.maximum(d,-inn);bi=np.maximum(bi,-inn);ho=np.maximum(np.maximum((np.hypot((q[...,1]-.62)*1.12,q[...,2])-.72)/1.12,abs(x)-1.25),.4-q[...,1]);l=np.maximum(l,-ho);bo=np.maximum(bo,-ho)
    wood=np.minimum(d,l);me=np.full(x.shape,9.);body=np.minimum(bi,bo)
    for bx in(-1.27,-.72,.72,1.27):me=np.minimum(me,np.maximum(body,np.abs(x-bx)-.115)-.008)
    fr=sdb(p,BX+.06)
    if w:fr=np.maximum(fr,-inn)
    me=np.minimum(me,np.maximum(fr,np.abs(p[...,1]-.55)-.085)-.008);me=np.minimum(me,np.maximum(fr,np.abs(p[...,1]+.54)-.085)-.008)
    for bx in(-1.27,-.72,.72,1.27):
        for by in(-.54,-.30,-.05,.20,.55):me=np.minimum(me,np.linalg.norm(p-[bx,by,.87],axis=-1)-.05)
    if w:
        g=p*[5.2,1,5.2];ce=np.round(g[...,[0,2]]);ra=np.abs(np.sin(ce[...,0]*12.99+ce[...,1]*78.2))*.12;co=np.hypot(g[...,0]-ce[...,0],g[...,2]-ce[...,1])/5.2-.085;hp=.60-.10*(p[...,0]/1.2)**2-.12*(p[...,2]/.7)**2
        gold=np.minimum(p[...,1]-hp,np.maximum(co,np.abs(p[...,1]-hp-ra*.6)-.03))*.7;me=np.minimum(me,np.maximum(gold,sdb(p-[0,.15,0],BX-.08)))
    lo=q-[0,.50,.90]
    if k in STERN:
        a=np.arctan2(lo[...,1],lo[...,0]);r=np.hypot(lo[...,0],lo[...,1]);star=np.maximum((r-.33-.20*np.abs(np.mod(a/math.pi*6,1)*2-1))*.55,np.abs(lo[...,2])-.05);me=np.minimum(me,star)
    r=np.hypot(lo[...,0],lo[...,1]);me=np.minimum(me,np.maximum(r-.33,np.abs(lo[...,2])-.09)-.02)
    if k in PERLE:ge=np.linalg.norm(lo-[0,0,.10],axis=-1)-.23
    elif k in STERN:ge=np.linalg.norm((lo-[0,0,.10])*[1,1,1.6],axis=-1)/1.6-.13
    elif k==3:a=np.abs(lo-[0,0,.08]);ge=np.maximum(np.maximum((a[...,0]*1.25+a[...,1]*.8+a[...,2]*.9)-.26,a[...,0]+a[...,2]*.8-.19)*.6,-9)
    else:
        ho=np.maximum(np.minimum(r-0.0*x-.0-np.where(1,.075,0),np.maximum(np.abs(lo[...,0])-.035-.1*np.clip(-lo[...,1],0,1),np.abs(lo[...,1]+.1)-.12)),-lo[...,2]);me=np.maximum(me,-np.maximum(ho,0.02-lo[...,2]));ge=np.full(x.shape,9.)
    D=np.stack([wood,me,ge]);return D.min(0),D.argmin(0)
def truhe(z,k,w=0.,name=None):
    OB=230 if name else 0
    W0,H0=640,520;S=2;ro=np.array([-1.55,1.75,5.6]);ta=np.array([0,.34,0]);f=ta-ro;f/=np.linalg.norm(f);u=np.cross(f,[0,1,0]);u/=np.linalg.norm(u);v=np.cross(u,f)
    acc=np.zeros(((H0+OB)*S,W0*S,4),np.float32);yy,xx=np.mgrid[-OB*S:H0*S,0:W0*S];uu=(xx-W0*S/2)/(H0*S)*2;vv=-(yy-H0*S/2)/(H0*S)*2;rd=(f*3.05+uu[...,None]*u+vv[...,None]*v).reshape(-1,3);rd/=np.linalg.norm(rd,axis=1)[:,None];n=len(rd);t=np.full(n,3.8);hit=np.zeros(n,bool);id_=np.zeros(n,int);act=np.arange(n)
    for i in range(130 if w else 80):
        d,j=szene(ro+rd[act]*t[act][:,None],k,w);h=d<.002;hit[act[h]]=1;id_[act[h]]=j[h];t[act]+=np.where(h,0,d*.8);act=act[~h&(t[act]<8.5)]
        if len(act)<50:break
    I=np.where(hit)[0];p=ro+rd[I]*t[I][:,None];idd=id_[I];e=.0025;N=np.stack([szene(p+np.eye(3)[a]*e,k,w)[0]-szene(p-np.eye(3)[a]*e,k,w)[0] for a in range(3)],-1);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    s=ST[k];gr=n3(p*[1.2,1,1]+np.stack([0*p[:,0],n3(p,2.2)*.3,0*p[:,0]],-1),np.array([2.2,19,19]));gr2=n3(p,np.array([5,70,70]));bump=(gr-.5)*.22;Nw=N+np.stack([0*bump,bump,bump*.4],-1)+(n3(p,60)-.5)[:,None]*.10;Nm=N+(np.stack([n3(p+a,9) for a in(0,5,11)],-1)-.5)*.16;N=np.where((idd==0)[:,None],Nw,np.where((idd==1)[:,None],Nm,N));N/=np.linalg.norm(N,axis=1)[:,None]
    L=np.array([-.55,.75,.62]);L/=np.linalg.norm(L);sd=np.ones(len(p));tt=np.full(len(p),.05)
    for i in range(16):d=szene(p+N*.01+L*tt[:,None],k,w)[0];sd=np.minimum(sd,np.clip(10*d/tt,0,1));tt+=np.clip(d,.03,.3)
    ao=np.ones(len(p))
    for q,wt in((.04,1.),(.12,.9),(.28,.6)):ao-=wt*np.clip(q-szene(p+N*q,k,w)[0],0,1)*1.3
    ao=np.clip(ao,.15,1);nl=np.clip(N@L,0,1)*sd;R=rd[I]-2*(rd[I]*N).sum(1)[:,None]*N;ry=R[:,1];env=.12+.8*np.clip(ry,0,1)**.6+1.5*np.exp(-((ry-.55)/.16)**2)*(.5+.5*np.sin(R[:,0]*5+1))+.35*np.exp(-((ry+.25)/.12)**2);hs=np.clip(R@L,0,1);warm=np.array([1.25,1.08,.9]);amb=np.array([.34,.36,.42])*(.65+.35*N[:,1:2])
    wd=c(s['w'][0])+(c(s['w'][1])-c(s['w'][0]))*np.clip(gr*.9+gr2*.35-.05,0,1)[:,None];edge=np.clip(szene(p-N*.05,k,w)[0]+.05,0,.05)[:,None]*9;cw=wd*(nl[:,None]*warm*1.35+amb*ao[:,None]+edge*0)+(hs**24*.22*sd)[:,None]
    pat=1-.38*np.clip(n3(p,4.5)*1.6-.75,0,1);cm=np.array(s['m'])*(env*ao*pat)[:,None]*.72+np.array(s['m'])*nl[:,None]*.45+(hs**60*1.6*sd)[:,None]
    if w:
        drin=((abs(p[:,0])<1.28)&(abs(p[:,2])<.76)&(p[:,1]<.62)&(p[:,1]>.1))|(((p[:,2]<-.1)&(p[:,1]>.7))&(N[:,2]>.15)&(ro[1]>0)&(idd==0));st_=min(1,w/1.2);cw=cw+(drin[:,None]*wd*np.array([1.9,1.25,.5])*st_*np.exp(-np.clip(p[:,1:2]-.4,0,9)*.9));cm=cm+drin[:,None]*np.array([1.0,.55,.10])*(.25+.9*np.clip(N[:,1:2],0,1))*st_
    fx=N[:,2:3];gc=c(s['g'] if len(s['g'])==7 else '#fff4ea');cg=gc*(nl[:,None]*.8+.45)+(hs**70*1.6)[:,None]+(np.clip(1-fx,0,1)**1.5*np.array([.5,.35,.45]) if k in PERLE else .5*gc*np.clip(fx,0,1)**4)
    col=np.where((idd==0)[:,None],cw,np.where((idd==1)[:,None],cm,cg));o=np.zeros((n,4),np.float32);o[I,:3]=1-np.exp(-np.clip(col,0,None)*1.35);o[I,3]=1
    tp=(-.63-ro[1])/rd[:,1];g=ro+rd*tp[:,None];sh=np.exp(-(np.clip(np.abs(g[:,0]-.12)-1.25,0,9)/.22)**2-(np.clip(np.abs(g[:,2]-.05)-.75,0,9)/.2)**2)*.55*(tp>0);m=~hit;o[m,3]=sh[m];o[m,:3]=np.array([.05,.02,.02])
    a=o.reshape((H0+OB)*S,W0*S,4);pm=a[...,:3]*a[...,3:];pm=pm.reshape(H0+OB,S,W0,S,3).mean((1,3));al=a[...,3].reshape(H0+OB,S,W0,S).mean((1,3));rgb=np.clip(pm/np.maximum(al,1e-3)[...,None],0,1)**(1/2.2);im=Image.fromarray((np.dstack([rgb,al])*255).astype(np.uint8),'RGBA')
    if name:return im.crop((60,60,620,730)).save(f'{z}/{name}.png')
    im.crop((95,90,595,480)).save(f'{z}/truhe{k}.webp',quality=88,method=6)
WINKEL=[0.,.22,.6,1.05,1.5,1.85,1.75]
def bild(z,k,i):truhe(z,k,WINKEL[i] or 1e-4,f'_t{k}_{i}')
def oeffnen(z,tmp,ks):
    """Filmstreifen der Deckelbewegung je Truhe: auf-0.webp ..."""
    from multiprocessing import Pool
    os.makedirs(tmp,exist_ok=True)
    with Pool(os.cpu_count()) as p:p.starmap(bild,[(tmp,k,i) for k in ks for i in range(len(WINKEL))],1)
    for k in ks:
        n=len(WINKEL);S=Image.new('RGBA',(420*n,502))
        for i in range(n):S.paste(Image.open(f'{tmp}/_t{k}_{i}.png').resize((420,502),3),(420*i,0))
        S.save(f'{z}/auf{k}.webp',quality=86,method=6)
if __name__=='__main__':
    z,*w=sys.argv[1:];os.makedirs(z,exist_ok=True)
    for q in w[:1] if w[:1]==['oeffnen'] else w or['strand',*map(str,range(len(ST)))]:strand(z) if q=='strand' else oeffnen(z,w[1],[int(v) for v in w[2:]] or range(len(ST))) if q=='oeffnen' else truhe(z,int(q)) if q.isdigit() else None
