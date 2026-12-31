"""Skin-Automat und Kapseln: python3 tools/automat.py img"""
import sys,math,numpy as np
from PIL import Image
S=3;W,Hh=640,840
def lin(h):return np.array([(int(h[i:i+2],16)/255)**2.2 for i in(1,3,5)])
L=np.array([-.45,-.65,.62]);L/=np.linalg.norm(L);HV=L+[0,0,1];HV/=np.linalg.norm(HV)
def licht(n,col,gl=60,sp=.8,rand=.25):
    d=np.clip((n@L)*.5+.5,0,1)**1.7;s=np.clip(n@HV,0,1);f=(1-np.clip(n[...,2],0,1))**3
    himmel=np.clip(-n[...,1],0,1)[...,None]*np.array([.75,.6,1.])*.18
    return col*(d*1.15+.06)[...,None]+himmel*.6+(sp*s**gl+.25*s**8*sp)[...,None]+(f*rand)[...,None]*np.array([.8,.6,1.])
class Bild:
    def __init__(b,w,h):b.w,b.h=w,h;b.c=np.zeros((h*S,w*S,3));b.a=np.zeros((h*S,w*S));b.Y,b.X=np.mgrid[0:h*S,0:w*S]/S
    def lay(b,m,c,a=1.):m=np.clip(m,0,1)*a;b.c=b.c*(1-m[...,None])+c*m[...,None];b.a=b.a*(1-m)+m
    def save(b,f):
        c=np.where(b.a[...,None]>1e-4,b.c/np.maximum(b.a,1e-4)[...,None],0);c=np.clip(c,0,None);c=c/(1+np.clip(c-.8,0,None)*.6);i=np.dstack([np.clip(c,0,1)**(1/2.2),b.a]);Image.fromarray((i*255).round().astype(np.uint8),'RGBA').resize((b.w,b.h),3).save(f,quality=90,method=6)
def kapsel(b,x,y,r,col,ang=0.,teil=None,glas=1.):
    u,v=(b.X-x)/r,(b.Y-y)/r;q=u*u+v*v;m=(1-np.sqrt(q))*r*S+.5;z=np.sqrt(np.clip(1-q,0,1));n=np.dstack([u,v,z]);ca,sa=math.cos(ang),math.sin(ang);t=-u*sa+v*ca+.18*z
    if teil=='o':m=np.minimum(m,(-.0-t)*r*S+.5)
    if teil=='u':m=np.minimum(m,(t-.0)*r*S+.5)
    oben=np.clip(-t*r*S+.5,0,1)[...,None];inn=lin(col)*(.75+.7*np.clip(v+.3,0,1))[...,None]
    c=licht(n,inn*oben+lin('#fff6ea')*(1-oben),90,1.1,.4);band=np.clip((.075-abs(t))*r*S+.5,0,1)
    n2=n.copy();n2[...,1]+=t*5;n2/=np.linalg.norm(n2,axis=-1,keepdims=True);c=c*(1-band[...,None])+licht(n2,lin('#ffc93c'),40,.9)*band[...,None]
    b.lay(m,c)
FARBEN=['#2f86f0','#8a3ff0','#ffab1e'];ziel=sys.argv[1]
for i,f in enumerate(FARBEN):
    b=Bild(300,300);kapsel(b,150,150,138,f,-.14);b.save(f'{ziel}/kapsel{i}.webp')
    for t in 'ou':b=Bild(300,300);kapsel(b,150,150,138,f,-.14,t);b.save(f'{ziel}/kapsel{i}{t}.webp')
b=Bild(W,Hh);X,Y=b.X,b.Y
sh=np.exp(-(((X-330)/250)**2+((Y-808)/20)**2)**1.4)*.5;b.lay(sh,np.zeros(3))
def walze(x0,x1,y0,y1,col,r=14,gl=30,sp=.6,wulst=0.):
    cx,hw,cy,hy=(x0+x1)/2,(x1-x0)/2,(y0+y1)/2,(y1-y0)/2;dx,dy=np.abs(X-cx)-hw+r,np.abs(Y-cy)-hy+r;d=np.hypot(np.clip(dx,0,None),np.clip(dy,0,None))+np.minimum(np.maximum(dx,dy),0)-r
    u=np.clip((X-cx)/hw,-1,1);k=np.clip(1+d/r,0,1);ny=np.sign(Y-cy)*k**2*(np.abs(Y-cy)>hy-r)*.9+wulst*(Y-cy)/hy;n=np.dstack([u*.93,ny,np.sqrt(np.clip(1-(u*.93)**2,.02,1))]);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    c=licht(n,lin(col),gl,sp,.3)+np.exp(-((u+.55)/.06)**2)[...,None]*.16;b.lay(-d*S+.5,c)
walze(128,512,755,808,'#4a1a86',14);walze(160,480,520,765,'#7a2fd0',22);walze(120,520,486,540,'#ffc02e',22,40,.9,.8)
# Kuppel mit Kapseln
cx,cy,R=320,275,238
q=np.hypot(X-cx,Y-cy);b.lay((R-q)*S+.5,lin('#2a1260')*(1.1-.5*(Y-cy)[...,None]/R),.72)
z=np.random.default_rng(12);P=[]
for tief in range(3):
    for reihe in range(6):
        for s in range(7):
            x=cx+(s-3)*76+(reihe%2)*38+z.uniform(-9,9)+tief*13;y=cy+R-52-reihe*58+z.uniform(-9,9)-tief*16
            if math.hypot(x-cx,y-cy)<R-46 and y>cy-8-26*tief*.3+18*math.sin(x*.03):P.append((tief,y,x))
for tief,y,x in sorted(P,key=lambda p:(-p[0],p[1])):kapsel(b,x,y,41,FARBEN[z.choice(3,p=[.55,.27,.18])],z.uniform(-2.6,2.6));
n=np.dstack([(X-cx)/R,(Y-cy)/R,np.sqrt(np.clip(1-(q/R)**2,0,1))]);rand=np.clip(q/R,0,1)**7
b.lay((R-q)*S+.5,np.array([.75,.7,1.])*1.1,rand*.5)
fl=np.exp(-(((q-R*.82)/13)**2))*np.exp(-((np.arctan2(Y-cy,X-cx)+2.35)/.42)**4);b.lay(fl,np.ones(3)*1.2,.85)
b.lay(np.exp(-((((X-440)*.8+(Y-390)*.6)/26)**2+((-(X-440)*.6+(Y-390)*.8)/9)**2)),np.ones(3),.3)
walze(232,408,18,58,'#ffc02e',18,40,.9,.8);k=np.hypot(X-320,Y-20)/19;nk=np.dstack([(X-320)/19,(Y-20)/19,np.sqrt(np.clip(1-k*k,0,1))]);b.lay((1-k)*19*S+.5,licht(nk,lin('#ff4a7a'),60,1.))
# Drehknopf, Ausgabe
def scheibe(x,y,r,col,flach=.35,sp=.8):
    q=np.hypot(X-x,Y-y)/r;e=np.clip((q-.8)/.2,0,1);n=np.dstack([(X-x)/r*e,(Y-y)/r*e,np.ones_like(q)*flach+.5]);n/=np.linalg.norm(n,axis=-1,keepdims=True);b.lay((1-q)*r*S+.5,licht(n,lin(col),30,sp))
b.lay(np.exp(-(((X-326)/56)**2+((Y-612)/54)**2)**2),np.zeros(3),.45);scheibe(320,602,50,'#ffc02e');scheibe(320,602,38,'#fff0cf')
u,v=(X-320)*math.cos(.5)+(Y-602)*math.sin(.5),-(X-320)*math.sin(.5)+(Y-602)*math.cos(.5);d=np.maximum(abs(u)-34,abs(v)-9);n=np.dstack([np.clip(u/34,-1,1)**9,v/9*.8,np.ones_like(u)*.7]);n/=np.linalg.norm(n,axis=-1,keepdims=True);b.lay(-d*S+.5,licht(n,lin('#ff4a7a'),30,.8))
def kasten(x0,x1,y0,y1,r):dx,dy=np.abs(X-(x0+x1)/2)-(x1-x0)/2+r,np.abs(Y-(y0+y1)/2)-(y1-y0)/2+r;return np.hypot(np.clip(dx,0,None),np.clip(dy,0,None))+np.minimum(np.maximum(dx,dy),0)-r
b.lay(-kasten(248,392,668,758,20)*S+.5,lin('#ffc02e')*(1.25-.6*((Y-668)/90))[...,None]);d=kasten(258,382,678,752,14);b.lay(-d*S+.5,lin('#1c0b40')*(.5+.9*np.clip((Y-690)/60,0,1))[...,None]);h=b.c.copy(),b.a.copy();kapsel(b,322,728,30,'#ffab1e',.4);u=np.clip((752-Y)*S+.5,0,1);b.c=b.c*u[...,None]+h[0]*(1-u[...,None]);b.a=b.a*u+h[1]*(1-u)
for x,y in((190,560),(450,560),(190,735),(450,735)):scheibe(x,y,8,'#ffd97a')
b.save(ziel+'/automat.webp')
