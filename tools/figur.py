"""Rendert die Heldinnen als Bilder: Höhenfelder, Hautlicht, Strähnen, Stoff, Metall.
Aufruf: python3 figur.py [blinzeln|mimiken|outfits] ZIELORDNER SKALA [id ...]"""
import sys,os,math,numpy as np,skia
from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as edt,zoom
from scipy.interpolate import PchipInterpolator as PI
from PIL import Image
K=4;W=200;H=292;OY=0;SC=1
def init(k):
    global K,X,Y,PW,PH
    K=k;PW,PH=int(W*K),int(H*K)
    Y,X=np.mgrid[0:PH,0:PW].astype(np.float32);X=(X+.5)/K;Y=(Y+.5)/K
def kopfraum(an,dy=5.5,sc=1.08):
    """Kopf-Koordinaten: etwas größer und tiefer als gezeichnet"""
    global X,Y,OY,SC
    OY,SC=(dy,sc) if an else (0,1);yy,xx=np.mgrid[0:PH,0:PW].astype(np.float32);X=((xx+.5)/K-100)/SC+100;Y=((yy+.5)/K-OY-76)/SC+76
def hexc(s):
    if len(s)==4:s='#'+''.join(q*2 for q in s[1:])
    return np.array([int(s[i:i+2],16)/255 for i in(1,3,5)],np.float32)
def lin(s):return hexc(s)**2.2 if isinstance(s,str) else np.asarray(s,np.float32)
def blur(a,s):return gf(a,s*K)
def noise(seed,sx,sy=None,oct=3):
    r=np.random.default_rng(seed);o=np.zeros((PH,PW),np.float32);amp=1;tot=0
    for i in range(oct):
        a=sx/2**i;b=(sy or sx)/2**i;ny,nx=int(H/b)+3,int(W/a)+3
        g=r.random((ny,nx)).astype(np.float32)
        z=zoom(g,(PH/(ny-2),PW/(nx-2)),order=1 if a*K<3 else 3)[:PH,:PW]
        o+=amp*(z-.5);tot+=amp;amp*=.5
    return o*2/tot
def surf(fn,flat=False):
    s=skia.Surface(PW,PH);c=s.getCanvas();c.clear(0);c.scale(K,K);c.translate(100,76+OY);c.scale(SC,SC);c.translate(-100,-76);fn(c)
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32)/255
def P(d):return skia.Path(skia.ParsePath.FromSVGString(d)) if hasattr(skia,'ParsePath') else svgpath(d)
def svgpath(d):
    import re
    t=re.findall(r'[MLCQZHV]|-?\d*\.?\d+',d);p=skia.Path();i=0;c='M';x=y=0
    n={'M':2,'L':2,'C':6,'Q':4,'H':1,'V':1}
    while i<len(t):
        if t[i].isalpha():
            c=t[i];i+=1
            if c=='Z':p.close();continue
        a=[float(v) for v in t[i:i+n[c]]];i+=n[c]
        if c=='M':p.moveTo(*a);x,y=a;c='L'
        elif c=='L':p.lineTo(*a);x,y=a
        elif c=='C':p.cubicTo(*a);x,y=a[4:]
        elif c=='Q':p.quadTo(*a);x,y=a[2:]
        elif c=='H':x=a[0];p.lineTo(x,y)
        elif c=='V':y=a[0];p.lineTo(x,y)
    return p
def pt(col=(1,1,1),a=1,w=0,bl=0,cap=True):
    if isinstance(col,str):col=hexc(col)
    p=skia.Paint(AntiAlias=True,Color4f=skia.Color4f(*[float(min(1,max(0,v))) for v in col],float(a)))
    if w:p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(w);p.setStrokeJoin(skia.Paint.kRound_Join)
    if w and cap:p.setStrokeCap(skia.Paint.kRound_Cap)
    if bl:p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,bl))
    return p
def mask(d,w=0):return surf(lambda c:c.drawPath(P(d) if isinstance(d,str) else d,pt(w=w)))[...,3]
def blob(x,y,sx,sy,h,rot=0):
    dx,dy=X-x,Y-y
    if rot:cs,sn=math.cos(rot),math.sin(rot);dx,dy=dx*cs+dy*sn,-dx*sn+dy*cs
    return h*np.exp(-.5*((dx/sx)**2+(dy/sy)**2))
def ridge(pts,s,h):
    d=np.full_like(X,1e9)
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        vx,vy=x1-x0,y1-y0;t=np.clip(((X-x0)*vx+(Y-y0)*vy)/(vx*vx+vy*vy),0,1);d=np.minimum(d,(X-x0-t*vx)**2+(Y-y0-t*vy)**2)
    return h*np.exp(-.5*d/s**2)
def limb(pts,rs,z=0):
    """weiche Röhre durch Punkte mit Radien: Maske, Höhe"""
    pts=np.array(pts,float);t=np.arange(len(pts));tt=np.linspace(0,len(pts)-1,max(2,(len(pts)-1)*14))
    if len(pts)>2:px,py=PI(t,pts[:,0])(tt),PI(t,pts[:,1])(tt)
    else:px,py=np.interp(tt,t,pts[:,0]),np.interp(tt,t,pts[:,1])
    rr=PI(t,rs)(tt) if len(rs)>2 else np.interp(tt,t,rs)
    h=np.full_like(X,-99)
    m=max(rs)+1;fx=lambda v:((v-100)*SC+100)*K;fy=lambda v:((v-76)*SC+76+OY)*K;x0,x1=int(max(0,fx(px.min()-m))),int(min(PW,fx(px.max()+m)));y0,y1=int(max(0,fy(py.min()-m))),int(min(PH,fy(py.max()+m)))
    if x1<=x0 or y1<=y0:return np.zeros_like(X),np.zeros_like(X)
    xs,ys=X[y0:y1,x0:x1],Y[y0:y1,x0:x1];q=np.full_like(xs,-99);sd=np.full_like(xs,99)
    for i in range(len(tt)-1):
        vx,vy=px[i+1]-px[i],py[i+1]-py[i];l=vx*vx+vy*vy+1e-9;u=np.clip(((xs-px[i])*vx+(ys-py[i])*vy)/l,0,1)
        d=np.hypot(xs-px[i]-u*vx,ys-py[i]-u*vy);r=rr[i]+(rr[i+1]-rr[i])*u
        sd=np.minimum(sd,d-r);q=np.maximum(q,np.sqrt(np.maximum(r*r-d*d,0)))
    M=np.zeros_like(X);M[y0:y1,x0:x1]=np.clip(.5-sd*K,0,1);Q=np.zeros_like(X);Q[y0:y1,x0:x1]=np.maximum(q,0)
    return M,Q+z
L1=np.array([-.50,-.56,.66]);L1/=np.linalg.norm(L1);HV=L1+[0,0,1];HV/=np.linalg.norm(HV)
def normals(h,sm=.25):
    h=blur(h,sm);gy,gx=np.gradient(h);gx*=K;gy*=K;n=1/np.sqrt(gx*gx+gy*gy+1);return -gx*n,-gy*n,n
class Bild:
    def __init__(s):s.c=np.zeros((PH,PW,3),np.float32);s.a=np.zeros((PH,PW),np.float32)
    def over(s,col,m):
        m3=m[...,None];s.c=s.c*(1-m3)+col*m3;s.a=s.a+m*(1-s.a)
    def shadow(s,m,dx=1.6,dy=2.2,bl=1.8,k=.55):
        sh=np.roll(blur(m,bl),(int(dy*K),int(dx*K)),(0,1))*k
        s.c*=1-sh[...,None]*np.array([.72,.9,.95],np.float32)
    def lay(s,m,h,alb,kind='cloth',sh=.5,sm=.3,spec=None,gl=None,ao=None):
        if sh:s.shadow(m,k=sh)
        nx,ny,nz=normals(h,sm);ndl=nx*L1[0]+ny*L1[1]+nz*L1[2];alb=lin(alb);ndh=np.clip(nx*HV[0]+ny*HV[1]+nz*HV[2],0,1)
        up=.5-.5*ny;rim=np.clip(1-nz,0,1)**2.2*np.clip(nx*.9-ny*.25,0,1)
        if kind=='metal':
            ry=2*nz*ny;rx=2*nz*nx
            e=.34+.1*np.sin(X*.16+Y*.09+nx*4)+.85*np.exp(-((ry+.55)/.28)**2)+.5*np.exp(-((ry-.35)/.16)**2)+.35*np.exp(-((rx-.75)/.2)**2)-.12*np.exp(-((ry+.05)/.12)**2)
            col=alb*(e[...,None]*1.15+.12)+ndh[...,None]**70*1.1*np.array([1,.95,.85])+rim[...,None]*np.array([.5,.28,.2])
        else:
            wr={'skin':(.42,.24,.16),'cloth':(.12,.12,.14),'hair':(.3,.25,.2)}.get(kind,(.1,.1,.1))
            dif=np.stack([np.clip((ndl+w)/(1+w),0,1)**1.12 for w in wr],-1)
            amb=np.stack([.20+.13*up,.19+.14*up,.21+.17*up],-1)
            col=alb*(dif*np.array([1.16,1.06,.95])+amb)
            sp,g={'skin':(.10,26),'cloth':(.05,14),'leather':(.22,34),'satin':(.32,16),'gem':(1.1,60)}.get(kind,(.05,14));sp=spec if spec is not None else sp;g=gl or g
            col=col+(sp*ndh**g)[...,None]+(rim*(.42 if kind=='skin' else .22))[...,None]*np.array([1,.56,.38])
            if kind=='skin':col+=(.05*ndh**90)[...,None]
        if ao is not None:col=col*(1-ao[...,None]*np.array([.75,.95,1.]))
        s.over(col.astype(np.float32),m)
    def paint(s,fn,mul=False,k=1):
        r=surf(fn);a=r[...,3]*k;rgb=np.where(r[...,3:]>0,r[...,:3]/np.maximum(r[...,3:],1e-4),0) if True else 0
        rgb=np.clip(rgb,0,1)**2.2
        if mul:s.c*=1-a[...,None]*(1-rgb)
        else:s.over(rgb.astype(np.float32),a)
    def glow(s,x,y,r,col,k=1):
        d=np.hypot(X-x,Y-y);g=k*np.exp(-(d/r)**2*2);s.c+=g[...,None]*lin(col);s.a=np.maximum(s.a,np.clip(g*.8,0,1))
    def save(s,f):
        c=np.clip(s.c,0,None);c=c*(1+c*.12)/(1+c*.42)*1.22
        a=np.clip(s.a,0,1);rgb=np.clip(np.where(a[...,None]>1e-3,c/np.maximum(a[...,None],1e-3),0),0,1)**(1/2.2)
        im=Image.fromarray((np.dstack([rgb,a])*255+.5).astype(np.uint8),'RGBA');im=im.resize((800,1168),Image.LANCZOS) if PW>800 else im
        im.save(f,quality=88,method=6)
def bez(p,t):
    p=np.array(p,float);t=np.asarray(t)[:,None];n=len(p)-1
    if n==3:return (1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]
    tt=t[:,0]*n;return np.stack([PI(range(n+1),p[:,0])(tt),PI(range(n+1),p[:,1])(tt)],1)
def strands(B,col,a,b,n=700,amp=0,freq=3,seed=1,w=.42,hl=.24,dark=.0,j=1.0,tip=.6,under=True,cl=9):
    """Strähnen zwischen Leitkurven a (innen) und b (außen)"""
    r=np.random.default_rng(seed);T=np.linspace(0,1,34);A,Bb=bez(a,T),bez(b,T);base=hexc(col)
    lum=base@[.3,.6,.1];hi=np.clip(base*1.25+.24+.16*lum,0,1)
    if under:
        pg=skia.Path();zz=[A[21]+(Bb[21]-A[21])*v+(bez(b,[1])[0]-bez(b,[.64])[0])*(.55*r.random()) for v in np.linspace(0,1,15)];pts=np.vstack([A[:22],zz,Bb[:22][::-1]]);pg.addPoly([skia.Point(*map(float,q)) for q in pts],True)
        m=surf(lambda c:c.drawPath(pg,pt()))[...,3]
        B.shadow(m,k=.55,bl=2.2);B.over(np.broadcast_to((base*.42)**2.2,(PH,PW,3)).astype(np.float32),m)
    ph=r.random()*6.28+r.normal(0,.55,cl);cu=np.sort(r.random(cl))
    def fn(c):
        for i in range(n):
            q=i/n;u=np.clip(r.beta(.85,.85),0,1);k=np.argmin(abs(cu-u));uu=u+(cu[k]-u)*.62*T**1.5;uu=uu+(.5-uu)*.45*T**5
            L=A+(Bb-A)*uu[:,None]
            d=np.gradient(L,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-6;nn=np.stack([-d[:,1],d[:,0]],1)
            wv=amp*np.sin(T*freq*6.28+ph[k]+(u-cu[k])*2)*np.clip(T*2.4-.25,0,1)+r.normal(0,.35*j)*T+.25*j*np.sin(T*9+r.random()*6)*T
            L=L+nn*wv[:,None];end=int(34*(tip+(1-tip)*r.random()**1.3))
            sh=.62+.34*math.sin(math.pi*u)+r.normal(0,.13)-dark;sh*=.72+.4*q
            sl=np.cos(T*freq*6.28+ph[k])*(.16 if amp>.8 else 0)
            for s in range(end-1):
                f=T[s];g=math.exp(-((f-hl-.05*math.sin(ph[k]))/.085)**2)*(.85 if q>.45 else .35)+.22*math.exp(-((f-hl-.36)/.1)**2)
                v=np.clip(base*(sh+sl[s]-.18*f)*1.02,0,1);v=v+(hi-v)*min(1,g*(.5+.5*r.random()))
                c.drawLine(*map(float,L[s]),*map(float,L[s+1]),pt(v,.72,w*(1-.55*(s/end)**3)))
    B.paint(fn)
# ---------------------------------------------------------------- Körper
YS=[60,84,90,95,99,104,112,124,134,150,164,172,182,196,210,222,236,300]
WS=[7.7,7.9,11.5,22.5,32,36.2,36.6,33.5,31.8,27,22.4,21.8,23.8,30,34.6,36.4,36.5,36.5]
DS=[8,8,9,11,13,15,17,18,18,16.5,15,14.6,15,17,19,20,20,20]
def koerper():
    y=np.clip(Y[:,0],60,300);w=PI(YS,WS)(y)[:,None];d=PI(YS,DS)(y)[:,None];cx=(100.7+.7*np.sin((y-60)/46))[:,None]
    u=(X-cx)/w;m=np.clip((1-abs(u))*w*K+.5,0,1)*(Y>58)
    h=d*np.sqrt(np.clip(1-abs(u)**2.3,0,1));h=h*np.clip((240-Y)/14,0,1)
    m*=np.clip((236-Y)*K,0,1)
    ma,ha=limb([(82.2,222),(80.5,252),(81,300)],[17.7,18.4,16.2]);mb,hb=limb([(119,222),(120.5,252),(119,300)],[17.7,18.4,16.2])
    h=np.maximum(h,np.maximum(ha,hb)*(Y>206));m=np.maximum(m,np.maximum(ma,mb)*(Y>221))
    h=blur(h,.9)
    h+=blob(85.5,127,11.2,10.4,10.4)+blob(115.5,127,11.2,10.4,10.4)
    h+=ridge([(97,97),(84,95.5),(70,99)],1.1,1.3)+ridge([(103.5,97),(117,95.5),(131,99)],1.1,1.3)+blob(100.3,97,2.2,2,-1.5)
    h+=ridge([(94.5,72),(98.5,95)],1.4,.9)+ridge([(106,72),(102,95)],1.4,.9)
    h+=ridge([(101.5,146),(101.3,186)],1.6,-.42)+ridge([(91,150),(91.5,178),(95,196)],2.6,-.25)+ridge([(112,150),(111,178),(107,196)],2.6,-.25)
    h+=blob(96,158,3.4,4,.12)+blob(107,158,3.4,4,.12)+blob(96,169,3.4,4,.12)+blob(107,169,3.4,4,.12)
    h+=ridge([(76,186),(84,199),(94,208)],2.2,-.35)+ridge([(126,186),(118,199),(108,208)],2.2,-.35)
    h+=blob(101,193,13,9,1.6)+blob(101.2,183,.95,1.7,-2.4)+blob(101.2,180.6,1.4,.8,.5)
    return m,h
def skincol(c,seed):
    s=lin(c['s']);n=noise(seed,9,oct=4)[...,None];f=noise(seed+1,.9,oct=2)[...,None]
    return s*(1+.05*n+.045*f)*(1+n*np.array([.05,-.02,-.03]))
ROT=np.array([1.12,.78,.74])
def haut(B,m,h,c,sh=.5,ao=None):B.lay(m,h,c['_skin'],'skin',sh=sh,ao=ao)
def tube(B,d,w,h0,alb,kind='metal',sh=.5):
    m=mask(d,w);r=w/2;q=np.sqrt(np.clip(r*r-np.clip(r-edt(m>.5)/K,0,r)**2,0,None));B.lay(m,h0+blur(q,.12),alb,kind,sh=sh,sm=.12)
def gem(B,x,y,r,col):
    m=np.clip((r-np.hypot(X-x,Y-y))*K+.5,0,1);h=np.sqrt(np.clip(r*r-(X-x)**2-(Y-y)**2,0,None))
    B.lay(np.clip((r*1.3-np.hypot(X-x,Y-y))*K+.5,0,1),np.sqrt(np.clip(1.7*r*r-(X-x)**2-(Y-y)**2,0,None)),GOLD,'metal',sh=.4,sm=.1)
    B.lay(m,h,lin(col)*(.95+.3*np.sign(np.sin(np.arctan2(Y-y,X-x)*4+.6)*np.sin(np.hypot(X-x,Y-y)/r*4.5+.3))[...,None]),'gem',sh=0,sm=.1)
    B.paint(lambda c:(c.drawCircle(x-r*.35,y-r*.4,r*.22,pt(a=.95)),c.drawCircle(x+r*.35,y+r*.4,r*.4,pt(hexc(col)*.5+.5,.5,bl=r*.2))))
GOLD=np.array([1.0,.60,.17]);STEEL=np.array([.62,.68,.74]);SILB=np.array([.86,.88,.95])
def stoff(col,seed,k=.10):
    we=np.sin(X*K*1.3)*np.sin(Y*K*1.3);return lin(col)*(1+k*we[...,None]*.5+.14*noise(seed,14)[...,None]+.10*noise(seed+3,.8,oct=1)[...,None])
def ornament(B,d,w,col='#f2c55a',a=.85,step=3.2):
    """feine Stickerei entlang eines Pfads"""
    p=P(d);ms=skia.PathMeasure(p,False);L=ms.getLength()
    def fn(c):
        i=0
        while i*step<L:
            r=ms.getPosTan(i*step)
            q,t=(r[0],r[1]) if len(r)==2 else (r[1],r[2]);x,y=q.x(),q.y();a0=math.degrees(math.atan2(t.y(),t.x()))
            c.save();c.translate(x,y);c.rotate(a0)
            for sg in(-1,1):c.drawPath(P(f'M0 0Q{step*.3} {sg*w*.7} {step*.75} {sg*w*.25}'),pt(col,a,.22))
            c.drawCircle(0,0,.38,pt(col,a));c.drawCircle(step/2,0,.2,pt('#ffffff',a*.7));c.restore();i+=1
    B.paint(fn)
# Mimik: Lid tiefer (du), Braue innen/außen (bi, ba), Mundwinkel (mk, + = hängend), Mundbreite (mx), Iris, Blick (gy), Röte
MIMIK={None:dict(du=0,bi=0,ba=0,mk=0,mx=1,iris=1,gy=0,rot=1),
'suess':dict(du=-.35,bi=-.9,ba=-.3,mk=-2.1,mx=1.16,iris=1.13,gy=0,rot=2.1),
'traurig':dict(du=.75,bi=-2.1,ba=1.3,mk=2.1,mx=.9,iris=1.06,gy=.55,rot=1.25),
'frech':dict(du=0,bi=-.9,ba=-.9,mk=-1.2,mx=1.14,iris=1,gy=0,rot=1.5),
'leblos':dict(du=2.0,bi=.3,ba=.5,mk=.12,mx=.96,iris=.98,gy=0,rot=0)}
def biege(d,q,dy=0):
    """Mundpfad verbiegen: Winkel heben/senken, Breite ändern"""
    import re
    return re.sub(r'(-?[\d.]+) (-?[\d.]+)',lambda m:f"{100+(float(m[1])-100)*q['mx']:.3f} {float(m[2])+dy+q['mk']*(((float(m[1])-100)/6)**2-.25):.3f}",d)
def gesicht(B,c,r):
    q0=MIMIK[c.get('mimik')];du=q0['du'];frech=c.get('mimik')=='frech'
    ti=r.uniform(-.3,.7);lf=r.uniform(.9,1.2);nw=r.uniform(.9,1.15);ew=r.uniform(.97,1.06)
    md='M80.5 45C80 31 88 22 100 22C112 22 120 31 119.5 45C119.4 54 116.6 61.500 111 68.5C107.500 73.300 104 76.400 100 76.400C96 76.400 92.500 73.300 89 68.500C83.400 61.500 80.600 54 80.500 45Z'
    m=mask(md);u=np.clip(1-((X-100)/20.3)**2-((Y-48)/29.5)**2,0,1)
    h=17*u**.5
    for s in(-1,1):
        ex=100+s*8.7
        h+=blob(ex,49.2,5,3.2,-1.7)+blob(ex,49.7,3.6,2.2,1.0)+blob(ex+s*1,43.4,5.5,1.7,.65)
        h+=blob(100+s*12,57.5,4.2,3.6,.9,rot=-s*.5)+blob(100+s*11.5,65,3.4,4,-.55)+blob(100+s*3.1*nw,60.2,1.25,1.2,.95)+blob(100+s*4.8,61,1,2,-.35)
        h+=blob(100+s*7.6,66.4,1.1,1.5,-.5)
    prof=np.interp(Y,[37,46,52,57,59.4,61.2,62.6],[0,.7,1.6,2.5,2.9,1.2,0]);h+=prof*np.exp(-.5*((X-100)/(1.5+.045*(Y-41).clip(0)))**2)
    h+=blob(100,58.8,1.7*nw,1.5,.75)+blob(100,63,.7,1.1,-.35)+blob(100,71.7,3.8,.9,-.65)+blob(100,74,3.6,2.4,.9)
    h+=blob(97.6,65.3,1.7,.75,.5*lf)+blob(102.4,65.3,1.7,.75,.5*lf)+blob(100,68.4,3.4,1.15,0.8*lf)+blob(100,66.6,2.6,.35,-.5)
    ao=np.zeros_like(X)
    for s in(-1,1):ao+=blob(100+s*8.7,47.2,5,1.5,.22)+blob(100+s*4.4,48.5,1.2,2.4,.16)
    ao+=blob(100,62.1,3,.5,.32)+blob(100,71.4,3.2,.7,.16)
    alb=c['_skin']*1.0;bl=sum(blob(100+s*12.2,58,4.4,2.8,.34,rot=-s*.45) for s in(-1,1))+blob(100,59,2,1.5,.14)
    bl=bl*q0['rot'];alb=alb*(1-bl[...,None]*np.array([-.10,.42,.34]))
    es=lin(c.get('shadow','#6b3040'));sh=sum(blob(100+s*9.1,46.6,4.6,1.25,.5) for s in(-1,1));alb=alb*(1-sh[...,None]*.75)+es*sh[...,None]*.5
    B.lay(m,h,alb,'skin',sh=.6,sm=.22,ao=np.clip(ao,0,.6))
    if c.get('freckles'):
        q=np.random.default_rng(5);B.paint(lambda k:[k.drawCircle(100+q.normal(0,7.5),56.3+q.normal(0,1.9),q.uniform(.12,.3),pt('#7a3c22',q.uniform(.2,.5))) for _ in range(70)])
    dark=hexc(c['h'])*.34+np.array([.05,.03,.03]);brow=hexc(c.get('brow',c['h']))*.42+np.array([.07,.04,.03])
    def eyes(k):
        for s in(-1,1):k.drawPath(P(f'M{100+s*4.4} {42.2+q0["bi"]}C{100+s*8} {40.7+q0["bi"]*.7} {100+s*12} {39.1+q0["ba"]*.6} {100+s*16.6} {41.8-ti+q0["ba"]}'),pt(brow,.42,1.5,bl=.45))
        for s in(-1,1):
            z=np.random.default_rng(3+s);q=100+s*8.7;I=(q-s*4.7*ew,50.8);O=(q+s*5.1*ew,49.3-ti+(.9 if c.get('mimik')=='traurig' else 0))
            up=f'C{I[0]+s*1.8} {47.3+du} {O[0]-s*3.2} {45.7+du*1.1} {O[0]} {O[1]}';lo=f'C{O[0]-s*1.6} {52.4-(.5 if c.get("mimik")=="suess" else 0)} {I[0]+s*3} {53.5-(.5 if c.get("mimik")=="suess" else 0)} {I[0]} {I[1]}'
            bi,ba=q0['bi'],q0['ba']
            for i in range(330):
                f=z.random();b=bez([(q-s*4.8,42.2+bi),(q-s*1,40.5+bi*.75),(q+s*3.6,38.8-ti*.5+ba*.6),(q+s*8.4,42-ti+ba)],[f])[0];th=(1.15-.85*f)*min(1,.5+f*4);y0=b[1]+z.uniform(-.85,.75)*th
                an=(-.95+1.35*f)+z.normal(0,.14);l=z.uniform(.9,1.6)*(1-.25*f);k.drawLine(b[0],y0,b[0]+s*l*math.cos(an),y0+l*math.sin(an),pt(brow*z.uniform(.75,1.15),.72,.2))
            if frech and s>0:
                w=f'M{I[0]-.2} {I[1]+.6}C{I[0]+s*2.2} 47.200 {O[0]-s*2.4} 46.600 {O[0]+s*1.2} {O[1]+1.1}';k.drawPath(P(w),pt('#3a1512',.45,1.3,bl=.5));k.drawPath(P(w),pt(dark*.6,.97,.75))
                for i in range(16):
                    f=.35+.65*i/15;b=bez([(I[0]-.2,I[1]+.6),(I[0]+s*2.2,47.2),(O[0]-s*2.4,46.6),(O[0]+s*1.2,O[1]+1.1)],[f])[0];an=s*(-.2+1.5*f);l=.7+1.2*f;k.drawLine(b[0],b[1],b[0]+l*math.sin(an),b[1]-l*math.cos(an)*.6+.3*f,pt(dark*.4,.9,.17))
                k.drawPath(P(f'M{I[0]+s*1.5} 52.600Q{q} 53.500 {O[0]-s*1} 52.200'),pt('#7a3a2a',.4,.3,bl=.15));k.drawPath(P(f'M{O[0]+s*2.2} {O[1]+.3}L{O[0]+s*3.6} {O[1]-.3}M{O[0]+s*2.2} {O[1]+1.6}L{O[0]+s*3.6} {O[1]+1.9}'),pt('#7a3a2a',.35,.22,bl=.1));continue
            if c.get('zu'):
                zq=np.random.default_rng(4);lid=f'M{I[0]} {I[1]}C{I[0]+s*2.5} 53.600 {O[0]-s*2} 53 {O[0]+s*.9} {O[1]+.4}'
                k.drawPath(P(f'M{I[0]+s*.8} 48.400C{I[0]+s*3} 45.900 {O[0]-s*3} 44.900 {O[0]+s*.8} {O[1]-1.6}'),pt('#4a1f1c',.4,.3,bl=.18));k.drawPath(P(lid),pt('#3a1512',.5,1,bl=.4));k.drawPath(P(lid),pt(dark*.6,.97,.62))
                for i in range(24):
                    f=.15+.85*i/23;b=bez([I,(I[0]+s*2.5,53.6),(O[0]-s*2,53),(O[0]+s*.9,O[1]+.4)],[f])[0];l=.8+1.1*f;an=s*(-.3+1.2*f);k.drawLine(b[0],b[1],b[0]+l*math.sin(an),b[1]+l*math.cos(an)*.8,pt(dark*.4,.9,.16))
                continue
            al=P(f'M{I[0]} {I[1]}{up}{lo}Z');k.save();k.clipPath(al,True)
            k.drawPath(al,pt('#efe6e2'));k.drawCircle(I[0],I[1]+.2,1.1,pt('#d98a80',.8,bl=.35));k.drawCircle(O[0],O[1]+.8,1.3,pt('#c9a29a',.6,bl=.5))
            tot=c.get('mimik')=='leblos';ix,iy,R=q+.1,49.5+q0['gy']+(.35 if tot else 0),2.75*q0['iris'];e=hexc(c['eye']);e=e*.5+.5*(e@np.array([.3,.6,.1],np.float32))*.9+.06 if tot else e;k.drawCircle(ix,iy,R,pt(e*.28))
            k.drawCircle(ix,iy,R*.9,pt(e*.75));k.drawCircle(ix,iy+.8,R*.62,pt(np.clip(e*1.35+.08,0,1),.75,bl=.5))
            z=np.random.default_rng(3)
            for i in range(80):
                a=z.random()*6.283;r0,r1=R*z.uniform(.42,.5),R*z.uniform(.66,.93);v=np.clip(e*z.uniform(.5,1.9)+z.uniform(0,.12),0,1)
                k.drawLine(ix+r0*math.cos(a),iy+r0*math.sin(a),ix+r1*math.cos(a),iy+r1*math.sin(a),pt(v,.7,.11))
            k.drawCircle(ix,iy,1.18*(1.12 if q0['iris']>1.1 else .8 if tot else 1),pt('#070405'));k.drawCircle(ix,iy,1.4,pt('#070405',.4,bl=.2))
            k.drawPath(P(f'M{I[0]} {I[1]-.2}{up}'),pt('#1a0c10',.62,2.1,bl=.6))
            
            if not tot:
                k.drawOval(skia.Rect.MakeXYWH(ix-1.55,iy-1.75,1.25,1.15),pt(a=.97));k.drawCircle(ix+1,iy+1.1,.36,pt(a=.6,bl=.1))
                if q0['iris']>1:k.drawCircle(ix+1.15,iy+1.05,.55,pt(a=.9));k.drawPath(P(f'M{ix-1.7} {iy+1.3}Q{ix} {iy+2.7} {ix+1.8} {iy+1.1}'),pt(a=.4,w=.45,bl=.2))
            if c.get('mimik')=='traurig':k.drawPath(P(f'M{I[0]+s} 51.900Q{q} 53 {O[0]-s*1.2} 51.300'),pt(a=.75,w=.55,bl=.15))
            k.restore()
            k.drawPath(P(f'M{I[0]+s*.4} {I[1]+.15}C{I[0]+s*3} 53.700 {O[0]-s*1.6} 52.600 {O[0]} {O[1]}'),pt('#e2a596',.5,.4,bl=.12))
            k.drawPath(P(f'M{I[0]+s*3} 53.100C{I[0]+s*5} 53.300 {O[0]-s*1.4} 52.400 {O[0]} {O[1]}'),pt(dark,.55,.2))
            wx,wy=O[0]+s*1.9,O[1]-1.5
            k.drawPath(P(f'M{I[0]} {I[1]}{up}L{wx} {wy}C{O[0]-s*1.4} {O[1]-2.5+du*.75} {I[0]+s*3} {45.5+du} {I[0]} {I[1]}Z'),pt(dark*.6,.97))
            k.drawPath(P(f'M{I[0]+s*.8} {48.4+du*.35}C{I[0]+s*3} {45.3+du*.45} {O[0]-s*3} {43.9+du*.45} {O[0]+s*.8} {O[1]-2.4+du*.2}'),pt('#4a1f1c',.5,.28,bl=.14))
            for i in range(26):
                f=.18+.82*i/25;b=bez([I,(I[0]+s*1.8,46.9+du),(O[0]-s*3.2,45.2+du*1.1),(O[0]+s*.3,O[1]-.3)],[f])[0];l=.9+1.3*f+z.uniform(-.2,.2);an=s*(-.35+1.35*f)
                x1,y1=b[0]+l*math.sin(an),b[1]-l*math.cos(an)*.85;k.drawPath(P(f'M{b[0]:.3f} {b[1]:.3f}Q{b[0]+s*.1:.3f} {(b[1]+y1)/2+.2:.3f} {x1:.3f} {y1:.3f}'),pt(dark*.4,.9,.15))
            for i in range(14):
                f=.3+.7*i/13;b=bez([I,(I[0]+s*3,53.5),(O[0]-s*1.6,52.4),O],[f])[0];k.drawLine(b[0],b[1],b[0]+s*(.1+.5*f),b[1]+.6,pt(dark*.5,.6,.09))
    B.paint(eyes)
    lc=hexc(c.get('lip','#b8434e'));U='M93.900 66.300C96.300 64.700 98 63.500 99 63.700Q100 64.300 101 63.700C102 63.500 103.700 64.700 106.100 66.300C103.200 66.700 101.300 67.100 100 66.900C98.700 67.100 96.800 66.700 93.900 66.300Z'
    D='M93.900 66.300C96.800 66.700 98.700 67.100 100 66.900C101.300 67.100 103.200 66.700 106.100 66.300C104 69.400 102 70.300 100 70.300C98 70.300 96 69.400 93.900 66.300Z'
    auf=2.3 if frech else 0;U=biege(U,q0,-.35 if frech else 0);D0=D;D=biege(D,q0,auf)
    if frech:
        inn=biege('M94.200 66.200C96.800 66.700 98.700 67 100 66.800C101.300 67 103.200 66.700 105.800 66.200C104.500 69 102 70 100 70C98 70 95.500 69 94.200 66.200Z',q0,.5);D=biege('M94 66.100C95.800 68.700 98 69.500 100 69.500C102 69.500 104.200 68.700 106 66.100C104.800 70.300 102.300 71.900 100 71.900C97.700 71.900 95.200 70.300 94 66.100Z',q0,.35)
        B.paint(lambda k:(k.drawPath(P(inn),pt('#2a070c')),k.save(),k.clipPath(P(inn),True),k.drawPath(P(biege('M94.500 66.200C97 66.800 103 66.800 105.500 66.200L104.800 67.700C102 68.400 98 68.400 95.200 67.700Z',q0,.4)),pt('#f6efe8')),k.restore()))
    mm=np.maximum(mask(U),mask(D));mm=mm*np.clip((5.6*q0['mx']+(.5 if frech else 0)-abs(X-100))*3,0,1);mm=blur(mm,.14)
    lines=(1+.12*noise(9,.35,2.4,1))[...,None];B.lay(mm*.86,h+.6*blur(mm,.5),(lc**2.2)*lines*np.where((Y<66.8)[...,None],.72,1.08),'skin',sh=0,sm=.12,spec=.34,gl=38)
    B.paint(lambda k:(k.drawPath(P(biege('M94.200 65.500C96.800 66.800 98.700 67.200 100 66.900C101.300 67.200 103.200 66.800 105.800 65.500',q0)),pt('#3a0d14',0 if frech else .8,.3,bl=.1)),
        k.drawOval(skia.Rect.MakeXYWH(97.2,68.1+auf*.9-q0['mk']*.2,3.4,.8),pt(a=.42,bl=.25)),k.drawOval(skia.Rect.MakeXYWH(97.300,60.900,1.500,.75),pt('#1c0705',.7,bl=.16)),k.drawOval(skia.Rect.MakeXYWH(101.200,60.900,1.500,.75),pt('#1c0705',.7,bl=.16)),
        k.drawOval(skia.Rect.MakeXYWH(98.900,57.500,1.300,1.100),pt('#fff4ea',.4,bl=.3))))
    if frech:
        m,hh=limb([(101,68.6),(101.7,71.2),(102.3,73.9)],[2.15,2.35,2.0]);m=m*np.clip((Y-67.9)*K*.7+.5,0,1);B.lay(m,h+hh*.8-ridge([(101,68),(102.2,73.6)],.32,.7)+.05*noise(3,.6),lin('#e0606c')*(1-.25*np.clip((70-Y)/2.5,0,1))[...,None],'satin',sh=.4,sm=.14,spec=.3)
    if c.get('mimik')=='traurig':
        m,hh=limb([(108.9,53.6),(109.3,57),(109.5,59.4)],[.25,.55,.95]);B.lay(m*.55,h+hh,c['_skin']*1.15+.05,'gem',sh=.25,sm=.1,spec=.8,gl=30);B.paint(lambda k:(k.drawCircle(109.15,59,.3,pt(a=.95)),k.drawPath(P('M108.900 53.600Q109 56 109.300 58'),pt(a=.4,w=.25,bl=.08))))
def ohr(B,c,elf=False):
    for s in(-1,1):
        if elf:pts,rs=[(100+s*19,55),(100+s*23,49),(100+s*30,41),(100+s*37,33)],[2.2,3.4,2.4,.5]
        else:pts,rs=[(100+s*19,57),(100+s*20.6,51),(100+s*20.4,47)],[1.6,2.5,2]
        m,h=limb(pts,rs);h-=.0;haut(B,m,blur(h,.3)-ridge([p for p in pts],.8,1.1),c,.3)
# ---------------------------------------------------------------- Frisuren
def cap(B,c,seed,to=(101,17)):
    """zurückgekämmtes Haar über dem Ansatz"""
    m=mask('M78.500 50C80 35 90 28.300 100 28.300C110 28.300 120 35 121.500 50L123.500 46C126 21 114 13 100 13C86 13 74 21 76.500 46Z');B.lay(m,8+blur(m,2)*4,hexc(c['h'])**2.2*.4,'hair',sh=.4)
    for s,sd in((-1,0),(1,9)):
        strands(B,c['h'],[(100+s*18.6,53),(100+s*19.8,38),(100+s*13,27),to],[(100+s*21.5,50),(100+s*24,28),(100+s*13,14),(to[0],to[1]-3)],420,seed=seed+sd,hl=.45,w=.36,tip=.97)
        strands(B,c['h'],[(100+s*18,45),(100+s*13.5,32),(100+s*7,28),to],[(100,28.3),(100,25),(100,21),(to[0],to[1]-2)],420,seed=seed+sd+1,hl=.4,w=.34,tip=.97)
def hinten(B,c,seed):
    t=c['hair'];h=c['h']
    if t in('long','wave','curly'):
        e,wd,amp,fr={'long':(214,37,.9,1.4),'wave':(180,42,4.4,2.4),'curly':(142,52,3.4,5.0)}[t]
        for s,sd in((-1,0),(1,5)):
            strands(B,h,[(100,16),(100+s*5,40),(100+s*8,60),(100+s*12,e-50),(100+s*7,e)],[(100,13),(100+s*15,15),(100+s*wd*.74,32),(100+s*(wd*(1.1 if t=='curly' else .92)),e*.5),(100+s*wd*.8,e)],1100,amp=amp,freq=fr,seed=seed+sd,dark=.24,hl=.22,cl=12)
    elif t=='bob':
        for s in(-1,1):strands(B,h,[(100,20),(100+s*3,35),(100+s*4,50),(100+s*5,70),(100+s*4,84)],[(100,14),(100+s*17,17),(100+s*27,36),(100+s*28,62),(100+s*20,89)],700,seed=seed+s,dark=.25)
    elif t=='pony':
        strands(B,h,[(106,20),(136,14),(132,70),(127,150)],[(108,13),(160,0),(166,80),(150,170)],1500,amp=1.6,freq=1.7,seed=seed,hl=.26,cl=11)
    elif t=='bun':
        m,q=limb([(100,15),(100.1,15.1)],[10.5,10.5]);B.lay(m,q,h,'hair',sh=0)
        for i in range(5):a=i*1.26;strands(B,h,[(100+9.5*math.cos(a),15+9*math.sin(a)),(100+6*math.cos(a+1),15+6*math.sin(a+1)),(100+4*math.cos(a+2),15+4*math.sin(a+2)),(100+2*math.cos(a+3),15)],[(100+10.5*math.cos(a+1.3),15+10*math.sin(a+1.3)),(100+10.5*math.cos(a+2),15+10*math.sin(a+2)),(100+11*math.cos(a+2.6),15+10*math.sin(a+2.6)),(100+5*math.cos(a+3),15+4*math.sin(a+3))],260,seed=seed+i,under=False,hl=.4)
def vorne(B,c,seed):
    t=c['hair'];h=c['h']
    if t in('pony','bun','braid'):
        cap(B,c,seed)
        for s in(-1,1):strands(B,h,[(100+s*16,33),(100+s*19,42),(100+s*18.500,56),(100+s*17.500,70)],[(100+s*17,31),(100+s*22,42),(100+s*22,58),(100+s*19.500,76)],36,amp=.8,freq=1.3,seed=seed+20+s,under=False)
        if t=='braid':
            pts=[(76+(-1)**i*1.8+3*math.sin(i/2),70+i*9.4) for i in range(10)]
            for i,(x,y) in enumerate(pts):
                s=(-1)**i;m,q=limb([(x-s*5,y-5),(x,y+1),(x+s*4,y+7)],[3,6.2-.2*i,2.6]);B.lay(m,q+20,hexc(h)**2.2*.55,'hair',sh=.55)
                strands(B,h,[(x-s*7,y-6),(x-s*4,y-1),(x-s*1,y+4),(x+s*4,y+9)],[(x-s*1,y-7),(x+s*5,y-4),(x+s*6,y+1),(x+s*6,y+8)],130,seed=seed+i,under=False,hl=.4,w=.34,tip=.95)
            x,y=pts[-1];tube(B,f'M{x-3.500} {y+8}L{x+4.500} {y+8}',3,30,GOLD);strands(B,h,[(x-2,y+9),(x-3,y+14),(x-3,y+18),(x-1,y+24)],[(x+3,y+9),(x+5,y+14),(x+4,y+19),(x+1,y+25)],120,seed=seed+77)
        return
    L={'long':(150,.8,1.3,31),'wave':(150,4.2,2.3,35),'curly':(116,3.8,4.2,40),'bob':(84,.4,1,25)}[t];e,amp,fr,wd=L
    for s,sd in((-1,0),(1,5)):
        px=103
        inn=[(px,24.500),(100+s*8,25.500),(100+s*15.500,32),(100+s*19.300,44),(100+s*19,60),(100+s*(20 if t!='bob' else 17.5),e*.62+20 if t!='bob' else 76),(100+s*(20 if t!='bob' else 13),e)]
        out=[(px-s*.5,14.500),(100+s*14,15.500),(100+s*(23.5 if t!='curly' else 28),25),(100+s*(27.5 if t!='curly' else 35),40),(100+s*wd*.9,62),(100+s*wd,e*.62+18 if t!='bob' else 74),(100+s*(wd*.9),e+3)]
        strands(B,h,inn,out,1500,amp=amp,freq=fr,seed=seed+sd,hl=.2 if t!='bob' else .33,cl=13,w=.4)
        strands(B,h,[(px,25.500),(100+s*9,29),(100+s*17,40),(100+s*19,58)],[(px,20),(100+s*12,20),(100+s*21,34),(100+s*22,60)],260,amp=amp*.25,freq=1.3,seed=seed+sd+2,under=False,hl=.38)
    if t=='bob':strands(B,h,[(103,22),(96,28),(88,37),(83,43)],[(103,19),(112,26),(112,34),(104,41)],700,seed=seed+31,hl=.4,tip=.9)
# ---------------------------------------------------------------- Kleidung
def karo(col,seed,a=0.):
    """Flanellkaro, a = Drehung"""
    u=X*math.cos(a)+Y*math.sin(a);v=-X*math.sin(a)+Y*math.cos(a);st=lambda q,p,w,o:np.clip((w/2-abs(np.mod(q+o,p)-p/2))*3+.5,0,1)
    b=stoff(col,seed);d=.5*(st(u,11,5,0)+st(v,11,5,3));h=.5*(st(u,11,.7,5.5)+st(v,11,.7,8.5));return b*(1-.72*d[...,None])+lin('#f2d9a8')*(.42*h)[...,None]
def hemd(B,c,bm,bh):
    dil=np.clip(blur(bm,.6)*2.6,0,1);n=c['_n'];col=c['a']
    for s in(-1,1):
        x=lambda v:100.5+s*v;d=f'M{x(12.5)} 85C{x(21)} 92 {x(32)} 95 {x(38)} 100L{x(39)} 122C{x(39)} 135 {x(35)} 146 {x(31)} 151C{x(29)} 161 {x(31)} 170 {x(33)} 180C{x(26)} 181 {x(18)} 178 {x(12)} 173C{x(8)} 166 {x(3)} 158 {x(-1.6)} 152L{x(-1.6)} 123C{x(3)} 112 {x(8.5)} 98 {x(12.5)} 85Z'
        f=np.sin((s*(X-100.5)*.55-(Y-138)*.42)+noise(n+s,14,20)*2.6)*np.exp(-((Y-146)/20)**2)*.8+np.sin((X-100.5)*.5+noise(n+3,20)*3)*np.clip((Y-152)/14,0,1)*1.1+.35*noise(n+5,9,4)
        B.lay(mask(d)*dil,bh+1.6+f,karo(col,n+s,.05*s),'cloth',sh=.6,sm=.4)
        B.paint(lambda k:k.drawPath(P(f'M{x(12)} 88C{x(8)} 100 {x(3.5)} 112 {x(-.3)} 123'),pt('#f2d9a8',.55,.25)))
    m=mask('M98.200 122H102.800V153H98.200Z');B.lay(m,bh+3+blur(m,.5),karo(col,n+9),'cloth',sh=.45)
    B.paint(lambda k:[k.drawLine(q,124,q,152,pt('#f2d9a8',.6,.22)) for q in(98.9,102.1)])
    for y in(127,135.5,144,151):gem(B,100.5,y,1,'#efe0c4')
    for s in(-1,1):
        x=lambda v:100.5+s*v;m=mask(f'M{x(10)} 82C{x(14)} 83 {x(20)} 88 {x(24)} 95L{x(13.5)} 107C{x(9.5)} 101 {x(8.5)} 92 {x(10)} 82Z');B.lay(m,30+2*blur(m,1.2),karo(col,n+4,.6*s),'cloth',sh=.6);B.paint(lambda k:k.drawPath(P(f'M{x(22.6)} 95L{x(13.700)} 105.200C{x(10.500)} 100 {x(9.700)} 92 {x(11)} 84'),pt('#f2d9a8',.55,.22)))
        tube(B,f'M{x(21.5)} 179.200Q{x(16)} 177 {x(12)} 172.500',.9,24,stoff(hexc(col)**2.2*.5,3),'cloth',sh=.4)
def aermel(B,c,s):
    n=c['_n'];p=[(100.5-34.5*1,106),(57.5,126),(51,140)] if s<0 else [(135,106),(142.5,126),(146.5,140)]
    m,h=limb(p,[10.3,9.5,8.6]);B.lay(weich(m,c),h+11+.7*np.sin(Y*.7+X*.3*s+noise(n,9)*3),karo(c['a'],n+6,.35*-s),'cloth',sh=.4,sm=.4)
    e=p[-1];q=p[1];l=math.hypot(e[0]-q[0],e[1]-q[1]);dx,dy=(e[0]-q[0])/l,(e[1]-q[1])/l;m,h=limb([(e[0]-dx*2.5,e[1]-dy*2.5),(e[0]+dx*2.5,e[1]+dy*2.5)],[9.6,9.4]);t=(X-e[0])*dx+(Y-e[1])*dy;m=m*np.clip((3.6-abs(t))*K+.5,0,1);B.lay(m,h+13+.8*np.sqrt(np.clip(1-(t/3.8)**2,0,1)),karo(c['a'],n+7,.9*-s),'cloth',sh=.55)
def oberteil(B,c,bm,bh):
    if c['top']=='hemd':return hemd(B,c,bm,bh)
    t=c['top'];col=c['a'];g=GOLD if c.get('gold',1) else SILB
    dil=np.clip(blur(bm,.5)*2.4,0,1)
    cups='M65 122C69 116 77 113.500 85 112.500C92 112.500 98 116 100.500 121.500C103 116 109 112.500 116 112.500C124 113.500 132 116 136 122C137 131 135 139 131 146C121 149 111 149.500 100.500 148.500C90 149.500 80 149 70 146C66 139 64 131 65 122Z'
    edge='M66 122C70 116 77 113.500 85 112.500C92 112.500 98 116 100.500 121.500C103 116 109 112.500 116 112.500C124 113.500 131 116 135 122'
    under='M70 146C80 149 90 149.500 100.500 148.500C111 149.500 121 149 131 146'
    fold=.5*noise(c['_n']+4,16,3.2,2)*np.clip((Y-118)/18,0,1);hh=bh+1.1+fold+ridge([(100.5,120),(100.5,148)],1.6,-1.6)
    if t in('tie','halter'):
        for s in(-1,1):tube(B,f'M{100+s*20} 115C{100+s*15} 104 {100+s*11} 96 {100+s*7.500} 87',2.6,bh+1,stoff(col,3),'satin')
        B.lay(mask(cups)*dil,hh,stoff(col,c['_n']),'satin' if t=='halter' else 'cloth',sh=.6)
        if t=='halter':
            tube(B,edge,1.5,bh+2,g);tube(B,under,2.2,bh+2,g);ornament(B,'M71 139.500C82 143.500 91 144 100.500 142.500C110 144 119 143.500 130 139.500',2.4);gem(B,100.5,123.5,2.3,c['gem'])
            for i in range(7):x=79+i*7.2;tube(B,f'M{x} 149V{154+(3-abs(i-3))*1.500}',.5,bh+3,g,sh=.3);gem(B,x,155.5+(3-abs(i-3))*1.5,.95,c['gem'])
        else:
            tube(B,edge,1.1,bh+2,stoff(np.clip(hexc(col)*.8,0,1)**2.2,8),'cloth');tube(B,under,1.2,bh+2,stoff(np.clip(hexc(col)*.8,0,1)**2.2,8),'cloth')
            for d in('M100.500 146C94 141 87 144 86.500 149C88 153 95 151 100.500 148Z','M100.500 146C107 141 114 144 114.500 149C113 153 106 151 100.500 148Z','M99.500 148C96 155 93 160 91 167L96.500 165L99 168.500C100 160 101 154 101.500 149Z','M101.500 148C105 155 108 160 111 166L105.500 165L103 169C102 160 101 154 100 149Z'):
                m=mask(d);B.lay(m,bh+4+1.6*blur(m,1.2)+.9*noise(4,5,2),stoff(col,5),'cloth',sh=.6)
            gem(B,100.5,147.5,1.7,'#fff2dc')
            pat=np.random.default_rng(2)
            def blumen(k):
                k.save();k.clipPath(P(cups),True)
                for _ in range(34):
                    x,y=pat.uniform(66,135),pat.uniform(114,147)
                    for a in np.arange(5)*1.257:k.drawCircle(x+1.3*math.cos(a),y+1.3*math.sin(a),.75,pt('#fff3dd',.75))
                    k.drawCircle(x,y,.5,pt('#ffc24a',.95))
                k.restore()
            B.paint(blumen)
    elif t=='wrap':
        B.lay(mask(cups)*dil,hh,stoff(col,c['_n']),'cloth',sh=.6)
        d='M124 98L135 103C128 122 104 142 73 147.500L68 136C92 130 114 116 124 98Z';m=mask(d)*dil;B.lay(m,bh+2.4+1.1*np.sin((X*.62+Y)*1.05+noise(6,20)*3),stoff(col,7),'cloth',sh=.6)
        tube(B,'M124 98C114 116 92 130 68 136',1.3,bh+4,g);tube(B,'M135 103C128 122 104 142 73 147.500',1.3,bh+4,g);tube(B,under,1.8,bh+3,g);gem(B,127.5,102,2.6,c['gem'])
    elif t=='corset':
        d='M65 122C69 116 77 113.500 85 112.500C92 112.500 98 116 100.500 121.500C103 116 109 112.500 116 112.500C124 113.500 132 116 136 122C137 140 124 158 123.500 174L130 197C120 202 110 206 101 210C92 206 82 202 72 197L78.500 174C78 158 64 140 65 122Z'
        bones=sum(ridge([(100.5+s*a,124),(100.5+s*b,172),(100.5+s*e,200)],.7,.9) for s in(-1,1) for a,b,e in((9,6,8),(19,12.5,16),(28,18,24)))
        B.lay(mask(d)*dil,bh+1.4+bones+.35*noise(4,7,2.5),stoff(col,c['_n'])*(1+.2*noise(8,2.2,oct=2)[...,None]),'leather',sh=.6)
        tube(B,edge,1.5,bh+3,g if c['id']!='nyx' else STEEL);dk=hexc(col)*.35
        for s in(-1,1):tube(B,f'M{100.500+s*4} 124L{100.500+s*3.500} 206',.8,bh+3,stoff(dk**2.2,2),'leather',sh=.3)
        for i in range(9):
            y=128+i*8.4;B.paint(lambda k:[(k.drawLine(100.5-s*3.6,y+.5,100.5+s*3.6,y+6.7,pt('#000',.35,1.1,bl=.4)),k.drawLine(100.5-s*3.6,y,100.5+s*3.6,y+6,pt(c['b'] if c['id']!='nyx' else '#d5486f',1,.75)),k.drawLine(100.5-s*3.6,y-.15,100.5+s*3.6,y+5.85,pt(a=.35,w=.2))) for s in(-1,1)])
            for s in(-1,1):gem(B,100.5+s*3.8,y,.5,'#fff2dc')
    elif t=='armor':
        mt=c['_metal'];d=cups;eng=sum(ridge([(100.5+s*(8+i*7.5),146),(100.5+s*(11+i*6.8),131)],.5,-.55) for s in(-1,1) for i in range(4))
        B.lay(mask(d)*dil,bh+1.6+ridge([(100.5,120),(100.5,148)],1.6,-1.8)+eng+.06*noise(5,2),mt,'metal',sh=.65,sm=.45)
        tube(B,edge,2,bh+4,g);tube(B,under,2.6,bh+4,g);m=mask('M100.500 124L106 134L100.500 148L95 134Z');B.lay(m,bh+4+2*blur(m,1),g,'metal');gem(B,100.5,135,2.8,c['gem'])
        ornament(B,'M72 134C78 142 88 143 94 139',2,'#ffe6a0',.6);ornament(B,'M107 139C113 143 123 142 129 134',2,'#ffe6a0',.6)
def schulter(B,c):
    for s in(-1,1):
        for i in range(3):
            m,h=limb([(100+s*(29+i*2.4),99+i*6),(100+s*(37+i*1.6),101+i*6.5),(100+s*(41.5+i*.8),108+i*7)],[4,8.4-i*.8,4]);B.lay(m,h*(.8)+30-i,c['_metal'],'metal',sh=.6,sm=.5)
            x=100+s*(37+i*1.6);y=101+i*6.5;tube(B,f'M{x-s*9} {y+5}Q{x} {y+9.500-i*.6} {x+s*6.500} {y+7}',1.1,33,GOLD,sh=.3)
        gem(B,100+s*37,100,2.2,c['gem'])
def unterteil(B,c,bm,bh):
    t=c['bot'];col=c['b'];g=GOLD if c.get('gold',1) else SILB;n=c['_n'];dil=np.clip(blur(bm,.6)*2.6,0,1)
    belt='M70 197.500C84 205.500 118 205.500 132 197.500'
    if t=='shorts':
        reg=np.clip((Y-(197+7*(1-((X-101)/33)**2)))*K,0,1)*np.clip((250-3*abs(X-101)/20-Y)*K,0,1)
        gap=ridge([(101,232),(101,252)],1.1,-6);B.lay(reg*dil,bh+1.3+gap+.8*noise(n,9,2.2,3)*np.clip((Y-205)/20,.2,1)+ridge([(101,206),(101,232)],.6,-.5),stoff(col,n,.3),'leather' if c.get('led') else 'cloth',sh=.6)
        for s in(-1,1):
            tube(B,f'M{101+s*38.5} 246Q{101+s*18} 251 {101+s*3} 249',1.6,bh+3,stoff(hexc(col)**2.2*.6,2),'cloth',sh=.5)
            B.paint(lambda k:(k.drawPath(P(f'M{101+s*13} 207Q{101+s*18} 219 {101+s*32} 218'),pt('#000',.4,.5,bl=.2)),[k.drawLine(101+s*(13.5+i*2),208.500+i*1.200-0.01*i*i,101+s*(14.5+i*2),209.300+i*1.150,pt('#ffe9c0',.8,.22)) for i in range(9)]))
    else:
        rr=np.random.default_rng(n)
        if t=='skirt':d='M69 198C84 205 118 205 133 198C141 214 147 236 149 257C139 262 131 259 123 263C114 259 107 264 100 261C92 264 85 259 77 263C69 259 61 262 53 257C55 236 61 214 69 198Z'
        elif t=='gown':d='M69 198C84 205 118 205 133 198C147 226 158 262 161 293H109C113 274 109 257 97 245C86 257 78 274 75 293H40C43 262 55 226 69 198Z'
        elif t=='sarong':d='M69 198C84 205 118 205 133 198C145 224 149 262 148 293H117C115 274 102 256 74 244C68 230 67 208 69 198Z'
        else:d='M72 200H130L133 250H69Z'
        m=mask(d);w=np.interp(Y,[198,293],[31,60 if t=='gown' else 47]);u=(X-101)/w
        env=np.clip((Y-200)/45,.08,1);ph=1.1*noise(n+2,60,90,2)
        nf=9 if t!='skirt' else 13
        f=np.sin((u*nf+ph)*2.2)+.45*np.sin((u*nf*2.1+ph*2)*2.1+1);hb=16*np.sqrt(np.clip(1-np.clip(abs(u),0,.98)**2.4,0,1))+f*2.1*env+.35*noise(n,6)
        if t=='gown' or t=='sarong':B.shadow(m*(1-0),k=.5)
        B.lay(m,hb+4,stoff(col,n)*(1+.10*f[...,None]*env[...,None]),'satin' if t=='gown' else 'cloth',sh=.7,sm=.5,spec=.16)
        if t=='skirt':ornament(B,'M55 251C62 255 69 252 77 256C85 252 92 257 100 254C107 257 114 252 123 256C131 252 139 255 147 251',2.6)
        if t=='gown':
            tube(B,'M75 293C78 274 86 257 97 245C109 257 113 274 109 293',1.4,40,g,sh=.35);ornament(B,'M70 293C73 270 82 252 96 238',3,a=.8);ornament(B,'M114.500 293C118 272 112 252 98 238',3,a=.8)
        if t=='sarong':
            tube(B,'M74 244C102 256 115 274 117 293',1,40,stoff(c['a'],2),'cloth',sh=.4)
            def flor(k):
                k.save();k.clipPath(P(d),True)
                for _ in range(24):
                    x,y=rr.uniform(72,148),rr.uniform(208,290);q=rr.uniform(2.4,4.2);a0=rr.random()*6;co=[c['a'],'#ff9d4a','#fff'][rr.integers(3)]
                    for i in range(5):
                        a=a0+i*1.257;k.save();k.translate(x+q*.6*math.cos(a),y+q*.6*math.sin(a));k.rotate(math.degrees(a));k.drawOval(skia.Rect.MakeXYWH(-q*.6,-q*.34,q*1.2,q*.68),pt(co,.72));k.drawLine(-q*.5,0,q*.4,0,pt('#a8332f',.4,.18));k.restore()
                    k.drawCircle(x,y,q*.25,pt('#ffd24a',.95))
                k.restore()
            B.paint(flor);m=mask('M69 198C82 204 92 205 98 205C92 213 82 222 70 226C66 215 66 206 69 198Z');B.lay(m,30+f+.8*noise(3,8,3),stoff(c['a'],4),'cloth',sh=.6)
        if t=='plates':
            for i,(x,ww) in enumerate(((74.500,23),(127,23),(101,15))):
                for j in range(3):
                    y=200+j*16;d2=f'M{x-ww/2-j} {y}H{x+ww/2+j}L{x+ww/2+j+1} {y+15}L{x} {y+22}L{x-ww/2-j-1} {y+15}Z';m=mask(d2);B.lay(m,30-j+3*np.sqrt(np.clip(1-((X-x)/(ww/2+j+2))**2,0,1))+blur(m,.8)*2+.05*noise(j,2),c['_metal'],'metal',sh=.65,sm=.5)
                    tube(B,f'M{x-ww/2-j-.5} {y+15}L{x} {y+21.500}L{x+ww/2+j+.5} {y+15}',1.1,36,g,sh=.35)
    if t in('shorts','plates') and t=='shorts' or t=='plates' or t=='skirt':
        tube(B,belt,5.2,34,stoff('#4a2a1c' if t!='plates' else col,3),'leather',sh=.6);B.paint(lambda k:(k.drawPath(P('M70 195.400C84 203.400 118 203.400 132 195.400'),pt('#e8c48a',.7,.22)),k.drawPath(P('M70 199.600C84 207.600 118 207.600 132 199.600'),pt('#e8c48a',.7,.22))))
        m=mask('M95 199.500H107V208.500H95Z');B.lay(m,38+2.5*blur(m,.8),g,'metal',sh=.6);gem(B,101,204,2.4,c['gem'])
        for s in(-1,1):
            for i in range(4):gem(B,101+s*(11+i*5),203.2-.33*(i+1)**1.35,.75,'#fff0d0')
    else:
        tube(B,belt,2.6,34,g);tube(B,'M70 201C84 209 118 209 132 201',1,34,g)
        for i in range(9):x=81+i*5;y=206.500-abs(i-4)**1.7*.22;tube(B,f'M{x} {y}V{y+4}',.45,36,g,sh=.25);gem(B,x,y+5,.9,c['gem'])
        gem(B,101,204,2.9,c['gem'])
# ---------------------------------------------------------------- Gegenstände
def holz(col,seed):return lin(col)*(1+.45*noise(seed,.9,40,2)[...,None]+.25*noise(seed+1,.35,12,1)[...,None])
def stab(B,y0,col='#7a4a2c',r=1.7):
    m,h=limb([(154,y0),(154,296)],[r,r]);B.lay(m,h+.15*noise(3,.8,20),holz(col,4),'leather',sh=.4)
def prop(B,c):
    p=c['prop'];g=GOLD if c.get('gold',1) else SILB
    if p=='sword':
        m=mask('M150.300 176L148.600 72L154 56L159.400 72L157.700 176Z');h=3.2-abs(X-154)*.95+ridge([(154,80),(154,170)],.55,-1.2)+.04*noise(5,1.2,30,1);B.lay(m,h,STEEL*1.05,'metal',sh=.4,sm=.12)
        B.paint(lambda k:[k.drawPath(P(f'M152.800 {84+i*9}L154 {81+i*9}L155.200 {84+i*9}L154 {87+i*9}Z'),pt(c['gem'],.75,.25)) for i in range(9)]);tube(B,'M141 173C146 178 162 178 167 173',3.4,8,g);gem(B,154,176,2.3,c['gem'])
        m,h=limb([(154,178),(154,200)],[1.9,1.9]);B.lay(m,h+.6*np.sin(Y*2.6+X*.8),holz('#54281c',2),'leather');gem(B,154,202.5,2.6,c['gem'])
    elif p=='dagger':
        m=mask('M151.300 173L150.300 128L154 114L157.700 128L156.700 173Z');B.lay(m,3-abs(X-154)*.95,STEEL,'metal',sh=.4,sm=.12);tube(B,'M145 172C149 176 159 176 163 172',2.6,8,STEEL);gem(B,154,174,1.8,c['gem']);m,h=limb([(154,176),(154,196)],[1.7,1.7]);B.lay(m,h+.5*np.sin(Y*2.6),holz('#221520',2),'leather');gem(B,154,197,2,c['gem'])
    elif p=='hammer':
        stab(B,118);m=mask('M133 104H175L178 109V129L175 134H133L130 129V109Z');h=9*np.sqrt(np.clip(1-abs((Y-119)/15.5)**3.2,0,1))+1.3*blur(m,.7)*2+.3*noise(6,3)+ridge([(140,104),(140,134)],.5,-.8)+ridge([(168,104),(168,134)],.5,-.8);B.lay(m,h,STEEL*.62,'metal',sh=.5,sm=.4)
        for x in(146,162):tube(B,f'M{x} 104V134',2,12,g,sh=.4)
        ornament(B,'M149 119H160',3,'#ffd98a',.9);gem(B,154,119,2.4,c['gem'])
    elif p=='trident':
        m,h=limb([(154,100),(154,296)],[1.7,1.7]);B.lay(m,h+.3*np.sin(Y*1.1+X),g*(.9),'metal',sh=.4)
        tube(B,'M141 84V98Q142 110 154 110Q166 110 167 98V84',3.4,6,g);tube(B,'M154 112V76',3.4,7,g)
        for x,y in((141,84),(154,75),(167,84)):m=mask(f'M{x-4} {y+3}L{x} {y-13}L{x+4} {y+3}L{x} {y}Z');B.lay(m,8+2.6-abs(X-x)*.9,g,'metal',sm=.12,sh=.4)
        gem(B,154,110,3,c['gem'])
    elif p=='staff':
        stab(B,116,'#6b4630' if c['id']!='solenne' else '#c98a2e');tube(B,'M154 124C140 118 138 104 146 96M154 124C168 118 170 104 162 96',2.4,6,g);tube(B,'M150 128H158',3,6,g);tube(B,'M150.500 134H157.500',1.6,6,g)
        B.glow(154,104,30,c['orb'],.55);m,h=limb([(154,104),(154.1,104)],[8.6,8.6]);B.lay(m,h,lin(c['orb'])*(1.1+.7*noise(8,5,oct=4)[...,None]),'gem',sh=.2);B.glow(154,105,9,c['orb'],.7);B.paint(lambda k:(k.drawOval(skia.Rect.MakeXYWH(148.5,98,4.2,3),pt(a=.95,bl=.3)),k.drawCircle(158,109,1.6,pt(a=.35,bl=.7))))
    elif p=='angel':
        m,h=limb([(153,296),(154.5,184),(158,110),(168,52)],[2,1.8,1.2,.5]);B.lay(m,h+.25*np.sin(Y*1.4),holz('#9a6a34',4),'leather',sh=.4)
        for y in(160,130,100,75):tube(B,f'M{154.5+(184-y)*.055-1.6} {y}H{154.5+(184-y)*.055+3}',1,6,g,sh=.3)
        m,h=limb([(160,204),(160.1,204)],[6,6]);B.lay(m,h,STEEL,'metal');gem(B,160,204,2,c['gem']);tube(B,'M160 204L169 209',1.4,8,g);gem(B,169.5,209.5,1.6,'#c8402c')
        B.paint(lambda k:(k.drawPath(P('M168 52Q190 90 184 138'),pt('#fff',.85,.3)),k.drawPath(P('M184 146V152Q184 157 180 155'),pt('#dfe6ea',1,.7))));m,h=limb([(184,139),(184,144)],[2.6,3]);B.lay(m,h,lin('#fff')*(Y>141.5)[...,None]+lin('#e0392c')*(Y<=141.5)[...,None],'satin')
    elif p=='blume':
        m,h=limb([(154,296),(153,184),(155,112)],[1.8,1.8,1.5]);B.lay(m,h,stoff('#4f8a2e',3),'cloth',sh=.4)
        for d in('M154 160C166 150 178 152 184 160C174 168 162 168 154 160Z','M154 226C166 216 180 218 188 228C176 236 162 234 154 226Z'):m=mask(d);B.lay(m,3*blur(m,1.5)+.3*np.sin((X-Y)*1.6),stoff('#5c9c34',5),'cloth')
        for n_,r0,w,co in((18,25,3.6,'#f2a414'),(16,21,3.4,'#ffc92e')):
            for i in range(n_):
                a=i*2*math.pi/n_+(w>3.5)*.17;q=lambda v:(155+v*math.cos(a),104+v*math.sin(a));m,h=limb([q(8),q(r0*.66),q(r0)],[2,w,.5]);B.lay(m,h*.5+8+.12*np.sin(((X-155)*-math.sin(a)+(Y-104)*math.cos(a))*4),lin(co)*(.72+.35*np.clip(np.hypot(X-155,Y-104)/r0,0,1))[...,None],'cloth',sh=.3)
        d=np.hypot(X-155,Y-104);an=np.arctan2(Y-104,X-155);m=np.clip((11-d)*K+.5,0,1);B.lay(m,12+np.sqrt(np.clip(150-d*d,0,None))*.4+.5*np.sin(an*13+d*1.6)*np.sin(an*13-d*1.6),lin('#5a2f12')*(1+.9*np.clip(np.sin(an*13+d*1.6),0,1)*(d>5))[...,None],'cloth',sh=.6)
    elif p=='axt':
        stab(B,80,'#5e3620',2)
        for sg in(-1,1):
            x=lambda v:154+sg*v;d=f'M{x(1)} 92C{x(12)} 92 {x(22)} 84 {x(27)} 74C{x(37)} 92 {x(37)} 118 {x(27)} 136C{x(22)} 126 {x(12)} 118 {x(1)} 118Z';m=mask(d);e=np.hypot(X-x(2),(Y-105)*.8);B.lay(m,3+1.8*blur(m,.8)-np.clip(e-25,0,9)*.5+.05*noise(5,2),STEEL*(.75+.5*(e>26))[...,None],'metal',sh=.5,sm=.3)
            ornament(B,f'M{x(7)} 98C{x(16)} 98 {x(22)} 94 {x(25)} 90',2.2,'#ffd98a',.85);ornament(B,f'M{x(7)} 112C{x(16)} 112 {x(22)} 116 {x(25)} 120',2.2,'#ffd98a',.85)
        tube(B,'M154 88V122',5.5,8,g);gem(B,154,105,3.4,c['gem']);m=mask('M150.500 86L154 68L157.500 86Z');B.lay(m,8-abs(X-154),STEEL,'metal')
    elif p=='sense':
        stab(B,78,'#2c1c22',1.8);B.glow(180,88,26,c['gem'],.3);m=mask('M150 72C174 54 197 74 198 124C190 97 174 88 151 90Z');e=blur(m,1.4);B.lay(m,2.6*e+.05*noise(4,3)+ridge([(152,80),(172,75),(188,88),(196,112)],1,.6),STEEL*.9,'metal',sh=.5,sm=.25);ornament(B,'M156 80C172 76 184 86 191 102',2.2,c['gem'],.9)
        tube(B,'M154 70V94',5,8,g);gem(B,154,82,2.8,c['gem']);[tube(B,f'M151.800 {y}H156.200',1.3,6,g,sh=.3) for y in(120,140,215,235)]
    elif p=='buch':
        B.glow(172,116,34,c['orb'],.45);m,h=limb([(153,200),(158,148)],[1.8,1.1]);B.lay(m,h,holz('#5a3420',2),'leather');B.glow(158,146,8,c['orb'],.9)
        for sg in(-1,1):
            x=lambda v:172+sg*v;m=mask(f'M172 104Q{x(13)} 95 {x(27)} 102V136Q{x(13)} 129 172 138Z');B.lay(m,3+2*blur(m,1),stoff(c['a'],3),'leather',sh=.4);m=mask(f'M172 102Q{x(13)} 92 {x(25)} 99V132Q{x(13)} 125 172 135Z');u=abs(X-172)/25;B.lay(m,6+5*np.sin(np.clip(u,0,1)*2.6)+.1*np.sin(X*6),lin('#f8ecd0')*(.7+.3*np.clip(u*4,0,1))[...,None],'cloth',sh=.4)
            B.paint(lambda k:[k.drawPath(P(f'M{x(4)} {105+i*4-.0}Q{x(13)} {100+i*4} {x(21.500)} {103.5+i*4}'),pt('#6b4a78',.75,.55)) for i in range(7)])
        z=np.random.default_rng(6);B.paint(lambda k:[k.drawCircle(z.uniform(148,196),z.uniform(66,102),z.uniform(.3,1),pt(c['orb'],.9)) for _ in range(34)])
        for (x,y,q) in((160,84,4),(178,74,5),(190,88,3)):B.paint(lambda k:(k.drawCircle(x,y,q,pt(c['orb'],.8,.4)),k.drawPath(P(f'M{x} {y-q}L{x+q*.87} {y+q*.5}L{x-q*.87} {y+q*.5}Z'),pt(c['orb'],.8,.35))))
    elif p=='bow':
        m,h=limb([(147,86),(163,104),(168,140),(160,166),(155,184),(160,202),(168,228),(163,264),(147,282)],[1,1.8,2.3,2.7,2.5,2.7,2.3,1.8,1]);B.paint(lambda k:k.drawLine(147,86,147,282,pt('#f6ecd8',.9,.35)));B.lay(m,h+.2*np.sin(Y*2),holz('#8a4f28',3),'leather',sh=.4)
        for y in(110,150,218,258):gem(B,float(np.interp(y,[104,140,166,202,228,264],[163,168,160,160,168,163])),y,1.5,c['gem'])
    elif p=='torch':
        stab(B,140,'#6b3f26',2);m=mask('M146 128H162L158.500 148H149.500Z');B.lay(m,7*np.sqrt(np.clip(1-((X-154)/8.5)**2,0,1))+.5*np.sin(Y*1.8),g,'metal',sh=.4)
        n1=noise(5,10,16,4);n2=noise(9,5,9,3);xx=X-154+n1*7*np.clip((134-Y)/30,0,1);v=(134-Y)/52;w=9.5*np.clip(v*5,0,1)**.5*np.clip(1-v,0,1)**.85;f=np.clip(1-abs(xx)/np.maximum(w,.01),0,1)*(v>0)*(v<1);f=np.clip(f*1.5+n2*.45*(f>0),0,1.4)
        B.glow(154,112,40,'#ff7a1c',.45);col=np.stack([np.clip(f*3,0,1)*1.7,np.clip(f*1.7-.2,0,1)**1.3*1.25,np.clip(f*1.5-.75,0,1)*.8],-1);B.over(col.astype(np.float32),np.clip(f*2.2,0,1))
        z=np.random.default_rng(1);B.paint(lambda k:[k.drawCircle(154+z.normal(0,9),z.uniform(60,122),z.uniform(.2,.6),pt('#ffc45a',.9)) for _ in range(28)])
    elif p=='drink':
        m=mask('M144 152H166L162.500 184H147.500Z');q=9*np.sqrt(np.clip(1-((X-155)/11)**2,0,1));t=np.clip((Y-156)/28,0,1)[...,None];tube(B,'M157 172L166 138L171 136',1.5,4,lin('#e23b56')*(1+.4*np.sign(np.sin(Y*2.2))[...,None]),'satin')
        B.lay(m*.95,q,lin('#ffc23a')*(1-t)+lin('#ff5a3c')*t,'gem',sh=.4,spec=.4);B.paint(lambda k:(k.drawOval(skia.Rect.MakeXYWH(144,149.500,22,5),pt('#ffe9a8',.8)),k.drawOval(skia.Rect.MakeXYWH(144,149.500,22,5),pt(a=.9,w=.5)),k.drawLine(147,157,149.500,180,pt(a=.75,w=1.1,bl=.3)),[k.drawRoundRect(skia.Rect.MakeXYWH(x,y,5,5),.8,.8,pt(a=.32)) for x,y in((149,156),(156,158),(152,163))],
            k.drawCircle(144.5,151,6,pt('#ff8a1f')),k.drawCircle(144.5,151,5,pt('#ffd079')),[k.drawLine(144.5,151,144.5+4.8*math.cos(a),151+4.8*math.sin(a),pt('#ff9a2c',.95,.4)) for a in np.arange(8)*.785]))
    elif p=='potion':
        m,h=limb([(154,192),(154.1,192)],[13,13]);t=np.clip((Y-186-.6*np.sin(X*.7))*K*.6,0,1)[...,None];B.glow(154,192,24,'#ff4fb0',.35);B.lay(m*np.where(t[...,0]>0,.96,.5),h,lin('#d8f7f2')*(1-t)+lin('#e8359a')*(1+.6*noise(4,6,oct=4)[...,None])*t,'gem',sh=.4,spec=.5)
        n=mask('M150 166H158V181H150Z');B.lay(n*.6,4*np.sqrt(np.clip(1-((X-154)/4.2)**2,0,1)),lin('#d8f7f2'),'gem',sh=.3);n=mask('M149.500 159H158.500L157.500 169H150.500Z');B.lay(n,4*np.sqrt(np.clip(1-((X-154)/5)**2,0,1))+.3*noise(2,1),holz('#a5703f',4),'cloth');tube(B,'M149.500 170H158.500',1.6,6,g)
        z=np.random.default_rng(3);B.paint(lambda k:([(k.drawCircle(x,y,r,pt('#ffd0ec',.35)),k.drawCircle(x-r*.3,y-r*.3,r*.3,pt(a=.9))) for x,y,r in[(154+z.normal(0,5),z.uniform(187,201),z.uniform(.4,1.2)) for _ in range(16)]],k.drawPath(P('M144 188Q146 182 150 181'),pt(a=.85,w=1.3,bl=.25))))
    elif p=='fan':
        for i in range(13):
            a=math.radians(-152+i*9.6);b=a+math.radians(9.8);q=lambda r,t:(154+r*math.cos(t),184+r*math.sin(t));A,Bb,Cc,D=q(14,a),q(47,a),q(47,b),q(14,b);m=mask(f'M{A[0]} {A[1]}L{Bb[0]} {Bb[1]}L{Cc[0]} {Cc[1]}L{D[0]} {D[1]}Z');B.lay(m,2+(1.2 if i%2 else -1.2)*(np.arctan2(Y-184,X-154)-a)*9,stoff(c['b'],i),'satin',sh=.25);e=q(46,a);tube(B,f'M154 184L{e[0]} {e[1]}',.8,6,holz('#3a1a14',1),'leather',sh=.3)
        pts=' '.join(('M' if i==0 else 'L')+f'{154+47*math.cos(math.radians(-152+i*5))} {184+47*math.sin(math.radians(-152+i*5))}' for i in range(26));tube(B,pts,1.3,7,g,sh=.2)
        B.paint(lambda k:[(k.drawCircle(x,y,r,pt('#ffd98a',.9,.35)),k.drawCircle(x,y,r*.5,pt('#ffd98a',.7))) for x,y,r in((136,158,5),(154,150,6),(172,158,5),(145,166,2.5),(164,166,2.5))])
def weich(m,c):
    """Arm läuft nahtlos in die Schulter über"""
    return m*(1-np.clip(blur(c['_bm'],.8)*1.6-.3,0,1)*np.clip((127-Y)/16,0,1))
def arme(B,c,teil):
    n=c['_n'];g=GOLD if c.get('gold',1) else SILB
    if teil=='l':
        m,h=limb([(66,106),(58,126),(46.5,149),(54,168),(65,187),(69,194)],[9.2,8,6.1,6.6,4.2,4.3]);haut(B,weich(m,c),h+10,c,.25)
        for i in range(4):m,h=limb([(68+i*.6,190+i*2.6),(76-i*.3,193+i*3),(83.5-i*1.5,197.5+i*3.4)],[2.3,1.95,1.45]);haut(B,m,h+22,c,.5)
        B.paint(lambda k:[(k.save(),k.translate(82.6-i*1.5,197.0+i*3.4),k.rotate(28),k.drawOval(skia.Rect.MakeXYWH(-1.2,-.85,2.6,1.7),pt(c.get('nail',c['a']),.95)),k.drawOval(skia.Rect.MakeXYWH(-.6,-.6,1.2,.45),pt(a=.6,bl=.1)),k.restore()) for i in range(4)])
        a,b=(56,172),(64,185)
    else:
        m,h=limb([(135,106),(142.5,126),(149,149),(152.5,166),(154,180)],[9.2,8,6.1,6.2,4.2]);haut(B,weich(m,c),h+10,c,.25);a,b=(152.5,164),(153.7,175)
    if c['top']=='hemd':aermel(B,c,-1 if teil=='l' else 1)
    if c.get('cuff'):
        m,h=limb([a,b],[7,5.6]);lo=c['_metal'] if c['top']=='armor' else (g if c['cuff']=='m' else holz('#6b3b26',3));B.lay(m,h+14+.5*np.sin((X*(b[0]-a[0])+Y*(b[1]-a[1]))*.16)+.1*noise(4,2),lo,'metal' if c['cuff']=='m' else 'leather',sh=.6)
        for q,r in((a,7.2),(b,5.8)):
            dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy);px,py=-dy/l*r,dx/l*r;tube(B,f'M{q[0]-px} {q[1]-py}Q{q[0]+dx/l*2} {q[1]+dy/l*2} {q[0]+px} {q[1]+py}',1.4,24,g,sh=.4)
        gem(B,(a[0]+b[0])/2,(a[1]+b[1])/2,1.9,c['gem'])
def faust(B,c):
    m,h=limb([(154,179),(154,186)],[5,5.4]);haut(B,m,h+16,c,.4)
    for i in range(4):m,h=limb([(160.2-i*.4,179.4+i*3.3),(154,178.800+i*3.4),(148.600+i*.3,180.2+i*3.300)],[1.9,2.1,1.7]);haut(B,m,h+22,c,.5)
    m,h=limb([(159,178),(154,176.500),(149.500,178)],[2.2,2,1.5]);haut(B,m,h+25,c,.5)
# ---------------------------------------------------------------- Kopfschmuck und Extras
def hintergrund(B,c):
    if c.get('wing')=='drache':
        for s in(-1,1):
            x=lambda v:100+s*v;d=f'M{x(18)} 128C{x(40)} 80 {x(62)} 58 {x(93)} 50C{x(84)} 78 {x(95)} 92 {x(93)} 120C{x(80)} 122 {x(86)} 142 {x(80)} 158C{x(66)} 146 {x(60)} 160 {x(52)} 172C{x(42)} 158 {x(28)} 160 {x(16)} 160Z'
            m=mask(d);v=sum(np.sin(np.arctan2(Y-128,(X-x(20)))*26+noise(3,9)*1.5)*k for k in(1.2,));B.lay(m,8*np.sin(np.arctan2(Y-126,s*(X-x(18)))*9)*.35+v*.5+.6*noise(5,3),lin('#7c1220')*(1+.35*noise(6,7,oct=4)[...,None]),'satin',sh=0,spec=.2)
            for ex,ey in((92,52),(91,119),(79,156),(52,170)):m,h=limb([(x(18),130),(x((18+ex)/2),(130+ey)/2-6),(x(ex),ey)],[2.8,2,.7]);B.lay(m,h+6+.25*np.sin(Y*2),lin('#3a0d14'),'leather',sh=.5)
            m,h=limb([(x(90),54),(x(94),46),(x(95),38)],[2,1.4,.2]);B.lay(m,h,lin('#e8c890'),'leather',sh=.3)
    if c.get('wing')=='engel':
        for s in(-1,1):
            for row,(n,l0,l1,w) in enumerate(((11,88,60,7),(9,60,42,6.2),(8,36,26,5.4))):
                for i in range(n):
                    t=i/(n-1);a=math.radians(-62+t*118);l=l0+(l1-l0)*t;bx,by=100+s*(16+18*(1-t)*.5),124+t*22;ex,ey=bx+s*l*math.cos(a),by+l*math.sin(a);nx,ny=-(ey-by)/l*w,(ex-bx)/l*w
                    d=f'M{bx} {by}C{bx+(ex-bx)*.4+nx*.9} {by+(ey-by)*.4+ny*.9} {bx+(ex-bx)*.85+nx} {by+(ey-by)*.85+ny} {ex} {ey}C{bx+(ex-bx)*.85-nx*.6} {by+(ey-by)*.85-ny*.6} {bx+(ex-bx)*.4-nx*.6} {by+(ey-by)*.4-ny*.6} {bx} {by}Z'
                    m=mask(d);ux,uy=(ex-bx)/l,(ey-by)/l;al=(X-bx)*ux+(Y-by)*uy;ac=abs(-(X-bx)*uy+(Y-by)*ux);B.lay(m,2*np.sqrt(np.clip(1-(ac/w)**2,0,1))+.16*np.sin((al-ac*1.3)*3.2),lin(c.get('wc','#fff1cc'))*(1-.25*row*.3),'satin',sh=.45,spec=.08,sm=.14);B.paint(lambda k:k.drawLine(bx,by,ex,ey,pt('#d9a441',.8,.4)))
    if c['ex']=='sun':
        r=np.hypot(X-100,Y-46);B.glow(100,46,60,'#ffb63a',.5);m=np.clip((1.3-abs(r-47))*K+.5,0,1);B.lay(m,np.sqrt(np.clip(1.7-(r-47)**2,0,None)),GOLD,'metal',sh=0)
        for i in range(24):
            a=i*math.pi/12;l=(56 if i%2 else 52);x,y=100+48*math.cos(a),46+48*math.sin(a);px,py=-math.sin(a)*1.6,math.cos(a)*1.6;m=mask(f'M{x+px} {y+py}L{100+l*math.cos(a)} {46+l*math.sin(a)}L{x-px} {y-py}Z');B.lay(m,3-abs((X-100)*-math.sin(a)+(Y-46)*math.cos(a)),GOLD,'metal',sh=0)
    if c['ex']=='fox':
        strands(B,c['h'],[(118,226),(150,232),(158,176),(168,120)],[(118,262),(186,276),(206,190),(178,108)],1900,amp=1,freq=1.4,seed=3,hl=.35,w=.5,j=2.2,cl=16)
        strands(B,c.get('tip','#fff0dc'),[(172,170),(174,150),(176,130),(176,106)],[(190,176),(192,156),(188,130),(177,102)],700,seed=4,under=False,hl=.5,j=2,w=.5)
def mantel(B,c):
    for s in(-1,1):
        x=lambda v:100+s*v;m=mask(f'M{x(30)} 98C{x(48)} 104 {x(56)} 170 {x(66)} 293H{x(24)}C{x(28)} 220 {x(22)} 160 {x(26)} 120Z');f=np.sin((X-100)*.55+(Y-100)*.02*s+noise(3,40,80)*2)
        B.lay(m,8+f*2.4+.4*noise(6,5),stoff(c['coat'],5)*(1+.12*f[...,None]),'cloth',sh=.4);tube(B,f'M{x(26)} 120C{x(22)} 160 {x(28)} 220 {x(24)} 293',1.6,14,GOLD if c['id']=='zara' else SILB)
def kopf(B,c):
    e=c['ex'];g=GOLD if c.get('gold',1) else SILB
    arc='M77 45C82 33 118 33 123 45'
    if e=='band':tube(B,arc,3.4,20,STEEL if c['id']=='freya' else holz('#8a4a28',3),'metal' if c['id']=='freya' else 'leather');gem(B,100,35.2,2.4,c['gem'])
    if e in('chain','elf','moon'):
        tube(B,arc,1,20,g);[gem(B,100+v,35.300+abs(v)**1.9*.0135,.9,c['gem']) for v in(-15,-10,-5,5,10,15)];gem(B,100,37.5,2.3,c['gem']);tube(B,'M100 40V42',.5,20,g);gem(B,100,43,.8,c['gem'])
    if e=='moon':
        m=mask('M94 14A12 12 0 1 0 107 15A9.600 9.600 0 1 1 94 14Z') if False else np.clip((11-np.hypot(X-100,Y-20))*K+.5,0,1)*np.clip((np.hypot(X-100,Y-15.500)-8.800)*K+.5,0,1);B.glow(100,20,22,'#cfd8ff',.35);B.lay(m,3*blur(m,1),SILB,'metal');gem(B,100,17,1.8,'#9db4ff')
    if e=='flower':
        for (x,y,r) in((119,36,6.5),(123,46,4.6)):
            for i in range(5):
                a=i*1.257+.3;m,h=limb([(x+r*.25*math.cos(a),y+r*.25*math.sin(a)),(x+r*.65*math.cos(a),y+r*.65*math.sin(a)),(x+r*math.cos(a),y+r*math.sin(a))],[r*.14,r*.36,r*.2]);d=np.hypot(X-x,Y-y)/r;B.lay(m,h*.5+20+.12*np.sin(np.arctan2(Y-y,X-x)*30),lin('#fffaf0')*(1-np.clip(1-d*1.7,0,1)[...,None]*np.array([0,.25,.85])),'cloth',sh=.45)
            gem(B,x,y,r*.13,'#ffc22e')
    if e=='kranz':
        z=np.random.default_rng(8)
        for i in range(17):
            f=i/16;x=78+44*f;y=43-10.5*math.sin(math.pi*f);a=z.uniform(-.9,.9)-1.57;m,h=limb([(x,y),(x+3*math.cos(a),y+3*math.sin(a)),(x+6*math.cos(a),y+6*math.sin(a))],[.6,1.8,.3]);B.lay(m,h+20,stoff('#4f9a3c',i),'cloth',sh=.4)
        for i,f in enumerate((.04,.2,.36,.52,.68,.84,.98)):
            x=78+44*f;y=42-10.5*math.sin(math.pi*f);q=3.9 if i%2 else 3.1;co=['#ff7fa0','#fff2dc','#ffc93c'][i%3]
            for j in range(6):a=j*1.047+i;m,h=limb([(x+q*.3*math.cos(a),y+q*.3*math.sin(a)),(x+q*.8*math.cos(a),y+q*.8*math.sin(a))],[q*.2,q*.38]);B.lay(m,h*.6+24,lin(co),'cloth',sh=.4)
            gem(B,x,y,q*.2,'#ffb01e')
    if e=='pirate':
        m=mask('M66 37C68 12 86 3 101 3C116 3 134 12 136 37C122 27 80 27 66 37Z');B.lay(m,16*np.sqrt(np.clip(1-((X-101)/37)**2-((Y-36)/42)**2,0,1))+.5*noise(3,6),stoff('#2a2028',3)*(1+.2*noise(8,2)[...,None]),'leather',sh=.7)
        m=mask('M60 41C62 27 80 20 101 20C122 20 140 27 142 41C124 30 78 30 60 41Z');B.lay(m,14+4*blur(m,1.6)+.4*noise(4,5),stoff('#3a2a30',4),'leather',sh=.6);tube(B,'M60 41C78 30 124 30 142 41',1.5,24,GOLD);tube(B,'M62 36C68 24 84 20 101 20C118 20 134 24 140 36',.8,24,GOLD);ornament(B,'M68 32C84 25 118 25 134 32',2.4);gem(B,101,25.5,2.8,c['gem'])
        for lo,hi,sd in((((126,24),(142,4),(166,2),(182,22)),((128,28),(148,20),(164,18),(180,28)),1),):strands(B,'#f4e6cc',lo,hi,900,seed=sd,j=2.4,w=.4,hl=.4)
        B.paint(lambda k:k.drawPath(P('M127 27C144 12 164 8 180 25'),pt('#a87a4a',.8,.5)))
    if e=='witch':
        m=mask('M76 34C82 18 90 0 122 0C131 1 134 7 131 11C122 8 120 14 122 20L127 34C112 40 90 40 76 34Z');B.lay(m,14*np.sqrt(np.clip(1-((X-101-(30-Y).clip(0)*.35)/27)**2,0,1))+1.3*np.sin(Y*.75+X*.25+noise(3,12)*3),stoff(c.get('hut','#0d6c78'),4),'cloth',sh=.6)
        m=mask('M50 40C62 26 140 26 152 40C138 50 122 38 101 37.500C80 38 64 50 50 40Z');B.lay(m,12+4*blur(m,1.8)+.6*noise(4,9,3),stoff(c.get('hut','#0a5966'),5),'cloth',sh=.75);tube(B,'M77 32.500C90 38 112 38 126 32.500',4.4,24,stoff(c['a'],3),'satin');gem(B,101,36,3,c['gem']);tube(B,'M50 40C64 50 80 38 101 37.500C122 38 138 50 152 40',.9,24,GOLD,sh=.3)
        for i,x in enumerate((84,90,112,118)):gem(B,x,34.800+(1 if i in(1,2) else 0),1.1,'#ffe9d8')
    if e=='fox':
        for s in(-1,1):
            x=lambda v:100+s*v;strands(B,c['h'],[(x(5),24),(x(9),14),(x(15),4),(x(20),3)],[(x(22),33),(x(26),20),(x(25),8),(x(21),3)],700,seed=5+s,j=.7,hl=.6,w=.4,tip=.9);strands(B,c.get('innen','#fbe6d4'),[(x(11),24),(x(13),17),(x(17),10),(x(19.500),5)],[(x(19),27),(x(21),18),(x(21.500),11),(x(20),5)],320,seed=8+s,under=False,j=1.2,hl=.6)
        tube(B,arc,1.2,20,GOLD);gem(B,100,35.5,1.8,c['gem'])
    if e=='horns':
        for s in(-1,1):
            x=lambda v:100+s*v;m,h=limb([(x(13),25),(x(24),20),(x(31),11),(x(27),3)],[4.8,4.6,3,.4]);B.lay(m,h+20+.45*np.sin(np.hypot(X-x(10),Y+4)*1.9),lin('#3b2420')*(1+np.clip((14-Y)/14,0,1)[...,None]*np.array([5,3,1.2])),'leather',sh=.6);tube(B,f'M{x(13.500)} 19.500L{x(17)} 28.500',2.2,28,GOLD)
        tube(B,arc,1.8,20,GOLD);gem(B,100,35.5,2.4,c['gem'])
    if e in('crown','sun'):
        d='M79 37C86 30.500 114 30.500 121 37L125 14L112.500 24L107 8L100 21L93 8L87.500 24L75 14Z' if e=='crown' else 'M79 38C86 31 114 31 121 38L132 25L117 26L121 9L109 21L107 5L100 17L93 5L91 21L79 9L83 26L68 25Z'
        m=mask(d);B.lay(m,14*np.sqrt(np.clip(1-((X-100)/34)**2,0,1))+2.4*blur(m,.7)+.12*noise(3,1.5),g,'metal',sh=.65,sm=.3);tube(B,'M79 37C86 30.500 114 30.500 121 37',2.6,24,g);gem(B,100,28,3.2,c['gem'])
        for v,y in((-9,29.5),(9,29.5),(-16,32),(16,32)):gem(B,100+v,y,1.4,'#fff3e2' if e=='crown' else '#ff5a3c')
        if e=='crown':
            for v,y in((-25,14),(-7,8),(7,8),(25,14)):gem(B,100+v,y,1.7,'#fff6ea')
        else:B.glow(100,26,26,'#ffc34a',.3)
def schmuck(B,c,bh):
    g=GOLD if c.get('gold',1) else SILB
    for s in(-1,1):
        x=100+s*21.8;tube(B,f'M{x} 63V68',.7,24,g);gem(B,x,69.5,1.5,c['gem']);tube(B,f'M{x} 71V75',.5,24,g);gem(B,x,76,.8,c['gem'])
    if c['top'] not in('halter',):
        tube(B,'M88 93C92 103 97 107 100.500 108.500C104 107 109 103 113 93',.8,30,g,sh=.35);gem(B,100.5,110.3,2,c['gem'])
    else:
        tube(B,'M92.500 88.500C96 92.500 105 92.500 108.500 88.500',2.2,16,g);gem(B,100.5,92,1.7,c['gem'])
F=[
dict(id='mira',s='#e3a47d',h='#7a3a20',a='#f2604d',b='#ffdf94',eye='#4f8a5a',hair='wave',top='tie',bot='sarong',ex='flower',prop='drink',gem='#ff6a57',freckles=1,cuff=''),
dict(id='runa',s='#b97c56',h='#241a1c',a='#a8322a',b='#3c5561',eye='#8a5a2a',hair='bun',top='hemd',bot='shorts',ex='band',prop='hammer',gem='#ff8a2a',cuff='l',lip='#a04440'),
dict(id='liv',s='#eab894',h='#d9a540',brow='#8a6428',a='#0b8f97',b='#0a5560',eye='#2f86b8',hair='pony',top='halter',bot='shorts',ex='',prop='trident',gem='#5fd6e0',cuff='m',lip='#c4606a'),
dict(id='tamsin',s='#7d4a30',h='#1a1412',a='#5a8a36',b='#8a5a30',eye='#6b3f1c',hair='curly',top='wrap',bot='skirt',ex='',prop='bow',gem='#7ad04a',cuff='l',lip='#8a3434'),
dict(id='zara',s='#cf946c',h='#4a1822',a='#f4e6d0',b='#8f1c2e',eye='#3f8a70',hair='wave',top='tie',bot='shorts',ex='pirate',prop='sword',gem='#e0263a',coat='#8f1c2e',cuff='l',lip='#b02c3c',nail='#a01c30'),
dict(id='ayla',s='#a9694a',h='#17100f',a='#e03a26',b='#f58a22',eye='#a8641c',hair='long',top='halter',bot='gown',ex='chain',prop='torch',gem='#ff3b2a',cuff='m',lip='#b0322e'),
dict(id='freya',s='#efc4a6',h='#e2bd6a',brow='#94703a',a='#a9bcc6',b='#2d5f8a',eye='#4a90c8',hair='braid',top='armor',bot='plates',ex='band',prop='sword',gem='#4aa8ff',cuff='m',_m=[.62,.68,.74],lip='#c0606a'),
dict(id='sira',s='#edc6a6',h='#cfe6d4',brow='#7f8a72',a='#2f9468',b='#bfe6bf',eye='#3fae6a',hair='long',top='wrap',bot='gown',ex='elf',prop='staff',gem='#3fd68a',orb='#5dffa8',cuff='m',lip='#c8686c'),
dict(id='nyx',s='#ddb09c',h='#2c3358',brow='#23263c',a='#23243a',b='#23243a',eye='#a04ad0',hair='bob',top='corset',bot='shorts',ex='',prop='dagger',gem='#d5386f',coat='#343a66',cuff='l',led=1,gold=0,lip='#9a2448',shadow='#4a2a6a'),
dict(id='coralia',s='#9a6043',h='#12908e',brow='#0f4a4a',a='#cc3a86',b='#0b7682',eye='#18a8a0',hair='curly',top='halter',bot='gown',ex='witch',prop='potion',gem='#ff8ac4',cuff='m',lip='#b8306c',shadow='#0b6f7a'),
dict(id='kitsa',s='#e8b48f',h='#d2581e',a='#fbf0e0',b='#b8222e',eye='#d08a18',hair='pony',top='wrap',bot='skirt',ex='fox',prop='fan',gem='#ff4a3a',cuff='m',lip='#c0303a',nail='#b8222e'),
dict(id='ignara',s='#c08058',h='#a81420',brow='#4a1014',a='#5a1622',b='#33161e',eye='#e08a18',hair='wave',top='armor',bot='plates',ex='horns',prop='sword',gem='#ff5a1f',wing='drache',cuff='m',_m=[.34,.05,.07],lip='#a01c28',shadow='#5a1410'),
dict(id='seluna',s='#dcb8a8',h='#e4e6f4',brow='#8a8ca4',a='#4a60b8',b='#93a6ea',eye='#6a86e0',hair='long',top='halter',bot='gown',ex='moon',prop='staff',gem='#8aa8ff',orb='#a8bcff',gold=0,cuff='m',lip='#b85a74',shadow='#3a4490'),
dict(id='thalassa',s='#653a26',h='#0b4f60',brow='#10242a',a='#14aaa4',b='#0a7a88',eye='#1cc0b8',hair='curly',top='armor',bot='gown',ex='crown',prop='trident',gem='#3ff0e0',cuff='m',_m=[.05,.42,.42],lip='#8a2e40',shadow='#0f7a80'),
dict(id='solenne',s='#935634',h='#f2dc94',brow='#8a6a30',a='#fff4dc',b='#f5a622',eye='#e0a020',hair='long',top='halter',bot='gown',ex='sun',prop='staff',gem='#ff7a2a',orb='#ffd24a',wing='engel',cuff='m',lip='#b04438',shadow='#b8781c'),
dict(id='nala',s='#a4683f',h='#20140f',a='#1f9fb0',b='#d9c08c',eye='#7a4a20',hair='braid',top='tie',bot='shorts',ex='band',prop='angel',gem='#2fd0d8',cuff='l',lip='#a04848'),
dict(id='pia',s='#f0c3a2',h='#b8501e',a='#6f9f3c',b='#f6d9e0',eye='#5a8a3a',hair='bob',top='wrap',bot='sarong',ex='kranz',prop='blume',gem='#ffb02e',freckles=1,cuff='l',lip='#c8606a'),
dict(id='brynja',s='#e6b796',h='#a83c1c',brow='#6a2a14',a='#7a5a3c',b='#4a3020',eye='#4a9a8a',hair='wave',top='armor',bot='skirt',ex='band',prop='axt',gem='#ff9a2a',cuff='l',_m=[.50,.30,.14],lip='#b04a4a',freckles=1),
dict(id='leyla',s='#c08458',h='#2c1812',a='#54288c',b='#7e48c4',eye='#8a5ad0',hair='long',top='corset',bot='gown',ex='chain',prop='buch',gem='#c07aff',orb='#c79aff',cuff='m',lip='#a83a56',shadow='#4a2a80'),
dict(id='felina',s='#b67850',h='#18141c',a='#c81e4a',b='#1e1a26',eye='#8ad02a',hair='pony',top='halter',bot='shorts',ex='fox',prop='dagger',gem='#ff3a6a',cuff='m',led=1,tip='#3a3040',innen='#e8a0a8',lip='#b02848',shadow='#3a1a2a'),
dict(id='morana',hut='#3c1c58',s='#e2c6c0',h='#7a3cb4',brow='#3a2050',a='#1c1424',b='#33204a',eye='#c03a6a',hair='wave',top='corset',bot='gown',ex='witch',prop='sense',gem='#b04aff',gold=0,cuff='m',lip='#7a1c4a',shadow='#4a1a5a'),
dict(id='eira',s='#eccfc4',h='#b4dcf2',brow='#7a98ac',a='#5ab4e0',b='#c4e8f8',eye='#3aa0e0',hair='braid',top='halter',bot='gown',ex='crown',prop='staff',gem='#7ad8ff',orb='#a0ecff',gold=0,cuff='m',lip='#b86a80',shadow='#4a84b0'),
dict(id='raiya',s='#8a5234',h='#ecd23c',brow='#5a4214',a='#2a4ab0',b='#1c2c6a',eye='#ffc81e',hair='bob',top='armor',bot='plates',ex='horns',prop='trident',gem='#ffe03a',cuff='m',_m=[.10,.19,.58],lip='#983a3c',coat='#2438a0'),
dict(id='vespera',s='#6e4230',h='#4a2082',brow='#22143a',a='#1c1430',b='#38217a',eye='#d05aff',hair='long',top='halter',bot='gown',ex='moon',prop='staff',gem='#c45aff',orb='#c45aff',wing='engel',wc='#4a3480',cuff='m',lip='#8a2460',shadow='#5a2a9a')]
FY=[0,108,127,146,166,178,196,214,236,262,292]
FF=[1,1.02,1.165,1.075,1.03,1.05,1.12,1.175,1.17,1.13,1.09]
def kurven(B):
    """Körper samt Kleidung zeilenweise verbreitern: hier den Körperbau einstellen"""
    from scipy.ndimage import map_coordinates as mc
    f=PI(FY,FF)(np.clip(Y[:,:1],0,292));sx=((X-100.8)/f+100.8)*K-.5;yy=np.broadcast_to(np.arange(PH)[:,None],sx.shape)
    q=lambda a:mc(a,[yy,sx],order=3,mode='nearest').astype(np.float32)
    B.c=np.clip(np.dstack([q(B.c[...,i]) for i in range(3)]),0,None);B.a=np.clip(q(B.a),0,1);return B
def drauf(B,C):
    B.shadow(C.a,k=.4);B.c=B.c*(1-C.a[...,None])+C.c;B.a=C.a+B.a*(1-C.a)
def render(i,ziel,k):
    init(k);c=dict(F[i]);n=c['_n']=100+i*37;c['_skin']=skincol(c,n);c['_metal']=np.array(c.get('_m',[.6,.6,.6]));B=Bild()
    hintergrund(B,c);kopfraum(1);hinten(B,c,n);kopfraum(0)
    if c.get('coat'):mantel(B,c)
    bm,bh=koerper();c['_bm']=bm;ao=blob(100,82,11,7,.42)+blob(100.5,150,24,2.2,.16)+blob(101,206,30,3,.1);D=Bild();haut(D,bm,bh,c,0,ao)
    prop(B,c);arme(B,c,'r');unterteil(D,c,bm,bh);oberteil(D,c,bm,bh);arme(D,c,'l');drauf(B,kurven(D));faust(B,c)
    if c['top']=='armor':schulter(B,c)
    kopfraum(1);ohr(B,c,c['ex']=='elf');gesicht(B,c,np.random.default_rng(n));vorne(B,c,n);kopfraum(0);schmuck(B,c,bh);kopfraum(1)
    if c['ex']=='elf':ohr(B,c,True)
    kopf(B,c);B.save(f'{ziel}/{c["id"]}.webp')
def kopfbild(i,k,mimik):
    init(k);c=dict(F[i]);n=c['_n']=100+i*37;c['_skin']=skincol(c,n);c['_metal']=np.array(c.get('_m',[.6,.6,.6]));c['mimik']=mimik;B=Bild();bm,bh=koerper()
    kopfraum(1);ohr(B,c,c['ex']=='elf');gesicht(B,c,np.random.default_rng(n));vorne(B,c,n);kopfraum(0);schmuck(B,c,bh);kopfraum(1);kopf(B,c);return B
def mimiken(i,ziel,k):
    """Ausdrücke als durchsichtige Auflage: nur was sich vom normalen Gesicht unterscheidet"""
    from scipy.ndimage import maximum_filter as mf
    A=kopfbild(i,k,None)
    for m in('suess','traurig','frech','leblos'):
        B=kopfbild(i,k,m);d=np.abs(B.c-A.c).max(-1)>.006;d=blur(mf(d.astype(np.float32),int(1.6*K)),.45);B.a=np.clip(d*1.3,0,1)*np.clip(A.a*20-19,0,1);B.c=B.c*B.a[...,None];B.save(f'{ziel}/{F[i]["id"]}-{m}.webp')
def blinzeln(i,ziel,k):
    """durchsichtiges Bild nur mit geschlossenen Lidern, liegt über der Figur"""
    init(k);c=dict(F[i]);n=c['_n']=100+i*37;c['_skin']=skincol(c,n);c['zu']=1;B=Bild();kopfraum(1);c['_skin']=skincol(c,n) if 0 else c['_skin'];gesicht(B,c,np.random.default_rng(n))
    m=np.zeros_like(X)
    for s in(-1,1):d=((X-100-s*9.3)/7.6)**2+((Y-49.5)/4.9)**2;m=np.maximum(m,np.clip((1-d)*3.2,0,1))
    B.a=B.a*m;B.c=B.c*m[...,None];B.save(f'{ziel}/{c["id"]}-zu.webp')
def outfits(i,ziel,k):
    """Skins: Nachtkleid und Goldrüstung (Gesicht und Haare bleiben, damit die Mimik-Auflagen passen)"""
    alt=dict(F[i]);rot=alt['id'] in('nyx','morana','vespera','leyla')
    for name,neu in(('nacht',dict(a='#6a1026' if rot else '#1b1836',b='#34101e' if rot else '#2c2462',gem='#ff3a5a' if rot else '#8a6cff',top='corset',bot='gown',coat='#2a1016' if rot else '#241c4c')),
                    ('gold',dict(a='#e9b23a',b='#8a2a1e' if alt['id']=='solenne' else '#f1c65a',gem='#ff4a3a' if alt['id']!='solenne' else '#3fd0ff',top='armor',bot='plates',_m=[.95,.58,.16],coat='#8a1c2a'))):
        F[i]={**alt,**neu,'id':alt['id']+'-'+name};render(i,ziel,k)
    F[i]=alt
if __name__=='__main__':
    from multiprocessing import Pool
    fn=render
    if sys.argv[1] in('blinzeln','mimiken','outfits'):fn=globals()[sys.argv[1]];sys.argv.pop(1)
    z,k,*w=sys.argv[1:];os.makedirs(z,exist_ok=True);ids=[i for i,c in enumerate(F) if not w or c['id'] in w]
    with Pool(min(len(ids),os.cpu_count())) as p:p.starmap(fn,[(i,z,float(k)) for i in ids],1)
