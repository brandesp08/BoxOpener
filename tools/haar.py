"""Haare aus vielen einzelnen feinen Haaren, gemeinsam für heldin.py und anime.py.
Töne H: 0 hell, 1 Ansatz, 2 Mitte, 3 Spitze, 4 dunkel, 5 tief, 6 Kontur, 7 Glanz"""
import skia,math
import numpy as np
def _c(h,a):return skia.Color4f(int(h[1:3],16)/255,int(h[3:5],16)/255,int(h[5:7],16)/255,a)
def _f(h,a=1.,bl=0):
    p=skia.Paint(AntiAlias=True);p.setColor4f(_c(h,a))
    if bl:p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,bl))
    return p
def _poly(L,R):
    p=skia.Path();p.addPoly([skia.Point(float(x),float(y)) for x,y in np.vstack([L,R[::-1]])],True);return p
def _verlauf(a,b,c,al=None):
    al=al or [1]*len(c);return skia.GradientShader.MakeLinear(points=[skia.Point(*map(float,a)),skia.Point(*map(float,b))],colors=[_c(q,u).toColor() for q,u in zip(c,al)])
class Bahn:
    """Mittellinie mit Normalen und halber Breite"""
    def __init__(s,f,br,n=44):
        s.T=np.linspace(0,1,n);s.P=np.array([f(t) for t in s.T],float);d=np.gradient(s.P,axis=0);d/=np.maximum(np.hypot(d[:,0],d[:,1]),1e-6)[:,None];s.N=np.stack([-d[:,1],d[:,0]],1);s.W=np.array([br(t) for t in s.T],float)
    def linie(s,o,a,b,m=16):
        t=np.linspace(a,b,m);oo=o(t);g=lambda A:np.interp(t,s.T,A);w=g(s.W)*oo;n=np.stack([g(s.N[:,0]),g(s.N[:,1])],1);return np.stack([g(s.P[:,0]),g(s.P[:,1])],1)+n*w[:,None],n
def faden(k,q,n,u,paint):
    """ein Haar: zur Spitze hin dünner"""
    m=np.linspace(0,1,len(q));w=(u*np.minimum(1,m*6+.35)*np.maximum(.06,1-m**2.2))[:,None];k.drawPath(_poly(q-n*w,q+n*w),paint)
def ton(v,H):return (H[7],.3) if v>1.02 else (H[0],.5) if v>.66 else (H[1],.45) if v>.44 else (H[2],.42) if v>.26 else (H[4],.5) if v>.04 else (H[5],.55)
def strang(k,f,br,w,H,cs,gl=None,seed=1,dichte=1.,dunkel=0.,glanz=1.):
    z=np.random.default_rng(seed*7+3);b0=Bahn(f,br);b=Bahn(f,lambda t:max(br(t),w*.2*min(1,t*5)));P=b0.P
    k.drawPath(_poly(P+b0.N*b0.W[:,None]*1.02+[.3,.5],P-b0.N*b0.W[:,None]*1.02+[.3,.5]),_f(H[6],.4,bl=1.1))
    p=_f('#ffffff',1,.16);p.setShader(_verlauf(P[0],P[-1],cs));k.drawPath(_poly(P+b0.N*b0.W[:,None]*.93,P-b0.N*b0.W[:,None]*.93),p)
    # Volumen: Ränder dunkel, links der Mitte hell
    xs=b0.N[:,0].mean();s=1 if xs>0 else -1
    for o0,o1,c,a in((.45*s,.98*s,H[5],.5),(-.75*s,-.98*s,H[5],.3),(-.5*s,.0,H[0],.3)):k.drawPath(_poly(P+b0.N*(b0.W*o0)[:,None],P+b0.N*(b0.W*o1)[:,None]),_f(c,a*(1-dunkel*.6 if c==H[0] else 1),bl=max(.25,w*.16)))
    n=int((w*30+14)*dichte);ph=z.uniform(0,6,3)
    for i in range(n):
        o=z.uniform(-1.02,1.02);frei=z.random()<.035;d=z.uniform(-.28,.28);we=z.uniform(-.1,.1);pf=z.uniform(0,6);a=0 if z.random()<.5 else z.uniform(0,.55);e=min(1,a+z.uniform(.4,1)) if z.random()<.35 else z.uniform(.84,1)
        q,nn=b.linie(lambda t:o*(1+.28*frei*t)+d*(t-.4)*(1-abs(o))+we*np.sin(t*7+pf),a,e)
        v=.62-.5*abs(o*s+.3)+.2*math.sin(o*7+ph[0])+.12*math.sin(o*17+ph[1])+z.uniform(-.24,.24)-dunkel*.38;c,al=ton(v,H);faden(k,q,nn,z.uniform(.035,.1),_f(c,al*z.uniform(.8,1.35)))
    if gl:
        m=(gl[0]+gl[1])/2;h=max(.05,gl[1]-gl[0]);q0,n0=b0.linie(lambda t:t*0-.5*s,m-h*.8,m+h*.8);q1,_=b0.linie(lambda t:t*0+.35*s,m-h*.8,m+h*.8);k.drawPath(_poly(q0,q1),_f(H[7],.2*glanz,bl=max(.5,w*.22)))
        for i in range(int(n*.75)):
            o=z.normal(-.2*s,.45)
            if abs(o)>.96:continue
            c=m+z.normal(0,h*.24)+.02*math.sin(o*9+ph[2]);l=h*z.uniform(.35,1.15);q,nn=b.linie(lambda t:t*0+o,max(0,c-l/2),min(1,c+l/2),10);mm=np.linspace(0,1,10);u=(z.uniform(.03,.085)*np.sin(np.pi*mm)+.004)[:,None];k.drawPath(_poly(q-nn*u,q+nn*u),_f(H[7],z.uniform(.22,.6)*glanz*(1-.5*abs(o))))
def kappe(k,kap,H,sx=0.,seed=6):
    """Oberkopf: Haare laufen vom Scheitel nach unten, mit weichem Lichtring"""
    z=np.random.default_rng(seed);p=_f('#ffffff');p.setShader(_verlauf((100,6),(100,52),(H[1],H[1],H[2],H[4])));k.drawPath(kap,p);k.save();k.clipPath(kap,True)
    T=np.linspace(0,1,18)[:,None]
    def kurve(f,j=0.):
        q=np.array([(100+sx+f*2.2,7.),(100+sx*.6+f*(20+j),8.5+j),(100+f*(26+j),27.),(100+f*(21.5+j),55.)]);return (1-T)**3*q[0]+3*(1-T)**2*T*q[1]+3*(1-T)*T**2*q[2]+T**3*q[3]
    for o,c,a,bl in((-.95,H[5],.5,2.2),(.97,H[5],.7,2.6),(.62,H[4],.4,2.4),(-.35,H[0],.35,2.4)):A,B=kurve(o-.14),kurve(o+.14);k.drawPath(_poly(A,B),_f(c,a,bl=bl))
    k.drawCircle(100+sx,8,3.4,_f(H[5],.45,bl=1.6))
    def n_(q):d=np.gradient(q,axis=0);d/=np.maximum(np.hypot(d[:,0],d[:,1]),1e-6)[:,None];return np.stack([-d[:,1],d[:,0]],1)
    for i in range(620):
        f=z.uniform(-1.03,1.03);q=kurve(f,z.uniform(-.7,.7));a=0 if z.random()<.6 else int(z.uniform(0,8));q=q[a:];v=.6-.42*abs(f+.25)+.17*math.sin(f*19)+.1*math.sin(f*43+1)+z.uniform(-.24,.24);c,al=ton(v,H);faden(k,q,n_(q),z.uniform(.04,.1),_f(c,al*z.uniform(.7,1.1)))
    for i in range(430):
        f=z.uniform(-.97,.97);q=kurve(f);y=21.5+f*f*9+z.normal(0,1.5)+.9*math.sin(f*15);j=int(np.argmin(abs(q[:,1]-y)));l=z.uniform(1.4,4.6);x0=np.interp(y-l,q[:,1],q[:,0]) if y-l>q[0,1] else q[0,0];x1=np.interp(y+l*.8,q[:,1],q[:,0]);xm=np.interp(y,q[:,1],q[:,0]);g=np.array([(x0,y-l),((x0+xm)/2,y-l/2),(xm,y),((xm+x1)/2,y+l*.4),(x1,y+l*.8)]);u=np.array([.004,.05,.075,.05,.004])[:,None]*z.uniform(.6,1.3);k.drawPath(_poly(g-[1,0]*u,g+[1,0]*u),_f(H[7],z.uniform(.18,.55)*(1-.55*max(0,f))*(1-.3*abs(f))))
    k.restore()
    for i in range(26):   # feine lose Haare am Umriss
        f=z.choice((-1,1))*z.uniform(.94,1.0);q=kurve(f,z.uniform(-.2,.35));a=int(z.uniform(1,9));q=q[a:a+int(z.uniform(5,9))];faden(k,q,n_(q),.05,_f(H[2],.55))
