"""Astra im Anime-Look: python3 tools/anime.py img
Erzeugt astra.webp, astra-zu.webp (Blinzeln), vier Gesichts-Auflagen und zwei Outfits."""
import skia,math,random,sys,os
V=os.environ.get('VARIANTE','')
if not V:
    import subprocess,tempfile,numpy as np
    from PIL import Image
    from scipy.ndimage import maximum_filter,gaussian_filter
    ziel=sys.argv[1];d=tempfile.mkdtemp();lauf=lambda v:subprocess.Popen([sys.executable,os.path.abspath(__file__)],env={**os.environ,'VARIANTE':v,'ORDNER':d})
    assert lauf('maske').wait()==0
    N=['basis','zu','suess','traurig','frech','leblos','nacht','gold']
    for t in(N[:4],N[4:]):assert not any([p.wait() for p in [lauf(v) for v in t]])
    lade=lambda v:Image.open(f'{d}/{v}.png').resize((800,1168),3);b=lade('basis');A=np.asarray(b).astype(np.float32)
    for v in N:
        i=lade(v)
        if v in N[1:6]:
            a=np.asarray(i).astype(np.float32);m=(np.abs(a-A)[...,:3].max(-1)>5).astype(np.float32);m[330:]=0;m[:110]=0;m[:,:300]=0;m[:,500:]=0;m=np.clip(gaussian_filter(maximum_filter(m,9),1.6)*1.25,0,1);i=Image.fromarray(np.dstack([a[...,:3],a[...,3]*m]).round().astype(np.uint8),'RGBA')
        i.save(f'{ziel}/astra'+('' if v=='basis' else '-'+v)+'.webp',quality=90,method=6)
    sys.exit()
K=8;W,Hh=200,292
def col(h,a=1.):
    if len(h)==4:h='#'+''.join(q*2 for q in h[1:])
    n=len(GR[0]) if 'GR' in globals() else 0
    if V in('nacht','gold') and n in(1,3,5,6,7,8,9):
        import colorsys
        R_,G_,B_=[int(h[q:q+2],16)/255 for q in(1,3,5)];H_,S_,V_=colorsys.rgb_to_hsv(R_,G_,B_);L_=.3*R_+.59*G_+.11*B_
        if .48<H_<.76 and S_>.03 or(S_<.04 and n in(5,6)):
            stoff=n in(5,6,9)
            if V=='nacht':u,o=((20,6,48),(150,112,232)) if stoff else ((26,4,30),(214,92,170)) if n!=1 else ((44,14,96),(206,160,255))
            else:u,o=((112,56,12),(255,240,190)) if stoff else ((52,6,18),(236,96,96)) if n!=1 else ((168,84,16),(255,248,214))
            t=L_**(1.5 if V=='nacht' and stoff else 1.);return skia.Color4f(*[(p+(q-p)*t)/255 for p,q in zip(u,o)],a)
    return skia.Color4f(int(h[1:3],16)/255,int(h[3:5],16)/255,int(h[5:7],16)/255,a)
P=skia.Path
import re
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
def path(d):return svgpath(d)
def pt(c,a=1.,w=0,bl=0,sh=None):
    q=skia.Paint(AntiAlias=True);q.setColor4f(col(c,a))
    if sh:q.setShader(sh);q.setAlphaf(a)
    if w:q.setStyle(skia.Paint.kStroke_Style);q.setStrokeWidth(w);q.setStrokeCap(skia.Paint.kRound_Cap);q.setStrokeJoin(skia.Paint.kRound_Join)
    if bl:q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,bl))
    return q
def lg(x0,y0,x1,y1,*cs):return skia.GradientShader.MakeLinear([skia.Point(x0,y0),skia.Point(x1,y1)],[col(c).toColor() if isinstance(c,str) else col(*c).toColor() for c in cs])
def rg(x,y,r,*cs):return skia.GradientShader.MakeRadial(skia.Point(x,y),r,[col(c).toColor() if isinstance(c,str) else col(*c).toColor() for c in cs])
sf=skia.Surface(W*K,Hh*K);k=sf.getCanvas();k.clear(0);k.scale(K,K)
INK='#5a2a3c'
SCH=V!='maske'
GR=['']
MI=dict(du=0,bi=0,ba=0,rot=1.,gy=0)
MI.update({'suess':dict(du=-.3,bi=-.7,ba=-.4,rot=2.1),'traurig':dict(du=1.1,bi=-1.7,ba=1.3,rot=1.3,gy=.5),'frech':dict(bi=-.8,ba=-.8,rot=1.6),'leblos':dict(du=2.7,bi=.7,ba=.4,rot=0.,gy=.3)}.get(V,{}))
du=MI['du']
offen=[0]
def ebene(dx=.6,dy=1.6,bl=1.5,a=.5):
    random.seed(int(dx*7+dy*31+bl*101+a*997));GR[0]=GR[0]+'x'
    if offen[0]:k.restore()
    offen[0]=1;q=skia.Paint()
    if SCH and a:q.setImageFilter(skia.ImageFilters.DropShadow(dx,dy,bl,bl,col('#2a0c3c',a).toColor()))
    k.saveLayer(None,q)
def form(d,fill,schatten=(),licht=(),ink=INK,w=.55,rand=True):
    p=path(d) if isinstance(d,str) else d;k.drawPath(p,fill if isinstance(fill,skia.Paint) else pt(fill));k.save();k.clipPath(p,True)
    for s in schatten:
        q,c,a=s[:3];bl=s[3] if len(s)>3 else 0;k.drawPath(path(q),pt(c,a,bl=bl))
    for s in licht:
        q,c,a,lw=s[:4];k.drawPath(path(q),pt(c,a,w=lw,bl=s[4] if len(s)>4 else 0))
    k.restore()
    if rand:k.drawPath(p,pt(ink,1,w))
    return p
def bz(p,t):
    q=list(p)
    while len(q)>1:q=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(q,q[1:])]
    return q[0]
def band(pts,br,n=28):
    """Fläche entlang einer Bezierkurve, br(t)=halbe Breite"""
    L,R=[],[]
    for i in range(n+1):
        t=i/n;x,y=bz(pts,t);a=bz(pts,max(0,t-.01));b=bz(pts,min(1,t+.01));dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy) or 1;w=br(t);L.append((x-dy/l*w,y+dx/l*w));R.append((x+dy/l*w,y-dx/l*w))
    p=P();p.addPoly([skia.Point(*q) for q in L+R[::-1]],True);return p
def locke(pts,w,c1,c2,ink='#6a1c48',sp=.16,glanz=None,lw=.42):
    br=lambda t:w*(min(1,(t/sp)**.6) if t<sp else ((1-t)/(1-sp))**.62);p=band(pts,br);x0,y0=pts[0];x1,y1=pts[-1]
    k.drawPath(p,pt('#fff',sh=lg(x0,y0,x1,y1,*c1)));k.save();k.clipPath(p,True)
    k.translate(w*.62,0);k.drawPath(band(pts,lambda t:br(t)*.55),pt(c2,.5));k.translate(-w*.62,0)
    for o in(-.35,.1):k.drawPath(band([(x+o*w,y) for x,y in pts],lambda t:.13),pt(ink,.4))
    if glanz:
        g0,g1=glanz;q=[bz(pts,g0+(g1-g0)*i/6) for i in range(7)];pp=P();pp.moveTo(q[0][0]-w*.3,q[0][1]);[pp.lineTo(x-w*.3,y) for x,y in q[1:]];k.drawPath(pp,pt('#ffe3ee',.8,w*.32,.35))
    k.restore();k.drawPath(p,pt(ink,1,lw))
def stern(x,y,q,c='#cfeaff',a=.95):
    k.drawCircle(x,y,q*1.6,pt(c,a*.25,bl=q*.6));k.drawPath(path(f'M{x:.2f} {y-2*q:.2f}L{x+.35*q:.2f} {y-.35*q:.2f}L{x+2*q:.2f} {y:.2f}L{x+.35*q:.2f} {y+.35*q:.2f}L{x:.2f} {y+2*q:.2f}L{x-.35*q:.2f} {y+.35*q:.2f}L{x-2*q:.2f} {y:.2f}L{x-.35*q:.2f} {y-.35*q:.2f}Z'),pt(c,a))
def weich(d,c,a,bl):k.drawPath(path(d),pt(c,a,bl=bl))
def linie(d,c,w,a=1.,bl=0):k.drawPath(path(d),pt(c,a,w=w,bl=bl))
def mix(a,b,t):return '#'+''.join(f'{int(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02x}' for i in(1,3,5))
def ranke(x,y,s,q,c,w=.35):
    linie(f'M{x} {y}C{x+s*3*q} {y-3*q} {x+s*7*q} {y-3*q} {x+s*7.5*q} {y+.2*q}C{x+s*7.7*q} {y+2.4*q} {x+s*5*q} {y+2.6*q} {x+s*5*q} {y+.8*q}',c,w);linie(f'M{x+s*2.4*q} {y-1.8*q}C{x+s*2*q} {y-4.6*q} {x+s*4.6*q} {y-5.6*q} {x+s*5.2*q} {y-4*q}',c,w);k.drawCircle(x+s*5.2*q,y+1*q,w*1.3,pt(c));k.drawCircle(x+s*5*q,y-3.8*q,w*1.2,pt(c))
def strang(pts,w,n,t0,c1,c2,c3,gl=None,lw=.2,ink='#7a2354',seed=1,sp0=.55):
    # Haarstrang aus vielen feinen Strähnen: Grundform, dann Fasern in wechselnden Tönen
    z=random.Random(seed);br=lambda t:w*(sp0+(1-sp0)*min(1,t/t0) if t<t0 else ((1-t)/(1-t0))**.55);p=band(pts,br,44);x0,y0=pts[0];x1,y1=pts[-1]
    k.drawPath(p,pt('#5a1a50',.28,bl=1.2));k.drawPath(p,pt('#fff',sh=lg(x0,y0,x1,y1,c1,c2,c3)));k.save();k.clipPath(p,True)
    for i in range(n):
        o=z.uniform(-1,1);d=z.uniform(-.35,.35);f=z.uniform(.05,.17)*w;hell=z.random()+(-o)*.35
        q=[(x+(o+d*j/(len(pts)-1))*w*.95,y) for j,(x,y) in enumerate(pts)];a,b=sorted((z.uniform(0,.5),z.uniform(.5,1)));g=band(q,lambda t:f*max(0,1-abs((t-(a+b)/2)/((b-a)/2+.05)))**.6+.01,30)
        k.drawPath(g,pt('#ffb4cf' if hell>.95 else '#f58fb4' if hell>.6 else '#b23a7c' if hell>.25 else '#7c2a78',.32 if hell>.95 else .42))
    k.drawPath(band([(x+w*.8,y) for x,y in pts],lambda t:br(t)*.55),pt('#6a2a86',.32,bl=.8))
    if gl:
        for i in range(max(5,int(w*3.2))):
            o=-.85+1.7*i/max(4,int(w*3.2)-1);a=gl[0]+z.uniform(-.025,.025)+abs(o)*.02;b=gl[1]+z.uniform(-.03,.03)-abs(o)*.03;q=[bz(pts,a+(b-a)*u/5) for u in range(6)];pp=skia.Path();pp.moveTo(q[0][0]+o*w,q[0][1]);[pp.lineTo(x+o*w,y) for x,y in q[1:]];k.drawPath(pp,pt('#fff0f6',.62-.25*max(0,o),z.uniform(.12,.34)*min(1,w/3),.09))
    k.restore();k.drawPath(p,pt(ink,.9,lw))
HA=('#e8709c','#d9568e','#8a4bc8');DU='#8e2f74'
random.seed(4)
ebene(a=0)
# Flügel
for lage in(1,0):
  for s in(-1,1):
    for i in range(11 if lage else 10):
        a=math.radians((-74 if lage else -62)+i*13);l=([64,80,92,96,95,90,82,72,60,48,36] if lage else [48,58,66,68,66,60,54,46,38,30])[i]*.86;ox,oy=100+s*15,116;e=(ox+s*l*math.cos(a),oy+l*math.sin(a));m=(ox+s*l*.5*math.cos(a-.16),oy+l*.5*math.sin(a-.16));B0=lambda t:5.6*(t/.66 if t<.66 else (1-t)/.34)**.85+.05
        p=band([(ox,oy),m,e],B0);k.drawPath(p,pt('#8af0ff',.22,bl=2.4));k.drawPath(p,pt('#fff',.9 if lage else .95,sh=lg(ox,oy,*e,'#2c5cc0','#4aa8ea' if lage else '#6fdcf6','#c8fbff')));k.save();k.clipPath(p,True)
        c=lambda t,o:(lambda q,n:(q[0]-n[1]*o,q[1]+n[0]*o))(bz([(ox,oy),m,e],t),(math.cos(a)*s,math.sin(a)))
        for u in range(9):
            t=.12+u*.1;A,Bq,C=c(t,0),c(t+.11,-s*6),c(t+.17,0);D=c(t+.09,s*6)
            for q,cc,al in((Bq,'#ffffff',.34 if u%2 else .12),(D,'#1a4fae',.30 if u%2 else .12)):k.drawPath(path(f'M{A[0]:.2f} {A[1]:.2f}L{q[0]:.2f} {q[1]:.2f}L{C[0]:.2f} {C[1]:.2f}Z'),pt(cc,al))
            linie(f'M{D[0]:.2f} {D[1]:.2f}L{A[0]:.2f} {A[1]:.2f}L{Bq[0]:.2f} {Bq[1]:.2f}','#e8feff',.14,.75)
        k.restore();k.drawPath(p,pt('#24509e',1,.32));k.drawPath(band([(ox,oy),m,e],lambda t:.18*(1-t)+.03),pt('#ffffff',.95));q=c(.9,-1.2*s);
        if i%2==0:stern(q[0],q[1],.9,'#ffffff')
ebene(0,1,2,.4)
# Haare hinten
for i in range(21):
    f=[-1,1][i%2]*(1-(i//2)/10.5);strang([(100+f*20,30),(100+f*41,68),(100+f*31+random.uniform(-4,4),128),(100+f*50+random.uniform(-5,5),172),(100+f*39+random.uniform(-7,7),216+random.uniform(-16,8)-abs(f)*14)],6.4,20,.2,'#a83f80','#94408c','#5a34a4',seed=i,ink='#4a1a5c')
ebene(0,1.5,2,.5)
# Umhang
form('M72 98C52 130 44 200 36 292H164C156 200 148 130 128 98Z',pt('#fff',sh=lg(100,98,100,292,'#22307e','#1a2466','#3a55c4')),[('M72 98C62 150 62 220 62 292H80V98Z','#0e1440',.45),('M128 98C138 150 138 220 138 292H120V98Z','#0e1440',.45)],ink='#0e1238')
k.save();k.clipPath(path('M72 98C52 130 44 200 36 292H164C156 200 148 130 128 98Z'),True)
for s in(-1,1):
    x=lambda v:100+s*v
    for v,u,a in((30,40,.5),(35,51,.35),(41,61,.45)):weich(f'M{x(v-5)} 110C{x(v+4)} 160 {x(u-4)} 230 {x(u-5)} 292H{x(u+1)}C{x(u)} 230 {x(v+6)} 160 {x(v-4)} 110Z','#080c34',a,.8);weich(f'M{x(v+1)} 130C{x(v+6)} 180 {x(u+1)} 240 {x(u+2)} 292H{x(u+3.4)}C{x(u+2)} 240 {x(v+8)} 180 {x(v+1)} 130Z','#7f9cff',.45,.5)
    weich(f'M{x(44)} 200C{x(60)} 215 {x(62)} 260 {x(50)} 285C{x(42)} 262 {x(48)} 236 {x(44)} 200Z','#a65cff',.30,5);weich(f'M{x(52)} 232C{x(58)} 246 {x(56)} 262 {x(49)} 270C{x(48)} 256 {x(54)} 246 {x(52)} 232Z','#5fe4ff',.34,3.5)
for _ in range(330):
    s=random.choice((-1,1));y=random.uniform(125,292);x=100+s*random.uniform(26,34+(y-100)*.16);k.drawCircle(x,y,random.uniform(.08,.3),pt(random.choice(('#ffffff','#bfe4ff','#ffd9f2')),random.uniform(.4,1)))
for _ in range(26):
    s=random.choice((-1,1));y=random.uniform(150,288);stern(100+s*random.uniform(34,40+(y-120)*.13),y,random.uniform(.3,.85))
for s,g in((-1,[(42,186),(48,197),(45,209),(53,217),(51,232),(58,240)]),(1,[(44,192),(50,203),(47,216),(55,226),(52,243),(59,256),(50,262)])):
    linie('M'+'L'.join(f'{100+s*a} {b}' for a,b in g),'#bfe4ff',.2,.8);[stern(100+s*a,b,.8,'#ffffff') for a,b in g]
k.restore()
for s in(-1,1):
    x=lambda v:100+s*v;linie(f'M{x(28.500)} 99C{x(48)} 131 {x(55.500)} 200 {x(63.300)} 292','#6a3c14',1.7);linie(f'M{x(28.500)} 99C{x(48)} 131 {x(55.500)} 200 {x(63.300)} 292','#f0b840',1.1);linie(f'M{x(28.200)} 99C{x(47.700)} 131 {x(55.200)} 200 {x(63)} 292','#fff3c0',.3)
HT='#efbd9c';HS='#cf8570'
for q in(-1,1):
    for j in range(11):
        t=.2+j*.075;X_,Y_=bz([(100+q*28.5,99),(100+q*48,131),(100+q*55.5,200),(100+q*63.3,292)],t);X_-=q*3.4;k.drawCircle(X_,Y_,1.15,pt('#ffe6a0'));f=(j%5-2)*.75;k.save();c_=skia.Path();c_.addCircle(X_,Y_,1.15);k.clipPath(c_,True);k.drawCircle(X_+f+(.0 if f else 9),Y_,1.15,pt('#141c5c'));k.restore();k.drawCircle(X_,Y_,1.15,pt('#f0b840',1,.18))
ebene(0,1,2,.45)
# Hals
form('M93.500 70V86C93 92 82 95 73 98L78 114H122L127 98C118 95 107 92 106.500 86V70Z',HT,[('M90 68H110V80C106 86 98 90 92 86Z',HS,.75),('M100 92C104 98 116 98 126 97L122 116H108Z',HS,.22)],[('M80 98.500C88 98 94 99.500 97 101.500M120 98.500C112 98 106 99.500 103 101.500',HS,.9,.5)])
k.save();k.clipPath(path('M93.500 70V86C93 92 82 95 73 98L78 114H122L127 98C118 95 107 92 106.500 86V70Z'),True);weich('M92 74H109V86C105 92 97 92 92 84Z','#a8485a',.35,1.6);weich('M97 88C98 94 99 98 100 100C101 98 102 94 103.500 88Z','#ffe6d2',.5,1);weich('M80 104C88 102 94 103 98 106L92 109C86 107 82 107 80 108Z','#fff0e0',.55,1.4);linie('M96.500 84C97 90 98 95 99.300 98.500M104.500 85C104 91 102.500 96 101.300 98.500','#b8604e',.3,.6)
k.restore();linie('M91 92C92 98 96 102.500 100 104.500C104 102.500 107 98 108.500 92','#8a5a1c',.6);linie('M91 92C92 98 96 102.500 100 104.500C104 102.500 107 98 108.500 92','#ffd976',.35)
ebene(0,1.2,1.6,.4)
# Rock
form('M80 172C70 200 58 250 54 292H146C142 250 130 200 120 172Z',pt('#fff',sh=lg(100,172,100,292,'#f7f9ff','#dfe6ff','#a9bcf6')),[(f'M{x} 172C{x+d} 215 {x+d*2.2} 260 {x+d*2.6} 292H{x+d*2.6+w}C{x+d*2.2+w*.6} 250 {x+d+w*.2} 210 {x+1.5} 172Z','#7f92dc',.5) for x,d,w in((85,-8,9),(93,-4,8),(101,0,9),(109,4,9),(116,8,9))],[('M50 284Q100 296 150 284','#4a6be0',1,2.2),('M50 280.500Q100 292.500 150 280.500','#f2c45a',1,.7)],ink='#3a4488')
k.save();k.clipPath(path('M80 172C70 200 58 250 54 292H146C142 250 130 200 120 172Z'),True)
for i in range(26):
    x=81+i*1.52;d=(x-100)*1.18;q=random.uniform(.25,.8);weich(f'M{x} {174+random.uniform(0,30)}C{x+d*.35} 210 {x+d*.8} 250 {x+d} 292H{x+d+q*3}C{x+d*.8+q} 250 {x+d*.35+q*.6} 210 {x+.3} 180Z',random.choice(('#5f74c8','#ffffff','#8c7fd8')),random.uniform(.18,.45),.35)
weich('M104 172C116 200 128 250 132 292H150V172Z','#5a5fc0',.26,5);weich('M54 292C58 262 66 232 74 206L78 208C70 236 66 262 64 292Z','#ffffff',.6,1.5);weich('M50 262Q100 276 150 262V292H50Z','#7ad8ff',.22,4)
for i in range(16):
    x=59+i*5.45;y=277.5+10*(1-((x-100)/46)**2)-3.5;ranke(x,y,1 if i%2 else -1,.42,'#d99a2c',.26);stern(x,y-4.2,.45,'#5aa8f0')
for q in(-1,1):
    x=lambda v:100+q*v;weich(f'M{x(8)} 176C{x(16)} 205 {x(22)} 250 {x(20)} 292H{x(50)}C{x(44)} 246 {x(33)} 204 {x(21)} 174Z','#c9b8ff',.22,.2);linie(f'M{x(8)} 176C{x(16)} 205 {x(22)} 250 {x(20)} 292','#ffffff',.4,.95);linie(f'M{x(8.8)} 176C{x(16.8)} 205 {x(22.800)} 250 {x(20.800)} 292','#d99a2c',.25,.95)
    for j in range(13):
        t=.12+j*.072;X_,Y_=bz([(x(8),176),(x(16),205),(x(22),250),(x(20),292)],t);k.drawCircle(X_,Y_,.42,pt('#bff4ff'));k.drawCircle(X_,Y_,.42,pt('#3a6cc0',1,.13))
    for j in range(4):ranke(x(26+j*2.6),196+j*22,q,.75,'#b9a2ea',.22)
for i in range(34):stern(random.uniform(66,134),random.uniform(205,268),random.uniform(.16,.42),'#6aa2f2',.75)
for i in range(47):
    x=54+i*2;y=286+5.4*(1-((x-100)/46)**2);k.drawCircle(x,y+1.2,1.05,pt('#ffffff',.95));k.drawCircle(x,y+1.2,1.05,pt('#6f80d0',1,.18));k.drawCircle(x,y+1.4,.35,pt('#8fa0e4',.8))
k.restore()
form('M91 176L100 236L109 176Z',pt('#fff',sh=lg(100,176,100,236,'#2b4fc0','#1b2f86')),[('M100 176L100 236L109 176Z','#0e1a56',.35)],[('M100 184V226','#8fd8ff',.9,.5)],ink='#1a2258')
linie('M92.400 178L100 230L107.600 178','#f0b840',.5);[ranke(100,190+j*11,q,.5-.08*j,'#ffdc80',.24) for j in range(3) for q in(-1,1)];stern(100,222,.8,'#ffffff')
stern(100,106.3,1.1,'#ffe08a')
ebene(0,1.8,1.6,.45)
# Mieder
form('M77 106C82 103 90 107 100 110C110 107 118 103 123 106C128 116 126 130 121 139C117 150 117 160 121 174Q100 183 79 174C83 160 83 150 79 139C74 130 72 116 77 106Z',pt('#fff',sh=lg(78,100,122,180,'#ffffff','#e3e9ff','#b4c3f4')),[('M121 104C130 118 126 134 121 140C116 152 117 164 122 178H110C107 160 112 146 113 138C119 130 121 116 118 104Z','#7488d4',.5),('M79 138C88 144 95 141 100 137C105 141 112 144 121 138L119 144C110 148 104 146 100 142C96 146 90 148 81 144Z','#7488d4',.45)],[('M100 112V178','#6a7ccc',.9,.5),('M88 146C89 158 88 168 86 177M112 146C111 158 112 168 114 177','#6a7ccc',.9,.4),('M83 112C81 120 81 126 84 132','#fff',1,1.4,.3)],ink='#3a4488')
def gold(d,w=1.7):k.drawPath(path(d),pt('#6a3c14',1,w+.7));k.drawPath(path(d),pt('#f0b840',1,w));k.drawPath(path(d),pt('#fff0b0',1,w*.3))
gold('M77 106C82 103 90 107 100 110C110 107 118 103 123 106');gold('M79 174Q100 183 121 174',2.2)
def stein(x,y,r):
    k.drawCircle(x,y,r+1,pt('#6a3c14'));k.drawCircle(x,y,r+.6,pt('#f0b840'));k.drawCircle(x,y,r,pt('#fff',sh=rg(x+r*.2,y+r*.4,r*1.3,'#c9ffff','#35c8ec','#175a9c')));k.drawCircle(x-r*.35,y-r*.35,r*.28,pt('#fff'))
stein(100,111.5,2.8);stein(100,178.5,2.6)
k.save();k.clipPath(path('M77 106C82 103 90 107 100 110C110 107 118 103 123 106C128 116 126 130 121 139C117 150 117 160 121 174Q100 183 79 174C83 160 83 150 79 139C74 130 72 116 77 106Z'),True)
weich('M104 106C116 112 124 124 120 138C116 150 118 166 124 180H110C106 160 112 148 114 138C116 126 112 114 104 106Z','#5a5fc0',.38,3);weich('M79 140C88 147 95 144 100 140C105 144 112 147 121 140L119 150C108 152 92 152 81 150Z','#5a5fc0',.36,2);weich('M82 110C86 108 92 111 92 118C92 126 86 130 82 126C79 120 79 114 82 110Z','#ffffff',.85,2.2);weich('M105 112C109 110 113 112 113 117C113 123 109 126 106 124C104 120 103 115 105 112Z','#ffffff',.65,2)
for q in(-1,1):
    x=lambda v:100+q*v
    for j in range(3):ranke(100+q*1.4,157+j*7.2,q,.86-.12*j,'#d99a2c',.3)
    linie(f'M{x(3)} 118C{x(9)} 113.500 {x(17)} 112 {x(22.500)} 112.500','#d99a2c',.3);[k.drawCircle(x(5+3.4*j),116.7-j*.85,.42,pt('#5fd8f0')) for j in range(6)]
    linie(f'M{x(11.500)} 147C{x(10.500)} 159 {x(11.500)} 169 {x(13.500)} 178','#ffffff',.25,.9);[linie(f'M{x(11.100-.3*(j%2))} {150+j*2.5}L{x(12.300-.3*(j%2))} {150.600+j*2.5}','#6a7ccc',.22) for j in range(11)]
[linie(f'M98.700 {120+j*3.6}L101.300 {121.6+j*3.6}M101.300 {120+j*3.6}L98.700 {121.6+j*3.6}','#c98a24',.32) for j in range(9)]
for i in range(12):
    for j in range(19):
        x,y=74+i*4.8+(j%2)*2.4,108+j*4;linie(f'M{x} {y-1.5}Q{x+.4} {y-.4} {x+1.5} {y}Q{x+.4} {y+.4} {x} {y+1.5}Q{x-.4} {y+.4} {x-1.5} {y}Q{x-.4} {y-.4} {x} {y-1.5}Z','#8fa4ea',.16,.6)
for i in range(24):x=77+i*2;y=107.5+(5 if False else 0)+4.6*(1-abs(x-100)/23)**1.2;abs(x-100)>4.4 and (k.drawCircle(x,y+1.6,1,pt('#ffffff',.9)),k.drawCircle(x,y+1.6,1,pt('#7d8fd8',.9,.16)),k.drawCircle(x,y+1.7,.3,pt('#7d8fd8',.8)))
k.restore()
for a,b,t in((80,96,186),(104,120,186),(84,97,190),(103,116,190)):
    linie(f'M{a} 178Q{(a+b)/2} {t+3} {b} 179','#6a3c14',.7);linie(f'M{a} 178Q{(a+b)/2} {t+3} {b} 179','#ffd976',.38);stein((a+b)/2,(178.5+t+3)/2+.6,.8)
for q in range(23):x=78+q*2;abs(x-100)>4 and k.drawCircle(x,177.6+4.1*(1-((x-100)/21)**2)-1.0,.55,pt('#fff6dc'))
ebene(1,1.4,1.7,.45)
# Arme
def arm(pts,wi,fill,sch,ink=INK):
    n=len(wi)-1
    def br(t):u=min(t*n,n-1e-6);i=int(u);return wi[i]+(wi[i+1]-wi[i])*(u-i)
    p=band(pts,br,40);k.drawPath(p,fill);k.save();k.clipPath(p,True);k.drawPath(band([(x+4.2,y+1) for x,y in pts],lambda t:br(t)*.8),pt(sch,.45));k.restore();k.drawPath(p,pt(ink,1,.55))
HB=pt(HT);AE=pt('#fff',sh=lg(60,120,60,180,'#2f4fc4','#1c2c84'))
arm([(74,102),(62,116),(56,130),(54,142)],[6.4,6.2,5.2],HB,HS);arm([(126,102),(137,116),(143,130),(146,143)],[6.4,6.2,5.2],HB,HS)
ebene(1,1,1.2,.5)
# Stab
k.drawPath(path('M156 292V72'),pt('#4a2a14',1,3));k.drawPath(path('M156 292V72'),pt('#e2a83a',1,2));k.drawPath(path('M155.500 292V72'),pt('#fff0b0',1,.5))
k.drawCircle(156,56,22,pt('#fff',sh=rg(156,56,22,('#7af4ff',.75),('#7af4ff',0))))
gold('M156 74C141 70 140 46 151 38',1.8);gold('M156 74C171 70 172 46 161 38',1.8)
k.drawPath(path('M156 40L163 55L156 71L149 55Z'),pt('#fff',sh=lg(149,40,163,71,'#f2ffff','#5fe4fa','#2a7fd0')));k.drawPath(path('M156 40L163 55L156 71Z'),pt('#1c62b8',.35));k.drawPath(path('M156 40L163 55L156 71L149 55ZM149 55L156 58L163 55M156 58V71'),pt('#1f4c90',1,.45))
arm([(54,138),(50,150),(60,166),(75,176)],[5.9,5.2,3.6],AE,'#0e1650','#141a4a');arm([(146,139),(149,148),(152,158),(155,168)],[5.9,5,3.6],AE,'#0e1650','#141a4a')
for q,(a,b) in((-1,((-49,146),(-45.500,154))),(1,((48.500,150),(52,158)))):
    for u,v in(a,b):stern(100+u,v,.75,'#9fd4ff')
for q in((55,150),(60,158.5),(67,166.5)):linie(f'M{q[0]-3.4} {q[1]+1.8}Q{q[0]-.5} {q[1]-1.2} {q[0]+2.4} {q[1]-1.6}','#6f8cff',.4,.7,.15);linie(f'M{q[0]-3} {q[1]+2.8}Q{q[0]} {q[1]} {q[0]+2.6} {q[1]-.6}','#080c34',.5,.6,.2)
linie('M69.500 104C62 114 55.500 127 52.600 137','#ffe8d6',1.5,.75,.6);linie('M128 104C134.500 114 140 126 143 138','#ffe8d6',1.3,.7,.6);linie('M52 143C47.500 151 57 165 70 175','#7f9cff',.8,.8,.35)
gold('M48.500 137Q53 141 60 139',1.6);gold('M140.500 139.500Q147 142.500 152 138.500',1.6)
form('M72 172C76 172 82 175 86 180C87 182 85 183 83 182C84 184 82 185 80 184C80 186 77 186 75 184C72 182 70 178 70 175Z',HT,[('M74 180L86 184L78 188Z',HS,.5)],[('M83 182L79 179M80 184L76 181',INK,.8,.35)])
form('M151 167C154 165 160 166 161 169L160.500 180C160 183 152 183 151 180Z',HT,[('M157 165H163V184H157Z',HS,.45)],[('M151 171H160.500M151 174.500H160.500M151 178H160',INK,.8,.35)])
linie('M152 168.500C154 167 158 167 160 168.500','#ffe8d6',.7,.7,.25);[linie(f'M152.300 {y}Q156 {y-.9} 159.300 {y}','#ffe8d6',.55,.6,.2) for y in(172.6,176,179.4)];linie('M151 174.300H160.700','#f0b840',.8);stein(156,174.3,.8)
for a,b,c in((82.6,182.2,-20),(79.6,184,0),(76.2,184.4,15)):k.drawOval(skia.Rect.MakeLTRB(a-.9,b-.7,a+.7,b+.6),pt('#6fb8f0'));k.drawCircle(a-.3,b-.2,.2,pt('#ffffff'))
linie('M78.500 180.400L81.600 178.400','#f0b840',.6);linie('M73 174C76 173.500 80 175.500 83 178.500','#ffe8d6',.7,.7,.25)
def handschuh(pts,t0,t1):
    for i in range(9):
        t=t0+(t1-t0)*i/8;x,y=bz(pts,t);a=bz(pts,t+.02);dx,dy=a[0]-x,a[1]-y;l=math.hypot(dx,dy);dx/=l;dy/=l;w=(4.2 if pts[0][0]<100 else 3.5)-1.5*t
        linie(f'M{x-dy*w:.2f} {y+dx*w:.2f}Q{x+dx*1.8:.2f} {y+dy*1.8:.2f} {x+dy*w:.2f} {y-dx*w:.2f}','#e8b444',.2,.85);k.drawCircle(x+dx*.9,y+dy*.9,.3,pt('#9fe8ff'))
handschuh([(54,138),(50,150),(60,166),(75,176)],.12,.9);handschuh([(146,139),(149,148),(152,158),(155,168)],.12,.86)
# Stabringe und kleine Planeten
for a,b,rot in((25,6,-18),(21,5,24)):
    k.save();k.translate(156,55);k.rotate(rot);rr=skia.Rect.MakeLTRB(-a*.8,-b,a*.8,b);k.drawOval(rr,pt('#6a3c14',.8,.75));k.drawOval(rr,pt('#ffdc80',1,.4));k.restore()
for x,y,q,c1,c2 in((139,60.5,1.9,'#ffd6ec','#b0408c'),(172,47,1.5,'#fff2b8','#d98a1c'),(168,63.5,1.2,'#c8ffff','#1a6cb8')):k.drawCircle(x,y,q+.8,pt(c1,.35,bl=.8));k.drawCircle(x,y,q,pt('#fff',sh=rg(x-q*.4,y-q*.4,q*1.5,c1,c2)));k.drawCircle(x,y,q,pt('#3a1a50',1,.2))
for u,v,w_ in(((149,55),(153,47),(156,58)),((163,55),(159,47),(156,58)),((149,55),(153,64),(156,58)),((163,55),(159,64),(156,58))):k.drawPath(path(f'M{u[0]} {u[1]}L{v[0]} {v[1]}L{w_[0]} {w_[1]}Z'),pt('#ffffff',.28));linie(f'M{v[0]} {v[1]}L{w_[0]} {w_[1]}','#e8ffff',.18)
k.drawCircle(153.5,49.5,1,pt('#ffffff',.9,bl=.4))
for i in range(4):stein(156,82+i*0+(i*2.9),.85-.08*i)
form('M156 92C163 96 168 104 164 114C170 122 168 134 173 142C166 138 163 128 162 118C158 110 160 102 155 95Z',pt('#fff',sh=lg(156,92,172,142,'#7a9cff','#3a4cc8','#a45ce0')),[('M160 100C166 108 162 114 166 124L172 140L163 124Z','#141a5c',.4,.6)],[('M158 95C164 102 164 108 162 114','#ffffff',.6,.5,.2)],ink='#1a2258',w=.35)
ebene(0,1.8,1.4,.5)
# Schulterschutz
for s in(-1,1):
    x=lambda v:100+s*v
    for j in(2,1,0):form(f'M{x(20)} {97+j*5}C{x(26)} {91+j*5} {x(36)} {93+j*5} {x(39+j*.6)} {103+j*5.6}C{x(34)} {108+j*5} {x(26)} {108+j*5} {x(21)} {105+j*4}Z',pt('#fff',sh=lg(x(20),92,x(40),112,'#ffffff','#c9d4ff','#8398e2')),(),[(f'M{x(24)} {97+j*5}Q{x(31)} {94+j*5} {x(36)} {100+j*5}','#fff',1,.9)],ink='#34407e')
    for j in(0,1,2):linie(f'M{x(21.5)} {105+j*4}C{x(26)} {107.4+j*5} {x(34)} {107.4+j*5} {x(38.4+j*.6)} {103.3+j*5.6}','#6a3c14',.75);linie(f'M{x(21.5)} {105+j*4}C{x(26)} {107.4+j*5} {x(34)} {107.4+j*5} {x(38.4+j*.6)} {103.3+j*5.6}','#f4c450',.42)
    ranke(x(31),101,s,.6,'#d99a2c',.26);stein(x(28),100,1.9)
ebene(0,2.4,2.2,.5)
# Kopf: Ohren, Gesicht (erwachsen: längliche Form, schmale Augen)
for s in(-1,1):x=lambda v:100+s*v;form(f'M{x(17)} 50C{x(21)} 46 {x(23)} 50 {x(21)} 57C{x(20)} 61 {x(18)} 63 {x(16)} 61Z',HT,(),[(f'M{x(18)} 52Q{x(21)} 52 {x(19)} 58',HS,.9,.5)]);stein(x(18.6),65,1.1)
form('M82 34C81 46 81.500 55 84 62C86.500 69 94 77.500 100 79.500C106 77.500 113.500 69 116 62C118.500 55 119 46 118 34C112 20 88 20 82 34Z',pt('#fff',sh=lg(100,30,100,80,'#f7ccae','#f3c3a4')),[('M80 28H120V46C114 43 110 48 104 44C98 48 92 43 80 48Z',HS,.42),('M116 44C117 58 112 70 101 80L122 80V40Z',HS,.4),('M84 60C88 58 92 60 92 63C91 66 87 67 84 64Z','#e8705e',.28,1.4),('M108 60C112 58 116 60 116 62C114 66 110 66 108 63Z','#e8705e',.28,1.4)])
k.save();k.clipPath(path('M82 34C81 46 81.500 55 84 62C86.500 69 94 77.500 100 79.500C106 77.500 113.500 69 116 62C118.500 55 119 46 118 34C112 20 88 20 82 34Z'),True);linie('M84 62C86.500 69 94 77.500 100 79.500','#ffe9da',1.1,.7,.6);linie('M116 60C113.500 69 107 76.500 101.500 79','#ff9f8a',.9,.55,.6);weich('M86.500 57.500C89 57 92 58.500 91.500 60.500C89.500 62 87 61 86.500 57.500Z','#fff3ea',.55,.8);weich('M113.500 57.500C111 57 108.500 58.500 109 60.500C110.500 62 113 61 113.500 57.500Z','#fff3ea',.4,.8);weich('M96 36H104L102 47H98Z','#fff1e2',.45,1.5)
k.restore();stern(87.2,62.2,.36,'#5fc8f4');stern(89,63.8,.22,'#5fc8f4');stern(112.800,62.2,.36,'#5fc8f4');stern(111,63.8,.22,'#5fc8f4')
weich('M84 40H116V47C108 50 92 50 84 47Z','#a03c5a',.28,1.6);weich('M98.600 52C99 57 99 61 99.200 62.500C100 62.600 100.700 62 100.700 60C100.500 57 100.300 54 100.500 52Z','#fff3e6',.75,.5);weich('M93 74.500C97 77 103 77 107 74.500L104 78.500H96Z','#c8685c',.25,.9)
for s in(-1,1):
    bi,ba=MI['bi'],MI['ba'];x=lambda v:100+s*v;MI['rot'] and weich(f'M{x(8)} 58.5C{x(12)} 57.5 {x(16)} 59 {x(15.5)} 62C{x(14)} 65.5 {x(9)} 66 {x(7.5)} 63Z','#f0605e',min(.6,.3*(MI['rot']-1)),1.3);weich(f'M{x(4)} 49C{x(8)} 45.500 {x(14)} 45.500 {x(17)} 49L{x(16)} 52C{x(12)} 48.500 {x(8)} 49 {x(4.500)} 53Z','#b04a78',.42,.8)
    if V=='zu' or(V=='frech' and s>0):
        h_=V=='frech';y0,y1,y2=(56,49.6,55) if h_ else(54.6,58.6,53.4);weich(f'M{x(4.5)} {y0-1}C{x(7)} {y1-4} {x(12)} {y1-4} {x(15.5)} {y2-1}C{x(12)} {y1} {x(7)} {y1} {x(4.5)} {y0}Z','#c05a78',.4,.9)
        pts=[(x(4.4),y0),(x(7.5),y1),(x(12),y1),(x(16.4),y2-.6)];k.drawPath(band(pts,lambda t:.14+.55*math.sin(math.pi*min(1,t*.8+.12))),pt('#24102e'))
        for i in range(13):
            t=.2+.8*i/12;bx,by=bz(pts,t);l=.8+1.5*t;k.drawPath(band([(bx,by),(bx+s*l*.45,by+(.1 if h_ else .7)*l),(bx+s*l*(.5+.3*t),by+(-.5 if h_ else .75-.55*t)*l)],lambda u:.19*(1-u)+.015,8),pt('#24102e'))
        linie(f'M{x(6)} {58.6 if h_ else 50.6}Q{x(10.5)} {60 if h_ else 48.4} {x(14.8)} {57.8 if h_ else 50}','#9a4060',.26,.8)
    else:
     d=f'M{x(4.6)} 54.600C{x(6)} {50.6+du} {x(9.500)} {49.1+du} {x(13)} {50.5+du}C{x(14.800)} {51.4+du*.8} {x(15.300)} {52.6+du*.5} {x(15.200)} {53.6+du*.2}C{x(14.200)} 56.800 {x(12)} 57.900 {x(9.300)} 57.800C{x(7)} 57.600 {x(5.300)} 56.600 {x(4.600)} 54.600Z';p=path(d);k.drawPath(p,pt('#fffafc'));k.save();k.clipPath(p,True);cx,cy=x(9.9),53.7+MI['gy']
     iris=skia.Rect.MakeLTRB(cx-3.55,cy-4.6,cx+3.55,cy+4.3);k.drawOval(iris,pt('#fff',sh=lg(cx,cy-4.4,cx,cy+4.2,'#0b1f4a','#1560a4','#2fb4e0','#a6fbf4')))
     k.save();q=skia.Path();q.addOval(iris);k.clipPath(q,True)
     for i in range(70):
         a=i*math.tau/70+random.uniform(-.03,.03);r0,r1=random.uniform(.38,.5),random.uniform(.7,.98);k.drawLine(cx+3.5*r0*math.cos(a),cy+4.4*r0*math.sin(a),cx+3.5*r1*math.cos(a),cy+4.4*r1*math.sin(a),pt('#c8ffff' if math.sin(a)>random.uniform(-.2,.7) else '#0a2a66',random.uniform(.18,.5),.1))
     k.drawOval(skia.Rect.MakeLTRB(cx-2.4,cy+.8,cx+2.4,cy+3.9),pt('#b8fff2',.5,bl=.6));k.drawOval(iris,pt('#081a40',.95,.75,.16));k.restore()
     for i in range(16):a=random.uniform(0,6.28);b=random.uniform(1.9,3.1);k.drawCircle(cx+b*math.cos(a),cy+b*1.2*math.sin(a),random.uniform(.05,.13),pt('#ffffff',.85))
     weich(f'M{cx-3} {cy+.5}C{cx-1} {cy+3} {cx+2} {cy+2} {cx+3} {cy-.5}L{cx+3} {cy+1.6}C{cx+1} {cy+4} {cx-2} {cy+4} {cx-3} {cy+2}Z','#c07aff',.35,.5)
     k.drawOval(skia.Rect.MakeLTRB(cx-1.45,cy-2.1,cx+1.45,cy+1.35),pt('#040c22'));k.drawOval(skia.Rect.MakeLTRB(cx-1.75,cy-2.4,cx+1.75,cy+1.65),pt('#7ae8ff',.35,.18))
     weich(f'M{x(3)} 47.500H{x(17)}V{52+du}C{x(13)} {51+du} {x(8)} {51.6+du} {x(4)} 56Z','#2c1a50',.5,.45)
     k.drawOval(skia.Rect.MakeLTRB(cx-2.6,cy-3,cx-.55,cy-.6),pt('#ffffff',0 if V=='leblos' else 1));V=='leblos' and k.drawOval(iris,pt('#8d94a4',.62));V=='leblos' or(k.drawCircle(cx+1.7,cy+1.9,.62 if V!='suess' else .95,pt('#ffffff',.95)),k.drawCircle(cx+.9,cy+2.9,.27,pt('#ffffff',.9)),stern(cx-1.6,cy+1.4,.42 if V!='suess' else .7,'#ffffff',.85));V=='traurig' and k.drawPath(path(f'M{x(5)} 56C{x(8)} 57.8 {x(12)} 57.8 {x(14.5)} 55.8'),pt('#e8fbff',.9,1,.2));k.restore()
     k.drawPath(path(f'M{x(4.300)} 55C{x(5.800)} {50.5+du} {x(9.500)} {48.3+du} {x(13.300)} {49.6+du}C{x(15)} {50.3+du*.8} {x(16.200)} {50.3+du*.6} {x(17.800)} {49+du*.6}C{x(17.300)} {51.3+du*.5} {x(16.500)} {52.2+du*.4} {x(15.300)} {53.7+du*.3}C{x(14.900)} {52.1+du*.6} {x(13.600)} {51.2+du} {x(12.300)} {50.8+du}C{x(9)} {50+du} {x(6.300)} {51.5+du} {x(4.300)} 55Z'),pt('#24102e'))
     for i in range(17):
         t=i/16;bx,by=bz([(x(5),53.2+du*.2),(x(7),49.3+du),(x(12),48+du),(x(15.8),50.6+du*.7)],t);a=-1.95+1.75*t;l=1+1.5*t;ex,ey=bx+s*l*math.cos(a),by+l*math.sin(a)*.75;k.drawPath(band([(bx,by+.3),(bx+s*l*.3*math.cos(a-.5),by+l*.45*math.sin(a-.4)),(ex,ey)],lambda u:.2*(1-u)+.015,8),pt('#24102e'))
     for i in range(8):
         t=i/7;bx,by=bz([(x(14.6),55.6),(x(12.5),58.2),(x(9),58.3),(x(7),57)],t);k.drawLine(bx,by,bx+s*(.5-.5*t),by+.85-.2*t,pt('#4a1c3c',.8,.13))
     linie(f'M{x(14.200)} 56.200Q{x(11.500)} 58.300 {x(7)} 57.400','#7a3448',.24,.9);linie(f'M{x(5.500)} 56.300Q{x(9)} 58.600 {x(13.500)} 56.900','#ffffff',.3,.55,.1);linie(f'M{x(5.800)} {49.9+du*.5}C{x(8)} {47.4+du*.5} {x(12)} {46.6+du*.5} {x(15.300)} {48.2+du*.5}','#9a4060',.28,.95)
    k.drawPath(path(f'M{x(4.200)} {45.5+bi}C{x(8)} {42.9+bi*.7} {x(12.500)} {41.5+ba*.5} {x(17.400)} {43.7+ba}C{x(12.500)} {43+ba*.5} {x(8.500)} {44.5+bi*.7} {x(4.600)} {47+bi}Z'),pt('#7e2850',.95))
    for i in range(20):t=i/19;bx,by=bz([(x(4.4),46.4+bi),(x(8.3),43.9+bi*.7),(x(12.5),42.4+ba*.5),(x(16.6),43.4+ba)],t);k.drawLine(bx,by+.35,bx+s*1.3,by-.65+.7*t,pt('#b04a78' if i%3==0 else '#661c40',.75,.14))
    for i in range(5):MI['rot'] and linie(f'M{x(8.5+i*1.25)} 62.800L{x(7.7+i*1.25)} 64.400','#d8604e',.2,.5)
if V=='traurig':
    form('M112.300 58.500C113.400 61.500 113.800 63.500 112.400 64.600C110.900 64.700 110.300 63.200 111 61.500Z',pt('#fff',.9,sh=lg(111,58,113,65,'#f4ffff','#8fdcf8')),(),(),ink='#4a9cc8',w=.2);k.drawCircle(111.700,63,.35,pt('#ffffff'))
linie('M101.600 58.500C102.400 61 102.700 62.700 101.700 63.900C101 64.700 99.700 64.800 98.800 64.400','#a85444',.3,.95);weich('M101.700 57C103.800 61 103.900 63.200 101.500 64.500C100.500 65 99 65 98.400 64.600Z','#c0604e',.35,.45);k.drawOval(skia.Rect.MakeLTRB(99.6,61.6,100.7,62.6),pt('#ffffff',.85,bl=.15));linie('M97.700 63.600Q97.300 62.700 98 62.100','#a85444',.2,.6)
def lippe(o,u,li,gl=.75,voll=None):
    k.drawPath(path(o),pt('#fff',sh=lg(100,68.5,100,73.6,'#b8405e','#dc6a82','#ee95a2')));k.drawPath(path(u),pt('#ffffff',gl,bl=.25));linie(li,'#5e1830',.32)
if V=='suess':
    lippe('M92.800 68.600C96 69.300 98.600 68.900 100 69.500C101.400 68.900 104 69 107.200 68.200C104.600 73 102 74 100 74C98 74 95 73 92.800 68.600Z','M97.400 71.900C99 71.600 101.500 71.600 103 71.900C102 73 98.500 73 97.400 71.900Z','M92 67.800C95 70.400 98.500 71 100 70.900C101.600 71 105 70.300 108 67.400');linie('M91.300 67.300Q91.200 68.300 91.900 68.900M108.700 66.900Q108.800 67.900 108.100 68.500','#b8604e',.25,.7)
elif V=='traurig':
    lippe('M95 71.300C97 69.700 98.700 68.900 100 69.500C101.300 68.900 103 69.600 105 71.100C103.400 73.300 101.600 73.700 100 73.700C98.300 73.700 96.500 73.300 95 71.300Z','M97.800 71.900C99 71.600 101.500 71.600 102.500 71.900C101.500 72.800 98.700 72.800 97.800 71.900Z','M94.300 72.200C96.300 70.700 98.600 70.400 100 70.600C101.500 70.400 103.700 70.600 105.800 72');linie('M98 75.300Q100 74.600 102 75.300','#b8604e',.3,.7,.1)
elif V=='frech':
    k.drawPath(path('M92.500 68C96 69.600 104 69.600 107.500 67.600C106 74 103 76 100 76C97 76 94 74 92.500 68Z'),pt('#4a0c1c'));k.save();k.clipPath(path('M92.500 68C96 69.600 104 69.600 107.500 67.600C106 74 103 76 100 76C97 76 94 74 92.500 68Z'),True);k.drawPath(path('M93 67H107.500L106.500 70.300C103 71.300 97 71.300 93.800 70.500Z'),pt('#ffffff'));k.restore()
    linie('M92.500 68C96 69.600 104 69.600 107.500 67.600C106 74 103 76 100 76C97 76 94 74 92.500 68Z','#c04a68',.75);linie('M91.900 67.500C96 69.300 104 69.300 108.100 67','#5e1830',.32)
    form('M98.500 73.200C100.500 72.300 103.600 72.300 105 73.200C105.800 75.600 105.400 78.600 103 79.200C100.300 79.500 98.700 77 98.500 73.200Z',pt('#fff',sh=lg(101,72,103,79,'#d8506c','#ff8c9c')),(),[('M101.700 73.500Q102.200 75.800 102.300 77.200','#b83c58',.8,.35),('M99.900 74.500Q100 76.500 101 77.700','#ffffff',.65,.45,.12)],ink='#8a2440',w=.3)
elif V=='leblos':lippe('M95.300 70.400C97 69.500 98.700 69 100 69.500C101.300 69 103 69.400 104.700 70.300C103 72.500 101.500 73 100 73C98.400 73 96.700 72.500 95.300 70.400Z','M98 71.500C99 71.300 101.500 71.300 102.400 71.500C101.500 72.300 98.700 72.300 98 71.500Z','M94.900 70.500C97 70.700 98.800 70.600 100 70.600C101.500 70.600 103.200 70.700 105.200 70.400',.35)
else:
    form('M94.600 70C96.800 69.200 98.600 68.500 100 69.200C101.400 68.500 103.200 69 105.600 69.600C103.600 72.800 101.600 73.500 100 73.500C98.200 73.500 96.300 72.600 94.600 70Z',pt('#fff',sh=lg(100,68.5,100,73.6,'#b8405e','#dc6a82','#ee95a2')),(),(),rand=False);weich('M97.600 71.500C99 71.200 101.500 71.200 102.800 71.500C102 72.500 98.500 72.500 97.600 71.500Z','#ffffff',.75,.25);linie('M94.200 69.800C97 70.500 98.800 70.400 100 70.300C101.500 70.400 103.200 70.200 106.200 69.200','#5e1830',.32);linie('M98.400 74.700Q100 75.200 101.800 74.700','#b8604e',.28,.6,.1)
ebene(0,1.7,1.5,.5)
# Haare vorn: Kappe aus vielen Strähnen, Pony, Seitenlängen
for s in(1,-1):
    x=lambda v:100+s*v;q=9*(s>0)
    for n,(a,w,g) in enumerate((([(x(13),20),(x(31),44),(x(22),84),(x(38),116),(x(29),158)],4.4,(.2,.28)),([(x(12),20),(x(27),42),(x(17),78),(x(32),108),(x(20),142),(x(29),170)],4.8,(.19,.27)),([(x(14),24),(x(24),44),(x(19),78),(x(27),106),(x(19),132)],2.6,(.26,.34)),([(x(15),30),(x(21),50),(x(15),74),(x(21),92),(x(17),104)],1.5,None))):strang(a,w,34 if w>4 else 16,.22,'#ee7ea6','#dc5a92','#7a48c8',g,seed=40+n+q)
kap=path('M78 52C72 22 86 7 101 7C117 7 128 22 122 52C121 42 118 33 113 28C105 23 95 23 88 28C82 34 79 42 78 52Z');k.drawPath(kap,pt('#fff',sh=lg(100,7,100,52,'#f6a0be','#e06494')));k.save();k.clipPath(kap,True)
for i in range(150):
    f=i/149*2-1+random.uniform(-.01,.01);q=[(100+f*3.5,7.5),(100+f*21,10),(100+f*26,28),(100+f*21,54)];h_=random.random();k.drawPath(band(q,lambda t:random.uniform(.1,.16)+.35*math.sin(math.pi*t)*h_*.6,14),pt('#ffd0e0' if h_>.8 else '#b23a7c' if h_<.4 else '#f28cb2',.42))
weich('M112 8C126 18 128 36 122 54L113 30Z','#6a2a86',.36,2);k.restore();k.drawPath(kap,pt('#7a2354',.9,.25))
for n,(a,w) in enumerate((([(96,9),(82,14),(76,34),(80,50),(75,64)],3.6),([(104,9),(118,14),(124,34),(120,50),(125,64)],3.6),([(97,9),(86,15),(80,32),(85,45),(81,55)],3.2),([(103,9),(114,15),(120,32),(115,45),(119,55)],3.2),([(98,9),(89,17),(85,32),(90,42),(87,50.5)],3),([(102,9),(111,17),(115,32),(110,42),(113,50.5)],3),([(99,9),(94,19),(90,31),(96,40),(93,47.5)],2.8),([(101,9),(107,19),(110,31),(104,40),(107,47)],2.8),([(100,9),(100,20),(98,32),(102,39),(99.5,46)],2.7))):strang(a,w,26,.5,'#f290b2','#ea74a0','#d2558e',(.27,.4),seed=70+n,sp0=.06)
for i in range(16):
    s=random.choice((-1,1));y=random.uniform(12,90);x=100+s*(18+y*.12+random.uniform(0,3));k.drawPath(band([(x,y),(x+s*random.uniform(2,7),y+12),(x+s*random.uniform(-2,6),y+random.uniform(20,34))],lambda t:.13*(1-t)+.02),pt('#d2558e',.8))
for q in(-1,1):
    pts=[(100+q*20.5,43),(100+q*26,70),(100+q*13,96),(100+q*22,124),(100+q*18,150)];N=27
    for i in range(N):
        t=i/N;X_,Y_=bz(pts,t);a,b=bz(pts,min(1,t+.03));an=math.degrees(math.atan2(b-Y_,a-X_))-90;w=2.7*(1-.45*t);k.save();k.translate(X_,Y_);k.rotate(an);d=1 if i%2 else -1;k.translate(d*w*.42,0);k.scale(1.12,1.5)
        p=path(f'M{-d*w*.75} {-w*.9}C{d*w*.5} {-w*1.1} {d*w*1.25} {w*.1} {d*w*.75} {w*1.25}C{-d*w*.1} {w*1.5} {-d*w*.9} {w*.5} {-d*w*.75} {-w*.9}Z');k.drawPath(p,pt('#fff',sh=lg(-d*w,-w,d*w,w,mix('#f7a6c4','#a878e0',t),mix('#c84a88','#5a34a4',t))));k.save();k.clipPath(p,True)
        for u in range(6):linie(f'M{-d*w*(.8-u*.22)} {-w}C{d*w*(.2+u*.16)} {-w*.6} {d*w*(.7+u*.1)} {w*.3} {d*w*(.3+u*.12)} {w*1.4}','#ffd6e4' if u in(1,2) else '#8e2f74',.13,.6)
        k.restore();k.drawPath(p,pt('#6a1c50',.95,.22));k.restore()
    X_,Y_=pts[-1]
    for u in range(7):locke([(X_,Y_-2),(X_+(u-3)*.9,Y_+6),(X_+(u-3)*.5+q,Y_+14)],.8,('#a45cc8','#6a3aac'),'#3a1a70',ink='#4a1a6c',lw=.15)
    for t in(.3,.62,.93):a,b=bz(pts,t);linie(f'M{a-2.6} {b}Q{a} {b+1.2} {a+2.6} {b}','#6a3c14',1.7);linie(f'M{a-2.6} {b}Q{a} {b+1.2} {a+2.6} {b}','#f4c450',1.15);stein(a,b+.5,.6)
    a,b=100+q*20.5,40;p=skia.Path();p.addPoly([skia.Point(a+(4.2 if u%2==0 else 1.8)*math.sin(u*math.pi/5),b-(4.2 if u%2==0 else 1.8)*math.cos(u*math.pi/5)) for u in range(10)],True);k.drawPath(p,pt('#fff',sh=lg(a-3,b-4,a+3,b+4,'#fff6c8','#f4c040','#c07a1c')));k.drawPath(p,pt('#6a3c14',1,.35));[k.drawLine(a,b,a+(4 if u%2==0 else 1.7)*math.sin(u*math.pi/5),b-(4 if u%2==0 else 1.7)*math.cos(u*math.pi/5),pt('#fff' if u%2 else '#a8641c',.7,.16)) for u in range(10)];stein(a,b,1)
ebene(0,.9,.7,.6)
# Diadem
gold('M81 33C88 27 94 26.500 100 30.500C106 26.500 112 27 119 33',1.2);k.drawPath(path('M100 18L103.500 27L100 34L96.500 27Z'),pt('#fff',sh=lg(96,18,104,34,'#f2ffff','#5fe4fa','#2a7fd0')));k.drawPath(path('M100 18L103.500 27L100 34L96.500 27Z'),pt('#1f4c90',1,.45))
for x_ in(-1,1):
    for v,y in((6.5,28.6),(12.5,29)):stein(100+x_*v,y,.75)
for x_,y in((100,35.6),):k.drawPath(path('M100 34.200C101.600 37 101.600 38.800 100 39C98.400 38.800 98.400 37 100 34.200Z'),pt('#7af4ff'));linie('M100 34.200C101.600 37 101.600 38.800 100 39C98.400 38.800 98.400 37 100 34.200Z','#1f4c90',.25)
for i in range(9):a=i*.7;stern(156+(14+3*(i%2))*math.cos(a),55+(17+3*(i%3))*math.sin(a),.35+.2*(i%3),'#e8ffff')
for i in [q for q in range(17) if q not in(6,7)]:linie(f'M154.900 {92+i*12}L157.100 {90.500+i*12}','#7a4a14',.35)
k.restore()
import numpy as np
from scipy.ndimage import gaussian_filter as gf,shift
from PIL import Image
D=os.environ['ORDNER']
if not SCH:np.save(D+'/maske.npy',sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[...,3]);sys.exit()
a=sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32)/255;al=np.load(D+'/maske.npy').astype(np.float32)/255;c=a[...,:3]
hart=(al>.5).astype(np.float32);li=np.clip(hart-gf(shift(hart,(9,-15),order=0),7),0,1);re_=np.clip(hart-gf(shift(hart,(6,15),order=0),7),0,1)
c=c+(1-c)*(li[...,None]*np.array([1,.72,.45])*.55)+(1-c)*(re_[...,None]*np.array([.45,.7,1.])*.35)
hell=np.clip(c.max(-1)-.86,0,1)*4*(c[...,2]>=c[...,0]-.05);gl=gf(c*(np.clip(hell,0,1)*al)[...,None],(14,14,0));c=1-(1-np.clip(c,0,1))*(1-gl*.32)
g=c.mean(-1,keepdims=True);c=np.clip(g+(c-g)*1.07,0,1);c=c*c*(3-2*c)*.22+c*.78
o=(np.dstack([c,al])*255).round().astype(np.uint8);A=Image.fromarray(o,'RGBA');A.save(f'{D}/{V}.png')
