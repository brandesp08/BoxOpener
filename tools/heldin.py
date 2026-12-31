"""Alle Heldinnen im Anime-Look: python3 tools/heldin.py ZIELORDNER [id ...]  (Astra: tools/anime.py)
Je Heldin: ID.webp, ID-arm.webp (Handzeichen, siehe armbild), ID-zu.webp, vier Gesichts-Auflagen, ID-nacht.webp, ID-gold.webp"""
import skia,math,random,sys,os,re
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf,shift,maximum_filter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from figur import F
import haar
K=6;W,Hh=200,292;P=skia.Path
def col(h,a=1.):
    if len(h)==4:h='#'+''.join(q*2 for q in h[1:])
    return skia.Color4f(int(h[1:3],16)/255,int(h[3:5],16)/255,int(h[5:7],16)/255,a)
def svgpath(d):
    import re
    t=re.findall(r'[MLCQZHV]|-?\d*\.?\d+(?:e-?\d+)?',d);p=skia.Path();i=0;c='M';x=y=0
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
def bz(p,t):
    q=list(p)
    while len(q)>1:q=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(q,q[1:])]
    return q[0]
def stern(x,y,q,c='#cfeaff',a=.95):
    k.drawCircle(x,y,q*1.6,pt(c,a*.25,bl=q*.6));k.drawPath(path(f'M{x:.2f} {y-2*q:.2f}L{x+.35*q:.2f} {y-.35*q:.2f}L{x+2*q:.2f} {y:.2f}L{x+.35*q:.2f} {y+.35*q:.2f}L{x:.2f} {y+2*q:.2f}L{x-.35*q:.2f} {y+.35*q:.2f}L{x-2*q:.2f} {y:.2f}L{x-.35*q:.2f} {y-.35*q:.2f}Z'),pt(c,a))
def weich(d,c,a,bl):k.drawPath(path(d),pt(c,a,bl=bl))
def linie(d,c,w,a=1.,bl=0):k.drawPath(path(d),pt(c,a,w=w,bl=bl))
def mix(a,b,t):return '#'+''.join(f'{int(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02x}' for i in(1,3,5))
def ranke(x,y,s,q,c,w=.35):
    linie(f'M{x} {y}C{x+s*3*q} {y-3*q} {x+s*7*q} {y-3*q} {x+s*7.5*q} {y+.2*q}C{x+s*7.7*q} {y+2.4*q} {x+s*5*q} {y+2.6*q} {x+s*5*q} {y+.8*q}',c,w);linie(f'M{x+s*2.4*q} {y-1.8*q}C{x+s*2*q} {y-4.6*q} {x+s*4.6*q} {y-5.6*q} {x+s*5.2*q} {y-4*q}',c,w);k.drawCircle(x+s*5.2*q,y+1*q,w*1.3,pt(c));k.drawCircle(x+s*5*q,y-3.8*q,w*1.2,pt(c))
def stein(x,y,r):
    k.drawCircle(x,y,r+1,pt('#6a3c14'));k.drawCircle(x,y,r+.6,pt('#f0b840'));k.drawCircle(x,y,r,pt('#fff',sh=rg(x+r*.2,y+r*.4,r*1.3,'#c9ffff','#35c8ec','#175a9c')));k.drawCircle(x-r*.35,y-r*.35,r*.28,pt('#fff'))
def form(d,fill,schatten=(),licht=(),ink=None,w=.5,rand=True):
    p=path(d) if isinstance(d,str) else d;k.drawPath(p,fill if isinstance(fill,skia.Paint) else pt(fill));k.save();k.clipPath(p,True)
    for s in schatten:q,c,a=s[:3];k.drawPath(path(q),pt(c,a,bl=s[3] if len(s)>3 else 0))
    for s in licht:q,c,a,lw=s[:4];k.drawPath(path(q),pt(c,a,w=lw,bl=s[4] if len(s)>4 else 0))
    k.restore()
    if rand:k.drawPath(p,pt(ink or C['INK'],1,w))
    return p
def drin(d):k.save();k.clipPath(path(d) if isinstance(d,str) else d,True)
def fl(f):return f if callable(f) else (lambda t:bz(f,t))
def band(f,br,n=28):
    f=fl(f);L,R=[],[]
    for i in range(n+1):
        t=i/n;x,y=f(t);a=f(max(0,t-.01));b=f(min(1,t+.01));dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy) or 1;w=br(t);L.append((x-dy/l*w,y+dx/l*w));R.append((x+dy/l*w,y-dx/l*w))
    p=P();p.addPoly([skia.Point(*q) for q in L+R[::-1]],True);return p
def welle(pts,amp,n,ph=0.,t0=.15):
    """Mittellinie mit Wellen"""
    def f(t):
        x,y=bz(pts,t);a=bz(pts,max(0,t-.01));b=bz(pts,min(1,t+.01));dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy) or 1;v=amp*math.sin(ph+t*n*math.tau)*min(1,max(0,(t-t0)/.25));return x-dy/l*v,y+dx/l*v
    return f
def strang(f,w,n,t0=.2,gl=None,seed=1,sp0=.55,cs=None,dunkel=0.):
    f=fl(f);H=C['H'];cs=cs or(H[1],H[2],H[3])
    if dunkel:cs=[mix(c,H[5],dunkel) for c in cs]
    haar.strang(k,f,lambda t:w*(sp0+(1-sp0)*min(1,t/t0) if t<t0 else ((1-t)/(1-t0))**.55),w,H,cs,gl,seed,.7 if dunkel else 1,dunkel)
def zopf(pts,N,w,schm=(.1,.95)):
    H=C['H'];f=fl(pts)
    for i in range(N):
        t=i/N;X_,Y_=f(t);a,b=f(min(1,t+.03));an=math.degrees(math.atan2(b-Y_,a-X_))-90;q=w*(1-.4*t);d=1 if i%2 else -1;k.save();k.translate(X_,Y_);k.rotate(an);k.translate(d*q*.42,0);k.scale(1.12,1.5)
        p=path(f'M{-d*q*.75} {-q*.9}C{d*q*.5} {-q*1.1} {d*q*1.25} {q*.1} {d*q*.75} {q*1.25}C{-d*q*.1} {q*1.5} {-d*q*.9} {q*.5} {-d*q*.75} {-q*.9}Z');k.drawPath(p,pt('#fff',sh=lg(-d*q,-q,d*q,q,H[0],H[2],H[4])));k.save();k.clipPath(p,True)
        for u in range(44):v=(u*.618%1)*10;linie(f'M{-d*q*(.9-v*.13)} {-q}C{d*q*(.1+v*.1)} {-q*.6} {d*q*(.6+v*.06)} {q*.3} {d*q*(.2+v*.07)} {q*1.4}',H[7] if 2.6<v<4.2 else H[(5,0,2,4)[u%4]],(.012+.012*(u%3))*w,.5)
        k.restore();k.drawPath(p,pt(H[6],.5,.14));k.restore()
    X_,Y_=f(1)
    for u in range(7):strang([(X_,Y_-2),(X_+(u-3)*w*.32,Y_+w*2),(X_+(u-3)*w*.2,Y_+w*4.4)],w*.32,6,.3,seed=u)
    for t in schm:a,b=f(t);metall(f'M{a-w*.9} {b}Q{a} {b+w*.4} {a+w*.9} {b}',w*.42);stein(a,b+w*.15,w*.24)
def metall(d,w=1.2,g=None):
    g=g or C['G'];k.drawPath(path(d),pt(g[0],1,w+.6));k.drawPath(path(d),pt(g[1],1,w));k.drawPath(path(d),pt(g[2],1,w*.3))
def stein(x,y,r,c=None):
    c=c or C['gem'];g=C['G'];k.drawCircle(x,y,r+1*min(1,r/1.4),pt(g[0]));k.drawCircle(x,y,r+.6*min(1,r/1.4),pt(g[1]));k.drawCircle(x,y,r,pt('#fff',sh=rg(x+r*.2,y+r*.4,r*1.3,mix(c,'#ffffff',.75),c,mix(c,'#0a0620',.55))));k.drawCircle(x-r*.35,y-r*.35,r*.28,pt('#fff'))
def stoff(d,c,seed=0,falten=(),glanz=1,muster=None,w=.5,verlauf=.3):
    """Kleidungsstück: Verlauf, weiche und harte Schatten, Muster, Kontur"""
    p=path(d) if isinstance(d,str) else d;b=p.getBounds();k.drawPath(p,pt('#fff',sh=lg(b.left(),b.top(),b.left()+b.width()*.3,b.bottom(),mix(c,'#ffffff',.26),c,mix(c,'#1a0a40',verlauf))));k.save();k.clipPath(p,True)
    if muster:muster()
    for q in falten:
        g,dd,a,bl=q;k.drawPath(path(g),pt(mix(c,'#ffffff',.6) if dd>0 else mix(c,'#0c0628',.72),a,bl=bl))
    r_=b.right();k.drawRect(skia.Rect.MakeLTRB(b.left(),b.top(),r_,b.bottom()),pt('#fff',.36,sh=lg(b.left()+b.width()*.55,0,r_,0,(mix(c,'#0c0628',.7),0.),mix(c,'#0c0628',.75))));k.restore();k.drawPath(p,pt(mix(c,'#0a0418',.72),1,w));return p
def blume(x,y,q,c,n=5,rot=0.):
    for i in range(n):
        a=rot+i*math.tau/n;k.save();k.translate(x,y);k.rotate(math.degrees(a));p=path(f'M0 0C{-q*.62} {-q*.35} {-q*.6} {-q*1.05} 0 {-q*1.02}C{q*.6} {-q*1.05} {q*.62} {-q*.35} 0 0Z');k.drawPath(p,pt('#fff',sh=lg(0,0,0,-q,mix(c,'#7a1a50',.35),c,mix(c,'#ffffff',.6))));k.drawPath(p,pt(mix(c,'#3a0a30',.65),.9,q*.045));linie(f'M0 {-q*.25}L0 {-q*.8}',mix(c,'#7a1a50',.45),q*.04,.7);k.restore()
    k.drawCircle(x,y,q*.24,pt('#d98a1c'));k.drawCircle(x-q*.05,y-q*.05,q*.17,pt('#ffd94a'))
def feder(x,y,x2,y2,w,c):
    m=((x+x2)/2+(y2-y)*.14,(y+y2)/2-(x2-x)*.14);f=[(x,y),m,(x2,y2)];p=band(f,lambda t:w*min(1,(t+.03)*2.6)*max(0,1-t**5)**.8);k.drawPath(p,pt('#fff',sh=lg(x,y,x2,y2,mix(c,'#1a0a40',.3),c,mix(c,'#ffffff',.5))));k.save();k.clipPath(p,True)
    for i in range(22):
        t=i/22;a,b=bz(f,t);dx,dy=x2-x,y2-y;l=math.hypot(dx,dy);dx/=l;dy/=l
        for s in(-1,1):k.drawLine(a,b,a+dx*w*1.3-s*dy*w*1.2,b+dy*w*1.3+s*dx*w*1.2,pt(mix(c,'#ffffff',.6) if i%2 else mix(c,'#1a0a40',.4),.5,.12))
    k.restore();k.drawPath(p,pt(mix(c,'#0a0418',.65),.95,.26));k.drawPath(band(f,lambda t:.2*(1-t)+.03),pt(mix(c,'#ffffff',.8)))
# ---------------------------------------------------------------- Hintergrundteile
def fluegel(typ,c):
    if typ=='engel':
        for lage in(1,0):
            for s in(-1,1):
                for i in range(13 if lage else 11):
                    a=math.radians((-78 if lage else -64)+i*(11.5 if lage else 12));l=([66,80,90,95,95,92,86,78,68,58,48,38,30] if lage else [44,54,60,62,61,57,51,44,37,30,24])[i];ox,oy=100+s*13,114;feder(ox,oy,ox+s*l*math.cos(a),oy+l*math.sin(a),7.4 if lage else 5.6,c if lage else mix(c,'#ffffff',.3))
    else:
        for s in(-1,1):
            x=lambda v:100+s*v;d=f'M{x(12)} 116C{x(24)} 84 {x(40)} 62 {x(58)} 50C{x(70)} 66 {x(88)} 84 {x(97)} 108C{x(88)} 108 {x(82)} 114 {x(80)} 124C{x(72)} 120 {x(64)} 126 {x(62)} 138C{x(54)} 132 {x(46)} 138 {x(44)} 150C{x(34)} 142 {x(22)} 140 {x(12)} 138Z'
            p=stoff(d,c,verlauf=.45);k.save();k.clipPath(p,True)
            for q in((80,124),(62,138),(44,150)):weich(f'M{x(58)} 50C{x(q[0]*.8+8)} 80 {x(q[0]-1)} 100 {x(q[0])} {q[1]}L{x(q[0]+9)} {q[1]-10}C{x(q[0]+6)} 96 {x(q[0]*.8+14)} 76 {x(58)} 50Z',mix(c,'#0c0418',.7),.55,1.2);weich(f'M{x(58)} 50C{x(q[0]*.8+3)} 84 {x(q[0]-7)} 104 {x(q[0]-6)} {q[1]-6}L{x(q[0]-2)} {q[1]}C{x(q[0]-3)} 104 {x(q[0]*.8+7)} 82 {x(58)} 50Z',mix(c,'#ff9a70',.5),.45,.8)
            z=random.Random(5)
            for _ in range(150):a,b=x(z.uniform(14,95)),z.uniform(54,148);linie(f'M{a} {b}Q{a+1.4*s} {b+1.4} {a+3*s} {b+z.uniform(-1,2.4)}',mix(c,'#0c0418',.6) if z.random()<.6 else mix(c,'#ffb090',.5),.18,.55)
            k.restore()
            for q in((97,108),(80,124),(62,138),(44,150)):f=[(x(58),50),(x(q[0]*.8+8),78),(x(q[0]),q[1])];k.drawPath(band(f,lambda t:1.5*(1-t)+.25),pt('#fff',sh=lg(x(58),50,x(q[0]),q[1],mix(c,'#ffffff',.35),mix(c,'#12061c',.3))));k.drawPath(band(f,lambda t:1.5*(1-t)+.25),pt(mix(c,'#0a0418',.75),1,.25))
            form(f'M{x(58)} 51L{x(54)} 38L{x(62)} 48Z','#e8d8b8',ink='#3a2418',w=.3)
def schweif(c,tip):
    f=[(120,184),(176,232),(204,170),(172,118)];strang(f,13,70,.45,seed=9,cs=(c,mix(c,'#ffffff',.12),c),sp0=.35)
    p=band(f,lambda t:13*(.35+.65*min(1,t/.45) if t<.45 else ((1-t)/.55)**.55),46);k.save();k.clipPath(p,True);z=random.Random(3)
    for i in range(60):x,y=bz(f,z.uniform(.7,.86));q=z.uniform(-10,10);k.drawPath(band([(x+q,y+q*.3),(174+q*.5,132),(172,117)],lambda t:.75*min(1,t*4)*(1-t)+.02),pt(mix(tip,'#ffffff',z.uniform(0,.4)),.8))
    k.restore()
def umhang(c,stern_=False):
    d='M73 100C52 130 44 200 34 320H166C156 200 148 130 127 100Z';fa=[]
    for s in(-1,1):
        x=lambda v:100+s*v
        for v,u in((30,42),(35,53),(41,62)):fa+=[(f'M{x(v-5)} 110C{x(v+4)} 160 {x(u-4)} 230 {x(u-5)} 320H{x(u+1)}C{x(u)} 230 {x(v+6)} 160 {x(v-4)} 110Z',-1,.5,.9),(f'M{x(v+1)} 130C{x(v+6)} 180 {x(u+1)} 240 {x(u+2)} 320H{x(u+4)}C{x(u+2)} 240 {x(v+8)} 180 {x(v+1)} 130Z',1,.5,.5)]
    def mu():
        for s in(-1,1):
            for j in range(10):X_,Y_=bz([(100+s*28,100),(100+s*46,131),(100+s*54,200),(100+s*62,310)],.2+j*.08);ranke(X_-s*2,Y_,-s,.7,C['G'][1],.28)
        if stern_:
            for _ in range(150):y=random.uniform(125,310);k.drawCircle(100+random.choice((-1,1))*random.uniform(26,34+(y-100)*.16),y,random.uniform(.08,.3),pt('#ffffff',random.uniform(.4,1)))
            for _ in range(24):y=random.uniform(150,300);stern(100+random.choice((-1,1))*random.uniform(34,40+(y-120)*.13),y,random.uniform(.3,.9),'#ffffff')
    stoff(d,c,0,fa,muster=mu,verlauf=.4)
    for s in(-1,1):x=lambda v:100+s*v;metall(f'M{x(27.500)} 101C{x(48)} 131 {x(55.500)} 200 {x(65)} 320',.8)
def haar_hinten():
    t=C['hair'];z=random.Random(C['n'])
    if t in('long','wave','curly'):
        L={'long':206,'wave':188,'curly':150}[t];N=19 if t!='curly' else 23
        for i in range(N):
            f=(-1,1)[i%2]*(1-(i//2)/((N+1)/2));w=6.4
            if t=='curly':q=[(100+f*18,26),(100+f*54,48),(100+f*50+z.uniform(-6,6),100),(100+f*56+z.uniform(-6,6),L+z.uniform(-16,8)-abs(f)*22)];g=welle(q,3.6,4.2,z.uniform(0,6),.05);w=5.6
            else:q=[(100+f*20,30),(100+f*42,66),(100+f*31+z.uniform(-4,4),126),(100+f*(50 if t=='wave' else 34)+z.uniform(-4,4),L*.84),(100+f*38+z.uniform(-6,6),L+z.uniform(-16,8)-abs(f)*14)];g=welle(q,2.6,2.6,z.uniform(0,1.5),.2) if t=='wave' else q
            strang(g,w,15,.2,seed=i,dunkel=.42)
    elif t=='bob':
        for i in range(15):f=(-1,1)[i%2]*(1-(i//2)/8);strang([(100+f*19,28),(100+f*36,48),(100+f*34,74),(100+f*22,95)],6,15,.2,seed=i,dunkel=.42)
    else:
        for i in range(11):f=(-1,1)[i%2]*(1-(i//2)/6);strang([(100+f*18,26),(100+f*30,46),(100+f*23,66),(100+f*6,80)],6,14,.2,seed=i,dunkel=.45)
        if t=='pony':
            for i in range(13):o=(i-6)*1.25;strang(welle([(112,12+abs(o)*.3),(146+o*1.4,2+o),(158+o*1.7,62),(140+o*1.6,108),(150+o*1.8,168+z.uniform(-14,10))],1.6,2,z.uniform(0,1)),5,18,.25,(.2,.3),seed=60+i,sp0=.3)
        if t=='bun':
            for i in range(9):a=i*.7;strang([(100+9*math.cos(a),7+7*math.sin(a)),(100+15*math.cos(a+.8),4+11*math.sin(a+.8)),(100+9*math.cos(a+1.7),5+8*math.sin(a+1.7)),(100+3*math.cos(a+2.4),5+3*math.sin(a+2.4))],4.6,12,.3,(.4,.6),seed=80+i,sp0=.3)
# ---------------------------------------------------------------- Körper
ARMO='C70 98.300 64 100.500 61 107C57 117 52 128 49.200 138';ARMI='76 119C71 125 64 134 60.500 143'
def sp(d,s):
    """Pfad an der Mitte spiegeln"""
    return d if s<0 else re.sub(r'(-?[\d.]+) (-?[\d.]+)',lambda m:f'{200-float(m[1]):.3f} {m[2]}',d)
def koerper():
    H,D,L,SL=C['HT'],C['HS'],C['HL'],C['SL']
    T='M93.500 70V86C93 92 84 95 74 98C67 100 65 106 67 114L75 121C76 131 78 137 80 142C82 150 82 157 80.500 164C78 174 71 186 68.500 200C66 220 70 262 75 320H98.500L100 228L101.500 320H125C130 262 134 220 131.500 200C129 186 122 174 119.500 164C118 157 118 150 120 142C122 137 124 131 125 121L133 114C135 106 133 100 126 98C116 95 107 92 106.500 86V70Z'
    form(T,pt('#fff',sh=lg(70,90,125,200,mix(H,L,.35),H,mix(H,D,.18))),[('M90 68H110V82C106 88 97 92 92 88Z',D,.75),('M92 74H109V87C105 93 97 93 92 86Z',C['SD'],.35,1.6),('M100 92C104 98 116 98 126 97L124 116H108Z',D,.24),('M121 120C116 140 112 152 114 164C117 176 126 190 126 206C127 240 122 280 120 320H140V110Z',D,.55,2.2),('M99 224C95 236 96 280 97 320H101C103 280 105 236 101 222Z',D,.5,1.6),('M104 224C103 250 104 290 105 320H100V222Z',D,.4,1),('M79 141C86 148 94 146 100 142C106 146 114 148 121 141V150C108 154 92 154 79 150Z',D,.5,2)],
     [('M100 150C99.600 160 99.600 170 100 178',D,.6,1.6,.9),('M91 152C89 162 89 172 92 182M109 152C111 162 111 172 108 182',D,.38,1.6,1.1),('M83 146C85 154 84 162 82 170',L,.75,2.2,1.2),('M82 264Q85 262 88 264M110 264Q113 262 116 264',L,.5,6,2.6),('M79 274C82 277.500 89 277.500 92 273.500M108 273.500C111 277.500 118 277.500 121 274',D,.4,1.3,1.2),('M74 200C72 222 75 262 79 316M108 204C107 230 108 270 110 316',L,.6,4,2),('M80 100C88 100 94 101.500 98 103.500M120 100C112 100 106 101.500 102 103.500',SL,.75,.4,.12),('M96.500 84C97 90 98 95 99.300 98.500M104.500 85C104 91 102.500 96 101.300 98.500',SL,.5,.28),('M78 104C86 102 93 104 97 107',L,.6,1.6,.8)])
    k.drawOval(skia.Rect.MakeLTRB(99.1,182.6,100.9,186.4),pt(SL,.85,bl=.25));linie('M99 182.500Q100 181.800 101 182.500',SL,.3,.9);linie('M101.400 183.500V186','#ffffff',.3,.35,.15)
    for s in(-1,1):
        a='M78 97.200'+ARMO+'L60.500 143L49.200 138Z';d=sp('M78 97.200'+ARMO+'L60.500 143C64 134 71 125 76 119L82 104Z',s);k.drawPath(path(d),pt('#fff',sh=lg(*((60,100,70,140) if s<0 else (128,100,152,140)),mix(H,L,.3) if s<0 else H,H,mix(H,D,.25))));drin(d)
        linie(sp('M71 103C63 113 57 126 53 139',s),L,2.4,.75,1);weich(sp('M78 112C70 122 64 133 60 144L66 146L80 124Z',s),D,.6,1.3)
        if s>0:weich(sp('M61 107C57 117 52 128 49 138L53 139C57 128 61 116 66 104Z',s),D,.35,1)
        k.restore();linie(sp('M75 97.700'+ARMO,s),C['INK'],.5);linie(sp('M'+ARMI,s),C['INK'],.5)
def unterarme():
    H,D,L=C['HT'],C['HS'],C['HL'];cu=C['cuff']
    for s,o,i in((-1,'M49.200 138C46.500 149 53 162 72 178','M60.500 143C60 151 66 162 78 170.500'),(1,'M150.800 138C153.500 147 157.500 157 160 168','M139.500 143C143 151 147 159 151.500 169')):
        if s<0 and OHNE:continue
        iu=i[1:].split('C');e=iu[0].split();c=[float(q) for q in iu[1].split()];rueck=f'L{c[4]} {c[5]}C{c[2]} {c[3]} {c[0]} {c[1]} {e[0]} {e[1]}Z';d=o+rueck;k.drawPath(path(d),pt('#fff',sh=lg(50,138,75,176,H,mix(H,D,.2)) if s<0 else lg(140,140,160,166,mix(H,D,.16),mix(H,D,.32))));drin(d)
        linie('M51 141C50.500 150 57 162 71 174' if s<0 else 'M143 142C146.500 150 150 160 153 168',L,1.7,.7,.7);weich('M60.500 143C60 151 66 162 78 170L74 176C62 166 55 154 57 143Z' if s<0 else 'M151 138C154 147 158 157 161 168L156.500 169C154 158 150 148 147 140Z',D,.5,1);k.restore();linie(o,C['INK'],.5);linie(i,C['INK'],.5)
        k.save();k.clipPath(path(sp('M46 128C46 134 46 142 47 148L62 152L62 140L70 126L56 118Z',s)),True);[k.drawCircle(100+s*(48-j*1.3),138.6+j*.7,1.5,pt(mix(H,D,.03 if s<0 else .14),.8,bl=1)) for j in range(6)];k.restore()
        if cu:
            f=[(54.8,140.5),(53.3,150),(60.5,163),(75,174)] if s<0 else [(145.2,140.5),(148.5,149),(152,158),(155.8,168.5)];g=lambda t:bz(f,.42+.46*t);cc=C['b'] if cu=='l' and C['top']=='armor' else '#7a4a2c';cc=C['leder'] if cu=='l' else C['G'][1];p=band(g,lambda t:5.9-1.5*t+.35*math.cos(t*math.tau),20);stoff(p,cc,verlauf=.35);k.save();k.clipPath(p,True)
            for j in range(7):a,b=g(.1+j*.135);a2,b2=g(.14+j*.135);l=math.hypot(a2-a,b2-b) or 1;nx,ny=-(b2-b)/l,(a2-a)/l;k.drawLine(a-nx*7,b-ny*7,a+nx*7,b+ny*7,pt(mix(cc,'#0a0418',.6) if j%2 else mix(cc,'#ffffff',.6),.7,.3))
            k.restore()
            for t in(.03,.97):a,b=g(t);a2,b2=g(min(1,t+.02)) if t<.5 else g(1);a1,b1=g(t-.02) if t>.5 else (a,b);l=math.hypot(a2-a1,b2-b1) or 1;nx,ny=-(b2-b1)/l,(a2-a1)/l;w=6-1.6*t;metall(f'M{a-nx*w:.2f} {b-ny*w:.2f}Q{a+(a2-a1)/l*1.2:.2f} {b+(b2-b1)/l*1.2:.2f} {a+nx*w:.2f} {b+ny*w:.2f}',1)
            a,b=g(.5);stein(a,b,1.5)
def huefthand(H,D,L,ink,na):
    form('M71 172C75 171.500 82 175 86 180C87 182 85 183 83 182C84 184 82 185 80 184C80 186 77 186 75 184C72 182 69.500 178 70 174Z',H,[('M74 180L86 184L78 188Z',D,.5)],[('M83 182L79 179M80 184L76 181',ink,.8,.32),('M73 174C76 173.500 80 175.500 83 178.500',L,.8,.8,.25)])
    for a,b in((82.6,182.2),(79.6,184),(76.2,184.4)):k.drawOval(skia.Rect.MakeLTRB(a-.9,b-.7,a+.7,b+.6),pt(na));k.drawCircle(a-.3,b-.2,.2,pt('#ffffff'))
def haende():
    H,D,L=C['HT'],C['HS'],C['HL'];ink=C['INK'];na=C.get('nail') or C['lip']
    if not OHNE:huefthand(H,D,L,ink,na)
    form('M151 167C154 165 160 166 161 169L160.500 180C160 183 152 183 151 180Z',H,[('M157.500 165H163V184H157Z',D,.45)],[('M151 171H160.500M151 174.500H160.500M151 178H160',ink,.8,.32),('M152 168.500C154 167 158 167 160 168.500',L,.8,.7,.25)]);[linie(f'M152.300 {y}Q156 {y-.9} 159.300 {y}',L,.5,.6,.2) for y in(172.6,176,179.4)];metall('M151 174.300H160.700',.5);stein(156,174.3,.7)
def gesicht_teile(C,V,MI,IR,BR,WG,FA,LI,LI0):
    du=MI['du'];HS=C['HS']
    for s in(-1,1):
        k.save();k.translate(100+s*10,54);k.rotate(-s*FA[1]);k.scale(FA[0],FA[2]);k.translate(-100-s*10,-54);bi,ba=MI['bi'],MI['ba'];x=lambda v:100+s*v;MI['rot'] and weich(f'M{x(8)} 58.5C{x(12)} 57.5 {x(16)} 59 {x(15.5)} 62C{x(14)} 65.5 {x(9)} 66 {x(7.5)} 63Z',WG,min(.6,.3*(MI['rot']-1)),1.3);weich(f'M{x(4)} 49C{x(8)} 45.500 {x(14)} 45.500 {x(17)} 49L{x(16)} 52C{x(12)} 48.500 {x(8)} 49 {x(4.500)} 53Z',C['sh'],.5,.8)
        if V=='zu' or(V=='frech' and s>0):
            h_=V=='frech';y0,y1,y2=(56,49.6,55) if h_ else(54.6,58.6,53.4);weich(f'M{x(4.5)} {y0-1}C{x(7)} {y1-4} {x(12)} {y1-4} {x(15.5)} {y2-1}C{x(12)} {y1} {x(7)} {y1} {x(4.5)} {y0}Z','#c05a78',.4,.9)
            pts=[(x(4.4),y0),(x(7.5),y1),(x(12),y1),(x(16.4),y2-.6)];k.drawPath(band(pts,lambda t:.14+.55*math.sin(math.pi*min(1,t*.8+.12))),pt('#24102e'))
            for i in range(13):
                t=.2+.8*i/12;bx,by=bz(pts,t);l=.8+1.5*t;k.drawPath(band([(bx,by),(bx+s*l*.45,by+(.1 if h_ else .7)*l),(bx+s*l*(.5+.3*t),by+(-.5 if h_ else .75-.55*t)*l)],lambda u:.19*(1-u)+.015,8),pt('#24102e'))
            linie(f'M{x(6)} {58.6 if h_ else 50.6}Q{x(10.5)} {60 if h_ else 48.4} {x(14.8)} {57.8 if h_ else 50}','#9a4060',.26,.8)
        else:
         d=f'M{x(4.6)} 54.600C{x(6)} {50.6+du} {x(9.500)} {49.1+du} {x(13)} {50.5+du}C{x(14.800)} {51.4+du*.8} {x(15.300)} {52.6+du*.5} {x(15.200)} {53.6+du*.2}C{x(14.200)} 56.800 {x(12)} 57.900 {x(9.300)} 57.800C{x(7)} 57.600 {x(5.300)} 56.600 {x(4.600)} 54.600Z';p=path(d);k.drawPath(p,pt('#fffafc'));k.save();k.clipPath(p,True);cx,cy=x(9.9),53.7+MI['gy']
         iris=skia.Rect.MakeLTRB(cx-3.55,cy-4.6,cx+3.55,cy+4.3);k.drawOval(iris,pt('#fff',sh=lg(cx,cy-4.4,cx,cy+4.2,*IR)))
         k.save();q=skia.Path();q.addOval(iris);k.clipPath(q,True)
         for i in range(70):
             a=i*math.tau/70+random.uniform(-.03,.03);r0,r1=random.uniform(.38,.5),random.uniform(.7,.98);k.drawLine(cx+3.5*r0*math.cos(a),cy+4.4*r0*math.sin(a),cx+3.5*r1*math.cos(a),cy+4.4*r1*math.sin(a),pt(IR[3] if math.sin(a)>random.uniform(-.2,.7) else IR[0],random.uniform(.18,.5),.1))
         k.drawOval(skia.Rect.MakeLTRB(cx-2.4,cy+.8,cx+2.4,cy+3.9),pt(IR[3],.5,bl=.6));k.drawOval(iris,pt(IR[0],.95,.75,.16));k.restore()
         for i in range(16):a=random.uniform(0,6.28);b=random.uniform(1.9,3.1);k.drawCircle(cx+b*math.cos(a),cy+b*1.2*math.sin(a),random.uniform(.05,.13),pt('#ffffff',.85))
         weich(f'M{cx-3} {cy+.5}C{cx-1} {cy+3} {cx+2} {cy+2} {cx+3} {cy-.5}L{cx+3} {cy+1.6}C{cx+1} {cy+4} {cx-2} {cy+4} {cx-3} {cy+2}Z',IR[4],.35,.5)
         k.drawOval(skia.Rect.MakeLTRB(cx-1.45,cy-2.1,cx+1.45,cy+1.35),pt('#040c22'));k.drawOval(skia.Rect.MakeLTRB(cx-1.75,cy-2.4,cx+1.75,cy+1.65),pt(IR[2],.35,.18))
         weich(f'M{x(3)} 47.500H{x(17)}V{52+du}C{x(13)} {51+du} {x(8)} {51.6+du} {x(4)} 56Z','#2c1a50',.5,.45)
         k.drawOval(skia.Rect.MakeLTRB(cx-2.6,cy-3,cx-.55,cy-.6),pt('#ffffff',0 if V=='leblos' else 1));V=='leblos' and k.drawOval(iris,pt('#8d94a4',.62));V=='leblos' or(k.drawCircle(cx+1.7,cy+1.9,.62 if V!='suess' else .95,pt('#ffffff',.95)),k.drawCircle(cx+.9,cy+2.9,.27,pt('#ffffff',.9)),stern(cx-1.6,cy+1.4,.42 if V!='suess' else .7,'#ffffff',.85));V=='traurig' and k.drawPath(path(f'M{x(5)} 56C{x(8)} 57.8 {x(12)} 57.8 {x(14.5)} 55.8'),pt('#e8fbff',.9,1,.2));k.restore()
         k.drawPath(path(f'M{x(4.300)} 55C{x(5.800)} {50.5+du} {x(9.500)} {48.3+du} {x(13.300)} {49.6+du}C{x(15)} {50.3+du*.8} {x(16.200)} {50.3+du*.6} {x(17.800)} {49+du*.6}C{x(17.300)} {51.3+du*.5} {x(16.500)} {52.2+du*.4} {x(15.300)} {53.7+du*.3}C{x(14.900)} {52.1+du*.6} {x(13.600)} {51.2+du} {x(12.300)} {50.8+du}C{x(9)} {50+du} {x(6.300)} {51.5+du} {x(4.300)} 55Z'),pt('#24102e'))
         for i in range(17):
             t=i/16;bx,by=bz([(x(5),53.2+du*.2),(x(7),49.3+du),(x(12),48+du),(x(15.8),50.6+du*.7)],t);a=-1.95+1.75*t;l=1+1.5*t;ex,ey=bx+s*l*math.cos(a),by+l*math.sin(a)*.75;k.drawPath(band([(bx,by+.3),(bx+s*l*.3*math.cos(a-.5),by+l*.45*math.sin(a-.4)),(ex,ey)],lambda u:.2*(1-u)+.015,8),pt('#24102e'))
         for i in range(8):
             t=i/7;bx,by=bz([(x(14.6),55.6),(x(12.5),58.2),(x(9),58.3),(x(7),57)],t);k.drawLine(bx,by,bx+s*(.5-.5*t),by+.85-.2*t,pt('#4a1c3c',.8,.13))
         linie(f'M{x(14.200)} 56.200Q{x(11.500)} 58.300 {x(7)} 57.400','#7a3448',.24,.9);linie(f'M{x(5.500)} 56.300Q{x(9)} 58.600 {x(13.500)} 56.900','#ffffff',.3,.55,.1);linie(f'M{x(5.800)} {49.9+du*.5}C{x(8)} {47.4+du*.5} {x(12)} {46.6+du*.5} {x(15.300)} {48.2+du*.5}','#9a4060',.28,.95)
        k.drawPath(path(f'M{x(4.200)} {45.5+bi}C{x(8)} {42.9+bi*.7} {x(12.500)} {41.5+ba*.5} {x(17.400)} {43.7+ba}C{x(12.500)} {43+ba*.5} {x(8.500)} {44.5+bi*.7} {x(4.600)} {47+bi}Z'),pt(BR[0],.95))
        for i in range(20):t=i/19;bx,by=bz([(x(4.4),46.4+bi),(x(8.3),43.9+bi*.7),(x(12.5),42.4+ba*.5),(x(16.6),43.4+ba)],t);k.drawLine(bx,by+.35,bx+s*1.3,by-.65+.7*t,pt(BR[1] if i%3==0 else BR[2],.75,.14))
        for i in range(5):MI['rot'] and linie(f'M{x(8.5+i*1.25)} 62.800L{x(7.7+i*1.25)} 64.400',WG,.2,.5)
        k.restore()
    if V=='traurig':
        form('M112.300 58.500C113.400 61.500 113.800 63.500 112.400 64.600C110.900 64.700 110.300 63.200 111 61.500Z',pt('#fff',.9,sh=lg(111,58,113,65,'#f4ffff','#8fdcf8')),(),(),ink='#4a9cc8',w=.2);k.drawCircle(111.700,63,.35,pt('#ffffff'))
    k.save();k.translate(100,70);k.scale(FA[3],1);k.translate(-100,-70)
    def lippe(o,u,li,gl=.75,voll=None):
        k.drawPath(path(o),pt('#fff',sh=lg(100,68.5,100,73.6,*LI)));k.drawPath(path(u),pt('#ffffff',gl,bl=.25));linie(li,LI0,.32)
    if V=='suess':
        lippe('M92.800 68.600C96 69.300 98.600 68.900 100 69.500C101.400 68.900 104 69 107.200 68.200C104.600 73 102 74 100 74C98 74 95 73 92.800 68.600Z','M97.400 71.900C99 71.600 101.500 71.600 103 71.900C102 73 98.500 73 97.400 71.900Z','M92 67.800C95 70.400 98.500 71 100 70.900C101.600 71 105 70.300 108 67.400');linie('M91.300 67.300Q91.200 68.300 91.900 68.900M108.700 66.900Q108.800 67.900 108.100 68.500',C['SL'],.25,.7)
    elif V=='traurig':
        lippe('M95 71.300C97 69.700 98.700 68.900 100 69.500C101.300 68.900 103 69.600 105 71.100C103.400 73.300 101.600 73.700 100 73.700C98.300 73.700 96.500 73.300 95 71.300Z','M97.800 71.900C99 71.600 101.500 71.600 102.500 71.900C101.500 72.800 98.700 72.800 97.800 71.900Z','M94.300 72.200C96.300 70.700 98.600 70.400 100 70.600C101.500 70.400 103.700 70.600 105.800 72');linie('M98 75.300Q100 74.600 102 75.300',C['SL'],.3,.7,.1)
    elif V=='frech':
        k.drawPath(path('M92.500 68C96 69.600 104 69.600 107.500 67.600C106 74 103 76 100 76C97 76 94 74 92.500 68Z'),pt('#4a0c1c'));k.save();k.clipPath(path('M92.500 68C96 69.600 104 69.600 107.500 67.600C106 74 103 76 100 76C97 76 94 74 92.500 68Z'),True);k.drawPath(path('M93 67H107.500L106.500 70.300C103 71.300 97 71.300 93.800 70.500Z'),pt('#ffffff'));k.restore()
        linie('M92.500 68C96 69.600 104 69.600 107.500 67.600C106 74 103 76 100 76C97 76 94 74 92.500 68Z','#c04a68',.75);linie('M91.900 67.500C96 69.300 104 69.300 108.100 67',LI0,.32)
        form('M98.500 73.200C100.500 72.300 103.600 72.300 105 73.200C105.800 75.600 105.400 78.600 103 79.200C100.300 79.500 98.700 77 98.500 73.200Z',pt('#fff',sh=lg(101,72,103,79,'#d8506c','#ff8c9c')),(),[('M101.700 73.500Q102.200 75.800 102.300 77.200','#b83c58',.8,.35),('M99.900 74.500Q100 76.500 101 77.700','#ffffff',.65,.45,.12)],ink='#8a2440',w=.3)
    elif V=='leblos':lippe('M95.300 70.400C97 69.500 98.700 69 100 69.500C101.300 69 103 69.400 104.700 70.300C103 72.500 101.500 73 100 73C98.400 73 96.700 72.500 95.300 70.400Z','M98 71.500C99 71.300 101.500 71.300 102.400 71.500C101.500 72.300 98.700 72.300 98 71.500Z','M94.900 70.500C97 70.700 98.800 70.600 100 70.600C101.500 70.600 103.200 70.700 105.200 70.400',.35)
    else:
        form('M94.600 70C96.800 69.200 98.600 68.500 100 69.200C101.400 68.500 103.200 69 105.600 69.600C103.600 72.800 101.600 73.500 100 73.500C98.200 73.500 96.300 72.600 94.600 70Z',pt('#fff',sh=lg(100,68.5,100,73.6,*LI)),(),(),rand=False);weich('M97.600 71.500C99 71.200 101.500 71.200 102.800 71.500C102 72.500 98.500 72.500 97.600 71.500Z','#ffffff',.75,.25);linie('M94.200 69.800C97 70.500 98.800 70.400 100 70.300C101.500 70.400 103.200 70.200 106.200 69.200',LI0,.32);linie('M98.400 74.700Q100 75.200 101.800 74.700',C['SL'],.28,.6,.1)
    k.restore()
    linie('M101.600 58.500C102.400 61 102.700 62.700 101.700 63.900C101 64.700 99.700 64.800 98.800 64.400',C['SL'],.3,.95);weich('M101.700 57C103.800 61 103.900 63.200 101.500 64.500C100.500 65 99 65 98.400 64.600Z',C['SL'],.35,.45);k.drawOval(skia.Rect.MakeLTRB(99.6,61.6,100.7,62.6),pt('#ffffff',.85,bl=.15));linie('M97.700 63.600Q97.300 62.700 98 62.100',C['SL'],.2,.6)
# ---------------------------------------------------------------- Kleidung
BU='M75 108C82 103 92 107 100 112C108 107 118 103 125 108C128.500 118 128 131 121.500 141Q100 147.500 78.500 141C72 131 71.500 118 75 108Z'
MIE='M75 108C82 103 92 107 100 112C108 107 118 103 125 108C128.500 118 127.500 131 121 141C117.500 150 118 160 122.500 175Q100 184 77.500 175C82 160 82.500 150 79 141C72.500 131 71.500 118 75 108Z'
BUF=[('M106 108C118 112 126 124 121 142H112C117 132 116 120 106 108Z',-1,.5,2.2),('M78 137C87 144 95 141 100 138C105 141 113 144 122 137V146H78Z',-1,.5,1.6),('M77 112C86 109 96 114 101 117C106 114 114 111 120 113C114 118 108 119 101 121C93 119 85 117 78 117Z',1,.5,2),('M99 114C98.500 124 98.500 132 99 140H101C101.500 132 101.500 124 101 114Z',-1,.35,.9)]
def fein(c,oben=1.5,y0=112,y1=142):
    """Stoffstruktur und Stickerei"""
    for i in range(12):
        for j in range(int((y1-y0)/4)+1):x,y=73+i*4.8+(j%2)*2.4,y0+j*4;linie(f'M{x} {y-1.3}Q{x+.3} {y-.3} {x+1.3} {y}Q{x+.3} {y+.3} {x} {y+1.3}Q{x-.3} {y+.3} {x-1.3} {y}Q{x-.3} {y-.3} {x} {y-1.3}Z',mix(c,'#ffffff',.5),.15,.5)
def blumen(c,x0,x1,y0,y1,n,q=2.6):
    z=random.Random(4)
    for i in range(n):x,y=z.uniform(x0,x1),z.uniform(y0,y1);blume(x,y,z.uniform(.6,1)*q,['#fff4e0','#ffd27a',mix(c,'#ffffff',.75)][i%3],5,z.uniform(0,6))
AUS='M75 108C82 103 92 107 100 112C108 107 118 103 125 108'
def oberteil():
    c=C['a'];t=C['top'];g=C['G'][1]
    if t=='hemd':
        for s in(-1,1):
            d=sp('M80 95C70 97 63 100 60 106C56 116 52.500 124 50 133C54 137 60 139 64 138.500C68 132 72 126 76 121L84 104Z',s);stoff(d,c,0,[(sp('M60 110C58 120 55 128 53 135L58 138C62 126 64 116 66 104Z',s),1 if s<0 else -1,.4,1),(sp('M74 104C70 114 66 126 63 139L78 122Z',s),-1,.5,1.2)],muster=lambda:karo(c));stoff(sp('M48.500 131.500C54 136 60 138 66 137.500L64.500 142.500C58 143 52 141 47.500 136.500Z',s),c,0,muster=lambda:karo(c,2))
        d='M84 92C80 96 76 98 73 101C72 118 74 132 79 142C81 152 79 164 75 176C82 178 88 177 92 173C94 166 98 158 99.300 153V122C96 112 91 102 88 92Z'
        for s in(-1,1):stoff(sp(d,s),c,0,[(sp('M80 140C86 146 94 146 100 142V152C92 154 84 152 79 148Z',s),-1,.5,1.6),(sp('M78 108C84 106 92 112 94 120C90 126 82 126 78 120Z',s),1,.4,2.4),(sp('M84 150C84 160 82 168 78 176H82C86 168 88 160 87 150Z',s),-1,.5,.8)],muster=lambda:karo(c))
        stoff('M97.600 122H102.400V152.500H97.600Z',c,0,muster=lambda:karo(c,2))
        for y in(125,132,139,146):k.drawCircle(100,y,1,pt('#5a3a20'));k.drawCircle(100,y-.1,.8,pt('#f4e4c4'));k.drawCircle(99.8,y,.14,pt('#5a3a20'));k.drawCircle(100.3,y,.14,pt('#5a3a20'))
        for s in(-1,1):stoff(sp('M88 88.500C84 91 80 94 77 98L85 110C89 108 92 106 95 105.500C92 100 89 95 88 88.500Z',s),c,0,muster=lambda:karo(c,3));linie(sp('M78.500 98L85.500 108.500C89 106.500 91 105 93.500 104.500',s),'#ffe6c0',.2,.7)
        return
    if t in('halter','tie'):
        for s in(-1,1):f=sp('M83 106C86 99 90 93 93.500 87L95.500 88C93 95 90 101 88 107Z',s) if t=='halter' else sp('M81 106C81.500 101 82.500 98 84 95.500L85.800 96C84.600 99 84 102 83.600 106Z',s);stoff(f,c,w=.4)
    if t=='corset':
        p=stoff(MIE,c,0,BUF+[('M80 150C84 160 84 170 80 180H88C90 168 89 156 86 146Z',1,.35,1.6),('M116 146C114 158 114 170 120 180H128V140Z',-1,.55,2)],muster=lambda:fein(c,1,112,176));k.save();k.clipPath(p,True)
        for s in(-1,1):
            x=lambda v:100+s*v
            for q in(11,17):linie(f'M{x(q)} 143C{x(q-1.500)} 156 {x(q-.5)} 168 {x(q+2)} 180',mix(c,'#0a0418',.6),.5);linie(f'M{x(q+.6)} 143C{x(q-.9)} 156 {x(q+.1)} 168 {x(q+2.6)} 180',mix(c,'#ffffff',.55),.22)
            for j in range(3):ranke(x(4.6),154+j*8,s,.72,g,.28)
        for j in range(13):y=119+j*4.4;linie(f'M96.800 {y}L103.200 {y+4.4}M103.200 {y}L96.800 {y+4.4}',mix(C['gem'],'#ffffff',.45),.42);[k.drawCircle(q,y,.5,pt(g)) for q in(96.800,103.200)]
        k.restore();metall(AUS,1.3);metall('M77.500 175Q100 184 122.500 175',1.1);spitze(AUS,c);stein(100,113.5,2.3);return
    if t=='armor':
        m=C['m'];p=stoff(BU,m,0,[('M106 108C118 112 127 124 121 142H110C118 132 117 120 106 108Z',-1,.75,1.4),('M78 135C87 143 95 140 100 137C105 140 113 143 122 135V146H78Z',-1,.65,.8),('M79 113C84 109 93 113 95 119C94 122 88 118 80 121Z',1,.95,.9),('M106 115C110 111 116 112 118 117C114 116 110 117 107 121Z',1,.8,.8),('M80 128C82 133 86 137 91 138C86 139 81 137 79 131Z',1,.6,.6)],verlauf=.5);k.save();k.clipPath(p,True)
        for s in(-1,1):
            x=lambda v:100+s*v;[ranke(x(5+j*5.6),129-j*1.8,s,.8,g,.3) for j in range(3)];linie(f'M{x(4)} 119C{x(10)} 114 {x(18)} 112.500 {x(24)} 113',mix(m,'#0a0418',.55),.35);[k.drawCircle(x(5+i*3.3),142.8-i*.75,.5,pt(mix(m,'#ffffff',.7))) for i in range(6)]
        k.restore();metall(AUS,1.6);metall('M78.500 141Q100 147.500 121.500 141',1.5);metall('M100 112V144',.7);p=path('M100 119L104 127L100 137L96 127Z');k.drawPath(p,pt(C['G'][0]));k.drawPath(path('M100 120.200L103.200 127L100 135.500L96.800 127Z'),pt('#fff',sh=lg(97,119,103,136,mix(C['gem'],'#ffffff',.8),C['gem'],mix(C['gem'],'#0a0620',.5))));stein(100,112.5,1.8);return
    def mu():
        fein(c)
        if t=='tie':blumen(c,76,124,110,142,15,3)
    stoff(BU,c,0,BUF,muster=mu)
    if t=='wrap':
        d='M77 139C88 141 104 128 113 110C115 103 116 99 117 95.500L126 98C126 108 122 118 116 127C108 138 94 146 80 143Z';stoff(d,mix(c,'#ffffff',.08),0,[(f'M{78+i*.3} {140+i*1.1}C{90+i} {142+i*.6} {106+i*1.6} {128+i*1.4} {114+i*2} {108+i}L{118+i*1.6} {97}L{119+i*1.6} 97L{115.500+i*2} {109+i}C{107+i*1.6} {130+i*1.4} {91+i} {143.500+i*.6} {78+i*.3} {141+i*1.1}Z',(-1,1)[i%2],.6,.25) for i in range(5)]);linie('M78 139.500C88 141 104 128 113 110C115 103 116 99 117.500 96',g,.5);stein(121.5,98.5,2)
    metall('M78.500 141Q100 147.500 121.500 141',.9);linie(AUS,mix(c,'#0a0418',.6),1.5);linie(AUS,mix(c,'#ffffff',.45),.9);spitze(AUS,c)
    if t=='tie':
        for s in(-1,1):stoff(f'M100 143C{100+s*5} 137 {100+s*13} 137 {100+s*12} 143C{100+s*12} 148 {100+s*5} 147 100 143Z',c,0,[(f'M100 143L{100+s*9} 139.500L{100+s*9} 142Z',-1,.5,.4)],w=.4);stoff(f'M100 144C{100+s*2} 150 {100+s*3} 155 {100+s*7} 160L{100+s*2} 159C{100+s*.5} 154 100 149 100 144Z',c,w=.4)
        stoff('M97.500 140.500H102.500V146.500H97.500Z',c,w=.4)
    else:
        for i in range(9):x=82+i*4.5;y=142.5+3.2*(1-((x-100)/20)**2);l=4+2.4*(1-abs(x-100)/20);linie(f'M{x} {y}V{y+l}',g,.3);stein(x,y+l+.6,.55)
        stein(100,113,1.9)
def spitze(d,c):
    p=path(d);m=skia.PathMeasure(p,False);L=m.getLength()
    for i in range(int(L/2)):
        pos,_=m.getPosTan(i*2+1);k.drawCircle(pos.x(),pos.y()+1.5,.8,pt(mix(c,'#ffffff',.8)));k.drawCircle(pos.x(),pos.y()+1.5,.8,pt(mix(c,'#0a0418',.5),.8,.13));k.drawCircle(pos.x(),pos.y()+1.6,.25,pt(mix(c,'#0a0418',.4)))
def karo(c,v=0):
    for i in range(-2,22):
        x=60+i*7+v;k.drawRect(skia.Rect.MakeLTRB(x,80,x+3.4,190),pt(mix(c,'#0a0418',.6),.42));k.drawRect(skia.Rect.MakeLTRB(x+5,80,x+5.4,190),pt('#ffe6b0',.5));y=82+i*7-v;k.drawRect(skia.Rect.MakeLTRB(40,y,160,y+3.4),pt(mix(c,'#0a0418',.6),.42));k.drawRect(skia.Rect.MakeLTRB(40,y+5,160,y+5.4),pt('#ffe6b0',.5))
def guertel(leder=False):
    if leder:stoff('M76.500 171.500Q100 180 123.500 171.500L125 177.500Q100 186.500 75 177.500Z',C['leder'],w=.45);[stein(80+i*4.45,175.8+4.2*(1-((80+i*4.45-100)/22)**2),.6) for i in range(10) if abs(i-4.5)>1];k.drawRect(skia.Rect.MakeLTRB(94,175,106,184.6),pt(C['G'][0]));k.drawRect(skia.Rect.MakeLTRB(94.6,175.6,105.4,184),pt(C['G'][1]));k.drawRect(skia.Rect.MakeLTRB(95.6,176.6,104.4,183),pt(C['G'][0]));stein(100,179.8,2.4)
    else:
        metall('M76.500 174.500Q100 183.500 123.500 174.500',1.9)
        for a,b,t in((78,97,184),(103,122,184),(83,98,188),(102,117,188)):metall(f'M{a} {176+(3 if 85<(a+b)/2<115 else 1)}Q{(a+b)/2} {t+3} {b} {176+(3 if 85<(a+b)/2<115 else 1)}',.35);stein((a+b)/2,(177+t+3)/2+1.2,.75)
        stein(100,179.3,2.6)
def unterteil():
    c=C['b'];t=C['bot'];g=C['G'][1];z=random.Random(C['n']+3)
    if t=='shorts':
        d='M77 173C72 186 68 196 67 208L69 233Q84 239 98.500 232L100 221L101.500 232Q116 239 131 233L133 208C132 196 128 186 123 173Q100 182 77 173Z';f=[('M118 180C126 196 126 218 124 238H136V180Z',-1,.5,2.4),('M97 184C98 200 96 214 88 224L100 222L112 224C104 214 102 200 103 184Z',-1,.45,1.6),('M72 204C78 212 84 224 84 236H90C90 222 82 208 72 200Z',1,.35,1.4),('M106 208C110 216 112 226 112 236H117C117 224 112 212 107 204Z',1,.35,1.2)]
        def mu():
            for i in range(90):y=172+i*.75;linie(f'M64 {y}L136 {y+3}',mix(c,'#ffffff' if i%2 else '#0a0418',.4),.12,.35)
            for _ in range(16):x,y=z.uniform(70,130),z.uniform(186,232);linie(f'M{x} {y}q'.replace('q','Q')+f'{x+4} {y-1.5} {x+9} {y+z.uniform(-1,1.500)}',mix(c,'#0a0418',.55),.5,.4,.3)
        stoff(d,c,0,f,muster=mu)
        for s in(-1,1):x=lambda v:100+s*v;linie(f'M{x(9)} 180C{x(12)} 190 {x(20)} 195 {x(30)} 195',mix(c,'#0a0418',.6),.45);linie(f'M{x(10)} 180C{x(13)} 189 {x(21)} 193.500 {x(30)} 193.500',C['naht'],.25,.9);linie(f'M{x(2.500)} 229.500Q{x(17)} 236 {x(31.300)} 230.500',C['naht'],.28,.9);k.drawCircle(x(26),194,.6,pt(g))
        linie('M100 184V221',mix(c,'#0a0418',.6),.45);linie('M101 184V214Q100.500 218 100 219',C['naht'],.22,.8);guertel(True)
    elif t in('skirt','plates'):
        c2=c if t=='skirt' else mix(c,'#0a0418',.15);d='M77 173C71 190 61 214 55 237Q100 253 145 237C139 214 129 190 123 173Q100 182 77 173Z';f=[]
        for i in range(12):a=78+i*4;b=57+i*7.6;f+=[(f'M{a} 176L{b} 250H{b+3.6}L{a+1.4} 176Z',-1,.6,.4),(f'M{a+1.8} 176L{b+4.2} 250H{b+5.6}L{a+2.4} 176Z',1,.45,.35)]
        def mu():
            for y in(228,231.500):linie(f'M50 {y}Q100 {y+15} 150 {y}',g,.5)
            for i in range(12):x=60+i*7.3;stern(x,223+7.500*(1-((x-100)/45)**2),.5,mix(c,'#ffffff',.8))
        stoff(d,c2,0,f,muster=mu)
        if t=='plates':
            m=C['m']
            for i,(a,w0,b,w1,l) in enumerate(((82,8,68,12,232),(118,8,132,12,232),(91,8,84,12.500,238),(109,8,116,12.500,238),(100,9,100,13,241))):
                d=f'M{a-w0/1.4} 176L{a+w0/1.4} 176L{b+w1/1.3} {l-7}L{b} {l}L{b-w1/1.3} {l-7}Z';stoff(d,m,0,[(f'M{a-w0/1.6} 178L{a} 178L{b-w1/4} {l-6}L{b-w1/1.5} {l-10}Z',1,.55,1.2),(f'M{a+w0/3} 176L{a+w0} 176L{b+w1} {l}L{b+w1/3} {l}Z',-1,.5,1)],verlauf=.45)
                for q in(.36,.66):y=176+(l-7-176)*q;xm=a+(b-a)*q;wm=(w0/1.4)*(1-q)+(w1/1.3)*q;linie(f'M{xm-wm} {y}Q{xm} {y+3} {xm+wm} {y}',mix(m,'#0a0418',.7),.6);linie(f'M{xm-wm} {y+.7}Q{xm} {y+3.7} {xm+wm} {y+.7}',mix(m,'#ffffff',.75),.35)
                metall(f'M{b-w1/1.3} {l-7}L{b} {l}L{b+w1/1.3} {l-7}',.8);ranke(b,l-13,1,.55,g,.25);ranke(b,l-13,-1,.55,g,.25);stein(b,l-6,.9)
        guertel(t=='plates' or C['cuff']=='l')
    else:
        lang='M77 173C68 192 58 246 50 320H{}C{} 286 {} 250 {} 214C124 200 126 186 123 173Q100 182 77 173Z' if t=='gown' else ''
        if t=='gown':d='M77 173C68 192 56 250 48 320H108C110 290 113 262 115.500 236C119 262 124 292 127 320H152C146 256 132 192 123 173Q100 182 77 173Z'
        else:d='M77 173C70 188 66 204 64.500 220C80 240 98 270 106 320H142C140 262 132 200 123 173Q100 182 77 173Z'
        f=[]
        for i in range(17):a=79+i*2.7;b=100+(a-100)*2.25+z.uniform(-3,3);q=z.uniform(1.500,3.6);f+=[(f'M{a} 178C{a+(b-a)*.3} 215 {a+(b-a)*.7} 262 {b} 320H{b+q*1.6}C{a+(b-a)*.7+q} 262 {a+(b-a)*.3+q*.5} 215 {a+.5} 178Z',(-1,1,-1)[i%3],z.uniform(.35,.6),.5)]
        def mu():
            if t=='sarong':blumen(c,66,136,196,300,26,5)
            else:
                for i in range(18):x=52+i*5.6;y=280+7*(1-((x-100)/50)**2);ranke(x,y,1 if i%2 else -1,.6,g,.3);stern(x,y-6,.45,mix(c,'#ffffff',.8))
                for _ in range(46):stern(z.uniform(62,140),z.uniform(200,300),z.uniform(.15,.45),mix(c,'#ffffff',.85),.8)
        stoff(d,c,0,f,muster=mu,verlauf=.4)
        if t=='gown':metall('M108 318C110 290 113 262 115.500 236C119 262 124 292 127 318',.8);stein(115.5,234,1.4)
        else:
            metall('M64.500 220C80 240 98 270 106 320',.7);stoff('M77 173C76 182 72 192 66 204C78 204 92 194 102 180Z',C['a'],0,[('M80 178C80 188 76 196 70 202L74 203C82 196 86 188 86 180Z',-1,.5,.7),('M88 180C88 188 84 194 78 200L82 199C90 193 94 187 95 181Z',1,.5,.6)])
        guertel()
def schulterschutz():
    m=C['m']
    for s in(-1,1):
        x=lambda v:100+s*v
        for j in(2,1,0):stoff(f'M{x(20)} {97+j*5}C{x(26)} {91+j*5} {x(37)} {93+j*5} {x(41+j*.8)} {104+j*5.6}C{x(35)} {109+j*5} {x(27)} {109+j*5} {x(21)} {105+j*4}Z',m,0,[(f'M{x(24)} {97+j*5}Q{x(31)} {93.5+j*5} {x(37)} {100+j*5}Q{x(31)} {97+j*5} {x(24)} {100+j*5}Z',1,.95,.6)],verlauf=.5);metall(f'M{x(21.5)} {105+j*4}C{x(27)} {108.5+j*5} {x(35)} {108.5+j*5} {x(40.5+j*.8)} {103.8+j*5.6}',.45)
        ranke(x(31),101,s,.7,C['G'][1],.28);stein(x(28),100,1.8)
# ---------------------------------------------------------------- Requisiten
HOLZ=('#c98a4c','#8a5428','#4a2812')
def stab(y0=60,y1=320,c=None,w=1.5):
    c=c or HOLZ;p=path(f'M{156-w} {y0}H{156+w}V{y1}H{156-w}Z');k.drawPath(p,pt('#fff',sh=lg(156-w,0,156+w,0,*c)));z=random.Random(1)
    for i in range(int((y1-y0)/7)):y=y0+i*7+z.uniform(0,3);linie(f'M{156-w*.6} {y}Q{156+w*.2} {y+3} {156+w*.5} {y+6}',c[2],.16,.6)
    k.drawPath(p,pt(mix(c[2],'#000000',.4),1,.4))
def klinge(y0,y1,b):
    p=path(f'M{156-b} {y1}V{y0+b*3.4}L156 {y0}L{156+b} {y0+b*3.4}V{y1}Z');k.drawPath(p,pt('#fff',sh=lg(156-b,0,156+b,0,'#ffffff','#c2ccdc','#76849c')));k.drawPath(path(f'M156 {y0}L{156+b} {y0+b*3.4}V{y1}H156Z'),pt('#4a5878',.4));k.drawPath(path(f'M{156-b*.3} {y1}V{y0+b*4}L156 {y0+b*3}L{156+b*.3} {y0+b*4}V{y1}Z'),pt('#5a6888',.55));linie(f'M{156-b*.7} {y1-3}V{y0+b*4}','#ffffff',.35,.9)
    for i in range(int((y1-y0-b*8)/7)):ranke(156,y1-6-i*7,(-1,1)[i%2],b*.16,mix(C['gem'],'#ffffff',.4),.2)
    k.drawPath(p,pt('#2a3048',1,.45))
def griff(y):
    metall(f'M147 {y-1.5}Q151 {y+1.5} 156 {y+.5}Q161 {y+1.5} 165 {y-1.5}',2);stein(156,y,1.8);stab(y+2,y+24,(mix(C['leder'],'#ffffff',.2),C['leder'],mix(C['leder'],'#000000',.5)),1.7);[linie(f'M154.300 {y+4+i*3}L157.700 {y+2.500+i*3}',C['G'][1],.4) for i in range(7)];stein(156,y+26,2.2)
def glut(x,y,r,c,a=.7):k.drawCircle(x,y,r,pt('#fff',sh=rg(x,y,r,(c,a),(c,0.))))
def requisit():
    t=C['prop'];g=C['gem'];z=random.Random(2);o=C.get('orb') or g
    if t=='staff':
        stab(66,320,('#ffe9a8',C['G'][1],C['G'][0]) if C.get('gold',1) else ('#ffffff','#c2cce4','#5a6484'),1.2);glut(156,56,25,o);metall('M156 74C141 70 140 46 151 38',1.4);metall('M156 74C171 70 172 46 161 38',1.4)
        k.drawCircle(156,55.5,9.6,pt('#fff',sh=rg(153,52,12,'#ffffff',mix(o,'#ffffff',.4),o,mix(o,'#0a0630',.55))));drin(path('M146.4 55.5C146.4 42.7 165.6 42.7 165.6 55.5C165.6 68.3 146.4 68.3 146.4 55.5Z'))
        for i in range(9):a=i*.9;linie(f'M{156+8*math.cos(a)} {55.5+8*math.sin(a)}C{156+6*math.cos(a+1)} {55.5+6*math.sin(a+1)} {156+4*math.cos(a+2)} {55.5+4*math.sin(a+2)} 156 55.5','#ffffff',.35,.45,.3)
        k.restore();k.drawCircle(156,55.5,9.6,pt(mix(o,'#0a0630',.7),1,.4));weich('M150 49Q153 46.500 156 47Q152 49.500 150.500 53Z','#ffffff',.9,.4)
        for i in range(4):stein(156,78+i*3.2,.9-.1*i)
        for i in range(9):a=i*.7;stern(156+(15+3*(i%2))*math.cos(a),55+(17+3*(i%3))*math.sin(a),.35+.2*(i%3),'#ffffff')
    elif t=='trident':
        stab(60,320,('#ffe9a8',C['G'][1],C['G'][0]),1.4);metall('M143 48C142 66 148 74 156 74C164 74 170 66 169 48',2)
        for x,y in((143,38),(156,26),(169,38)):p=path(f'M{x} {y}L{x+3.4} {y+12}L{x+1.1} {y+10.500}V{y+(36 if x==156 else 13)}H{x-1.1}V{y+10.500}L{x-3.4} {y+12}Z');k.drawPath(p,pt('#fff',sh=lg(x-3,y,x+3,y+12,'#fff6d0',C['G'][1],C['G'][0])));k.drawPath(p,pt(mix(C['G'][0],'#000000',.3),1,.35))
        stein(156,72,2.6);[metall(f'M153.500 {82+i*3}H158.500',.8) for i in range(3)];[linie(f'M154.700 {96+i*9}Q156 {99+i*9} 157.300 {101+i*9}',C['G'][0],.3) for i in range(24)]
    elif t=='torch':
        stab(118,212,None,2.2);[linie(f'M153.800 {188+i*3}L158.200 {186.500+i*3}',C['G'][1],.6) for i in range(7)];stein(156,213,2.2);glut(156,96,34,'#ff8a2a',.8)
        for d,c1 in(('M156 122C142 118 140 104 148 94C147 100 150 102 151 100C150 88 156 82 158 70C162 80 170 88 169 100C171 98 171.500 95 171 92C176 104 171 119 156 122Z',('#ff4a1a','#ff8a1e','#ffc93a')),('M156 121C147 118 146 108 151 101C152 105 154 105 155 102C155 94 158 90 159 84C162 92 167 98 166 106C166 114 163 119 156 121Z',('#ff9a1e','#ffd23a','#fff2a0')),('M156 120C151 118 151 111 154 107C156 109 157 106 158 101C162 107 162 116 156 120Z',('#ffe46a','#fff8c8','#ffffff'))):k.drawPath(path(d),pt('#fff',sh=lg(156,70,156,122,*c1)))
        stoff('M147 118H165L161.500 129H150.500Z',C['G'][1],w=.4);metall('M146.500 118H165.500',1.2);[k.drawCircle(z.uniform(142,172),z.uniform(58,92),z.uniform(.25,.8),pt('#ffd23a')) for _ in range(16)]
    elif t=='sword':klinge(50,164,3.7);griff(163.500)
    elif t=='dagger':klinge(112,164,3.2);griff(163.500);glut(156,132,16,g,.3)
    elif t=='hammer':
        stab(66,320,None,2);p=stoff('M134 58L138 54H174L178 58V86L174 90H138L134 86Z','#a4afc4',0,[('M136 56H176L172 62H140Z',1,.9,.3),('M136 88H176L172 81H140Z',-1,.6,.3),('M140 64L156 61L152 78L142 80Z',1,.35,2.5)],verlauf=.5);k.save();k.clipPath(p,True);[linie(f'M{z.uniform(135,176)} {z.uniform(56,88)}L{z.uniform(135,176)} {z.uniform(56,88)}','#5a6680',.16,.4) for _ in range(26)];k.restore()
        for x in(143.5,168.5):metall(f'M{x} 54.500V89.500',1.8)
        [ranke(156,72,s,.95,C['G'][1],.42) for s in(-1,1)];stein(156,72,3.2);stein(156,92,1.5)
    elif t=='axt':
        stab(54,320,None,1.8);klinge(40,60,2.2)
        for s in(-1,1):x=lambda v:156+s*v;p=stoff(f'M{x(1)} 68C{x(9)} 68 {x(15)} 62 {x(19)} 52C{x(29)} 66 {x(29)} 92 {x(19)} 106C{x(15)} 96 {x(9)} 90 {x(1)} 90Z','#aab6ca',0,[(f'M{x(17)} 54C{x(24)} 68 {x(24)} 90 {x(17)} 104L{x(20)} 106C{x(30)} 92 {x(30)} 66 {x(20)} 50Z',1,.95,.3),(f'M{x(1)} 80C{x(9)} 80 {x(13)} 90 {x(16)} 100L{x(4)} 92Z',-1,.5,1)],verlauf=.5);ranke(x(3),82,s,1.3,C['G'][1],.42);linie(f'M{x(17)} 55C{x(23.500)} 68 {x(23.500)} 90 {x(17)} 103','#4a5670',.35)
        stein(156,79,3);[metall(f'M153.800 {96+i*2.6}H158.200',.7) for i in range(4)]
    elif t=='sense':
        stab(50,320,('#8a7488','#463248','#180c20'),1.6);glut(170,60,30,g,.5);p=stoff('M153 50C172 40 194 50 203 88C188 68 174 62 154 63Z','#b4bed2',0,[('M160 60C176 60 190 68 202 88L204 90C196 60 180 46 160 47Z',1,.4,1.5),('M156 62C172 60 188 68 203 88L200 88C186 72 172 66 156 66Z',1,.95,.3)],verlauf=.6);ornament=[ranke(163+i*9,56+i*i*1.6,1,.6,mix(g,'#ffffff',.3),.32) for i in range(3)];stein(156,56,3)
        [metall(f'M154 {y}H158',.7) for y in(66,69,72,140,143)]
    elif t=='bow':
        linie('M151 40L151 296','#fff6e0',.35);f=[(151,38),(178,70),(150,120),(158,172)];f2=[(151,306),(178,274),(150,224),(158,172)]
        for q in(f,f2):p=band(q,lambda t:1.1+1.6*t,40);k.drawPath(p,pt('#fff',sh=lg(150,40,164,300,*HOLZ[:2])));k.drawPath(p,pt(HOLZ[2],1,.45));k.drawPath(band(q,lambda t:.3,40),pt('#f0c890',.7));[metall(f'M{bz(q,t)[0]-3} {bz(q,t)[1]}H{bz(q,t)[0]+3}',.7) for t in(.2,.5,.8)]
        [blume(*bz(f,t),2.4,'#ffd0e4') for t in(.35,.62)]
    elif t=='potion':
        glut(156,152,26,g,.6);p=path('M152 126H160V138C170 142 172 152 169 160C166 168 146 168 143 160C140 152 142 142 152 138Z');k.drawPath(p,pt('#e8f8ff',.35));k.save();k.clipPath(p,True);k.drawRect(skia.Rect.MakeLTRB(138,146,176,170),pt('#fff',sh=lg(156,146,156,168,mix(g,'#ffffff',.6),g,mix(g,'#2a0a50',.5))));k.drawOval(skia.Rect.MakeLTRB(141,144,171,148.5),pt(mix(g,'#ffffff',.75)))
        [k.drawCircle(z.uniform(145,168),z.uniform(148,164),z.uniform(.4,1.5),pt('#ffffff',.7,.25)) for _ in range(14)];stern(150,157,1.2,'#ffffff');stern(163,152,.8,'#ffffff');k.restore();k.drawPath(p,pt('#4a3a6a',1,.5));linie('M145.500 158C143.500 152 146 145 151 142','#ffffff',1.2,.85,.2);stoff('M151 121H161V127H151Z','#a8703c',w=.4);metall('M150.500 128H161.500',1);[k.drawCircle(156+z.uniform(-9,9),z.uniform(96,118),z.uniform(.4,1.3),pt(mix(g,'#ffffff',.5),.8,.25)) for _ in range(9)]
    elif t=='drink':
        p=path('M145.500 138H166.500L163.500 170H148.500Z');k.drawPath(p,pt('#eafaff',.4));k.save();k.clipPath(p,True);k.drawRect(skia.Rect.MakeLTRB(140,144,170,172),pt('#fff',sh=lg(156,144,156,170,'#ffd84a','#ff9a3a','#ff5a5a')));[(k.save(),k.translate(x,y),k.rotate(r_),k.drawRect(skia.Rect.MakeLTRB(-2.6,-2.6,2.6,2.6),pt('#ffffff',.5)),k.drawRect(skia.Rect.MakeLTRB(-2.6,-2.6,2.6,2.6),pt('#ffffff',.9,.25)),k.restore()) for x,y,r_ in((151,148,20),(159,147,-15),(155,153,40))];[k.drawCircle(z.uniform(149,163),z.uniform(152,168),z.uniform(.2,.6),pt('#ffffff',.8)) for _ in range(14)];k.restore();k.drawPath(p,pt('#5a4a6a',.9,.45));linie('M148 141L150 165','#ffffff',.9,.8,.15)
        linie('M158 150L163 122L170 118','#7a1a2a',2.2);linie('M158 150L163 122L170 118','#ff5a6a',1.6);[linie(f'M{158.4+i*.9} {146-i*5}L{160+i*.9} {145-i*5}','#ffffff',.7) for i in range(5)];k.drawCircle(146.5,137,6.4,pt('#e87a1a'));k.drawCircle(146.5,137,5.6,pt('#fff0c8'));[k.drawPath(path(f'M146.500 137L{146.5+5*math.cos(a)} {137+5*math.sin(a)}L{146.5+5*math.cos(a+.6)} {137+5*math.sin(a+.6)}Z'),pt('#ff9a2a')) for a in[i*.785 for i in range(8)]]
    elif t=='fan':
        for i in range(13):
            a=math.radians(-158+i*10.6);b=math.radians(-158+(i+1)*10.6);q=lambda r,w:(156+r*math.cos(w),176+r*math.sin(w));A,B,D_,E=q(12,a),q(50,a),q(50,b),q(12,b);p=path('M'+'L'.join(f'{u:.2f} {v:.2f}' for u,v in(A,B,D_,E))+'Z');c=C['b'];k.drawPath(p,pt('#fff',sh=rg(156,176,50,mix(c,'#ffffff',.2),mix(c,'#0a0418',.15) if i%2 else c,mix(c,'#ffffff',.35))));m=q(38,(a+b)/2);k.drawPath(p,pt(mix(c,'#0a0418',.6),1,.3));k.drawLine(*q(8,a),*q(50.5,a),pt('#3a1a14',1,.9));k.drawLine(*q(8,a),*q(50.5,a),pt(C['G'][1],1,.4))
        for i in range(5):a=math.radians(-142+i*26);blume(156+37*math.cos(a),176+37*math.sin(a),4,'#fff0f4')
        [k.drawCircle(156+50*math.cos(math.radians(-158+i*3.5)),176+50*math.sin(math.radians(-158+i*3.5)),.6,pt(C['G'][1])) for i in range(40)]
    elif t=='angel':
        p=band([(157,320),(155,190),(158,96),(178,18)],lambda t:1.9*(1-t)+.35,40);k.drawPath(p,pt('#fff',sh=lg(154,300,170,30,*HOLZ[:2])));k.drawPath(p,pt(HOLZ[2],1,.35));[metall(f'M{bz([(157,320),(155,190),(158,96),(178,18)],t)[0]-1.8} {bz([(157,320),(155,190),(158,96),(178,18)],t)[1]}h'.replace('h','L')+f'{bz([(157,320),(155,190),(158,96),(178,18)],t)[0]+1.8} {bz([(157,320),(155,190),(158,96),(178,18)],t)[1]-.4}',.6) for t in(.3,.4,.5,.6,.7,.8)];linie('M178 18Q196 60 190 116','#ffffff',.3,.9);k.drawCircle(160,196,5,pt('#5a6478'));k.drawCircle(160,196,4.3,pt('#fff',sh=rg(158.5,194.5,5,'#ffffff','#b8c4d8','#5a6884')));stein(160,196,1.3)
        stoff('M190 118C198 122 199 134 191 142L195 150L190 147.500L185 150L189 142C181 134 182 122 190 118Z','#4ab4d8',0,[('M186 122C184 130 186 138 190 142L188 142C182 134 182 126 186 120Z',1,.7,.5)],w=.4);[linie(f'M{186+j*3.2} {125+i*3.2}Q{187.6+j*3.2} {127+i*3.2} {189.2+j*3.2} {125+i*3.2}','#ffffff',.25,.7) for i in range(5) for j in range(2)];k.drawCircle(188,123,.9,pt('#ffffff'));k.drawCircle(188,123,.5,pt('#101020'))
    elif t=='blume':
        stab(96,320,('#8ad04a','#4a9428','#24581a'),1.4)
        for s,y in((1,224),(-1,250),(1,140)):d=f'M156 {y}C{156+s*8} {y-13} {156+s*22} {y-13} {156+s*30} {y-5}C{156+s*22} {y+6} {156+s*8} {y+6} 156 {y}Z';stoff(d,'#5aaa34',0,[(f'M156 {y}Q{156+s*14} {y-6} {156+s*30} {y-5}L{156+s*22} {y+7}Z',-1,.4,.5)],w=.4);[linie(f'M{156+s*(5+i*5)} {y-1-i*.8}L{156+s*(9+i*5)} {y-6-i*.2}','#c8f08a',.2,.7) for i in range(4)]
        for lage in(1,0):
            for i in range(21):a=i*math.tau/21+lage*.15;r_=25 if lage else 20;q=lambda r,o:(156+r*math.cos(a+o),84+r*math.sin(a+o));p=band([q(7,0),q(r_*.6,.06),q(r_,0)],lambda t:3*math.sin(math.pi*min(1,t*.8+.16))**.8);k.drawPath(p,pt('#fff',sh=rg(156,84,r_,'#e87a10','#ffb81e','#ffe45a')));k.drawPath(p,pt('#a85a10',.9,.22));k.drawLine(*q(9,0),*q(r_*.85,0),pt('#d8780e',.8,.2))
        k.drawCircle(156,84,9.6,pt('#fff',sh=rg(156,84,10,'#8a5a1e','#5a3010','#2e1608')));[k.drawCircle(156+.95*math.sqrt(i)*math.cos(i*2.4),84+.95*math.sqrt(i)*math.sin(i*2.4),.36,pt('#d89a3a' if i%3 else '#ffcf6a',.9)) for i in range(96)]
    elif t=='buch':
        glut(160,112,38,o,.6)
        for s in(-1,1):x=lambda v:158+s*v;stoff(f'M158 106Q{x(16)} 94 {x(34)} 103V143Q{x(16)} 134 158 146Z',C['a'],w=.45);metall(f'M{x(34)} 103V143',.6);p=path(f'M158 104Q{x(15)} 90 {x(31)} 99V137Q{x(15)} 129 158 142Z');k.drawPath(p,pt('#fff',sh=lg(158,0,x(31),0,'#c8b088','#fff6e0','#f0e0bc')));k.drawPath(p,pt('#5a4030',1,.35));[linie(f'M{x(5)} {109+i*4.2}Q{x(15)} {100+i*4.2} {x(27)} {104.500+i*4.2}','#7a5a80',.42,.8) for i in range(7)];ranke(x(10),104,s,.6,C['G'][1],.35)
        stab(162,206,('#c8a0ff','#6a3aa8','#2a1050'),1.2);stein(156,160,1.8)
        for i in range(22):a=z.uniform(0,6.28);r_=z.uniform(8,34);stern(160+r_*math.cos(a),84+r_*.62*math.sin(a),z.uniform(.25,.9),mix(o,'#ffffff',.5))
        for x,y,r_ in((146,82,6),(166,72,7.5),(182,88,5)):k.drawCircle(x,y,r_,pt(mix(o,'#ffffff',.4),1,.4));k.drawCircle(x,y,r_*.78,pt(mix(o,'#ffffff',.4),.8,.2));linie(f'M{x} {y-r_}L{x+r_*.87} {y+r_*.5}L{x-r_*.87} {y+r_*.5}ZM{x} {y+r_}L{x+r_*.87} {y-r_*.5}L{x-r_*.87} {y-r_*.5}Z'.replace('ZM','Z M'),mix(o,'#ffffff',.4),.25)
# ---------------------------------------------------------------- Kopf
def ohren():
    H,D=C['HT'],C['HS']
    for s in(-1,1):
        x=lambda v:100+s*v
        if C['ex']=='elf':form(f'M{x(16)} 49C{x(22)} 44 {x(34)} 36 {x(44)} 30C{x(40)} 44 {x(30)} 57 {x(16)} 61Z',H,[(f'M{x(18)} 52C{x(26)} 47 {x(34)} 40 {x(41)} 34C{x(36)} 46 {x(28)} 55 {x(18)} 58Z',D,.6,.8)],[(f'M{x(18)} 49C{x(26)} 44 {x(35)} 37 {x(42)} 32',C['HL'],.9,.7,.3)]);stein(x(30),45,.7);stein(x(26),48.5,.6)
        else:form(f'M{x(17)} 50C{x(21)} 46 {x(23)} 50 {x(21)} 57C{x(20)} 61 {x(18)} 63 {x(16)} 61Z',H,(),[(f'M{x(18)} 52Q{x(21)} 52 {x(19)} 58',D,.9,.5)])
        stein(x(19),63.5,1);metall(f'M{x(19)} 65V70',.35);stein(x(19),71,.9)
GES='M82 34C81 46 81.500 55 84 62C86.500 69 94 77.500 100 79.500C106 77.500 113.500 69 116 62C118.500 55 119 46 118 34C112 20 88 20 82 34Z'
def kopf():
    H,D,L=C['HT'],C['HS'],C['HL'];k.save();k.translate(100,45);k.scale(C['fx'],1);k.translate(-100,-45);ohren();r_=MI['rot'];ba='#e8604e' if C['hell'] else '#d04a4a'
    form(GES,pt('#fff',sh=lg(100,30,100,80,mix(H,L,.35),mix(H,L,.1),mix(H,D,.08))),[('M116 44C117 58 112 70 101 80L122 80V40Z',D,.42),('M80 26H120V43C112 39 106 41 100 40C94 41 88 39 80 43Z',D,.32,1.6),('M84 60C88 58 92 60 92 63C91 66 87 67 84 64Z',ba,.26*min(1,r_+.2),1.4),('M108 60C112 58 116 60 116 62C114 66 110 66 108 63Z',ba,.26*min(1,r_+.2),1.4),('M84 40H116V47C108 50 92 50 84 47Z',C['SD'],.2,1.6),('M98.600 52C99 57 99 61 99.200 62.500C100 62.600 100.700 62 100.700 60C100.500 57 100.300 54 100.500 52Z',L,.8,.5),('M93 74.500C97 77 103 77 107 74.500L104 78.500H96Z',C['SD'],.25,.9),('M96 36H104L102 47H98Z',L,.4,1.5),('M86.500 57.500C89 57 92 58.500 91.500 60.500C89.500 62 87 61 86.500 57.500Z',L,.5,.8),('M113.500 57.500C111 57 108.500 58.500 109 60.500C110.500 62 113 61 113.500 57.500Z',L,.38,.8)],[('M84 62C86.500 69 94 77.500 100 79.500',L,1.1,.7,.6),('M116 60C113.500 69 107 76.500 101.500 79',mix(D,'#ff9a80',.5),.7,.5,.6)])
    if C.get('freckles'):
        z=random.Random(8)
        for i in range(34):x=100+(-1,1)[i%2]*z.uniform(3,14);k.drawCircle(x,z.uniform(58.5,64),z.uniform(.12,.27),pt(C['SL'],.65))
    gesicht_teile(C,V,MI,C['IR'],C['BR'],ba,C['FA'],C['LI'],C['LI0']);k.restore()
def haar_vorn():
    t=C['hair'];H=C['H'];k.save();k.translate(100,45);k.scale(C['fx'],1);k.translate(-100,-45)
    if t in('long','wave','curly','bob'):
        for s in(1,-1):
            x=lambda v:100+s*v
            if t=='bob':L=[([(x(13),20),(x(31),40),(x(26),66),(x(17),90)],4.8),([(x(13),24),(x(25),42),(x(21),62),(x(14),80)],3)]
            elif t=='curly':L=[(welle([(x(13),20),(x(38),38),(x(34),84),(x(40),128)],3.2,3.6,s,.12),4.8),(welle([(x(13),20),(x(30),42),(x(25),84),(x(30),112)],2.6,3.8,1+s,.12),4)]
            else:
                e=0 if t=='long' else 1;L=[([(x(13),20),(x(31),44),(x(22),84),(x(36+e*3),116),(x(29),166-e*8)],4.3),([(x(12),20),(x(27),42),(x(18),78),(x(31+e*2),108),(x(23),150-e*6)],4.2)]
                if e:L=[(welle(q,1.9,2.4,i*.9,.25),w) for i,(q,w) in enumerate(L)]
            for n,(q,w) in enumerate(L):strang(q,w,30,.22,(.2,.28) if t!='bob' else (.28,.38),seed=40+n+(9 if s>0 else 0))
    else:
        for s in(1,-1):x=lambda v:100+s*v;strang([(x(14),26),(x(21),46),(x(17),66),(x(20),92)],1.5,12,.22,seed=50+s);strang([(x(14),24),(x(23),42),(x(18),58),(x(21),76)],1.9,12,.22,seed=52+s)
    if t=='braid':zopf([(82,62),(66,86),(74,120),(68,152),(73,176)],25,4.6,(.12,.93))
    kap=path('M78 52C72 22 86 7 101 7C117 7 128 22 122 52C121 42 118 33 113 28C105 23 95 23 88 28C82 34 79 42 78 52Z');haar.kappe(k,kap,H,0 if C['pony_'] else -5);z=random.Random(6)
    if C['pony_']:
        L=[([(96,9),(82,14),(76,34),(80,50),(76,63)],3.6),([(104,9),(118,14),(124,34),(120,50),(124,63)],3.6),([(97,9),(86,15),(80,32),(85,45),(81,55)],3.2),([(103,9),(114,15),(120,32),(115,45),(119,55)],3.2),([(98,9),(89,17),(85,32),(90,42),(87,50)],3),([(102,9),(111,17),(115,32),(110,42),(113,50)],3),([(99,9),(94,19),(90,31),(96,40),(93,47)],2.8),([(101,9),(107,19),(110,31),(104,40),(107,46.5)],2.8),([(100,9),(100,20),(98,32),(102,39),(99.5,45.5)],2.7)]
    else:
        L=[([(94,8),(80,14),(75,34),(82,50),(77,68)],3.7),([(96,8),(121,12),(127,36),(118,50),(124,68)],3.7),([(93,8),(84,18),(80,30),(83,42),(79.5,57)],3.5),([(93,8),(108,16),(121,28),(118,44),(121,58)],3.8),([(92,8),(88,18),(84,27),(82.500,36),(80.5,48)],3.6),([(92,8),(102,18),(115,27),(118,38),(119.8,50)],3.9),([(91,8),(94,20),(106,29),(114,35),(118.6,44.5)],3.9),([(91,8),(90,21),(98,30),(108,35),(116,40)],3.5),([(90.5,8),(88,20),(88,28),(84.500,34),(81,41)],3)]
    for n,(a,w) in enumerate(L):strang(a,w,24,.5,(.27,.4),seed=70+n,sp0=.06,cs=(H[0],H[1],H[2]))
    k.restore()
    if t not in('bun','pony','braid','bob'):
        for i in range(12):s=z.choice((-1,1));y=z.uniform(40,96);x=100+s*(24+z.uniform(0,3));k.drawPath(band([(x,y),(x+s*z.uniform(2,7),y+12),(x+s*z.uniform(-2,6),y+z.uniform(20,34))],lambda t:.12*(1-t)+.02),pt(H[2],.8))
DIA='M80.500 34C88 28 94 27 100 31C106 27 112 28 119.500 34'
def tropfen(x,y,q):p=path(f'M{x} {y-q*1.7}C{x+q*1.1} {y} {x+q} {y+q} {x} {y+q}C{x-q} {y+q} {x-q*1.1} {y} {x} {y-q*1.7}Z');k.drawPath(p,pt('#fff',sh=lg(x-q,y-q,x+q,y+q,mix(C['gem'],'#ffffff',.8),C['gem'],mix(C['gem'],'#0a0620',.45))));k.drawPath(p,pt(mix(C['gem'],'#0a0620',.7),1,.22));k.drawCircle(x-q*.35,y,q*.22,pt('#ffffff'))
def schmuck():
    e=C['ex'];g=C['gem'];z=random.Random(7)
    if e in('flower','kranz'):
        if e=='flower':
            for x,y,r_ in((126,34,-20),(129,42,30),(118,24,-60)):k.save();k.translate(x,y);k.rotate(r_);stoff('M0 0C4 -8 12 -10 18 -8C14 0 8 4 0 0Z','#4a9a3c',w=.3);linie('M1 -.5Q9 -5 17 -7.700','#c0f090',.25);k.restore()
            blume(121,33,8.4,'#ff8a7a');blume(113.5,24.5,5.6,'#fff0dc');blume(126.5,44,4.6,'#ffd27a')
        else:
            for i in range(19):f=i/18;x=79+42*f;y=36-11*math.sin(math.pi*f);k.save();k.translate(x,y);k.rotate(-90+z.uniform(-70,70));stoff('M0 0C2 -4 7 -4.500 9.500 -3C7 1.500 3 2 0 0Z',('#5aa83c','#3c8a34')[i%2],w=.25);k.restore()
            for i,f in enumerate((.02,.17,.33,.5,.67,.83,.98)):blume(79+42*f,35.5-11*math.sin(math.pi*f),(4.3,5.4)[i%2],['#ff9ab8','#fff4e0','#ffc84a','#c8a0ff'][i%4],6,i)
        return
    if e=='pirate':
        p=stoff('M66 36C74 20 84 4 100 6C118 2 128 20 135 34C124 28 112 27 100 27C88 27 76 29 66 36Z','#2c1c26',0,[('M76 26C84 14 92 9 102 9C92 13 84 20 80 29Z',1,.4,1.4)]);metall('M66 36C76 29 88 27 100 27C112 27 124 28 135 34',1);k.save();k.clipPath(p,True);[ranke(100+s*13,19,s,.9,C['G'][1],.35) for s in(-1,1)];k.restore();k.drawCircle(100,16,4.4,pt('#f6efe0'));k.drawRect(skia.Rect.MakeLTRB(97.6,18.6,102.4,21.8),pt('#f6efe0'));[k.drawCircle(q,16,1.1,pt('#2c1c26')) for q in(98.3,101.7)];feder(118,20,152,14,5,'#fff2e0');feder(118,20,146,4,4,g);stein(118,20,2.2);return
    if e=='witch':
        c=C['hut'];p=stoff('M78 30C82 18 90 6 100 -2C110 -10 128 -8 134 0C126 -2 122 2 120 8C122 16 123 24 123 30Q100 38 78 30Z',c,0,[('M84 26C88 16 96 6 106 0C98 8 92 18 92 28Z',1,.5,1.2),('M112 4C114 14 116 24 115 32H124C124 20 122 10 118 2Z',-1,.6,1.4),('M92 12C100 16 110 14 118 8L119 10C110 17 100 19 91 15Z',-1,.6,.6)]);d='M58 37C70 24 130 24 143 36C132 41 120 32 100 31.500C82 32 70 42 58 37Z';stoff(d,c,0,[('M62 36C74 27 100 26 120 28C100 28 78 32 66 38Z',1,.55,.8)]);metall('M58 37C70 42 82 32 100 31.500C120 32 132 41 143 36',.8);stoff('M79 24.500Q100 32 122.500 24.500L123.200 29.500Q100 37 77.800 29.500Z',C['a'] if C['a']!=c else mix(c,'#ffffff',.3),w=.35);stein(100,30.5,3);[stern(86+i*9,14+3*(i%2),.6,C['G'][1]) for i in range(4)];return
    if e=='sun':
        for i in range(13):a=math.radians(-168+i*13);r0,r1=22,33+4*(i%2);q=lambda r,o:(100+r*math.cos(a+o),40+r*1.02*math.sin(a+o));p=path('M'+'L'.join(f'{u:.2f} {v:.2f}' for u,v in(q(r0,-.09),q(r1,0),q(r0,.09)))+'Z');k.drawPath(p,pt('#fff',sh=lg(100,4,100,30,'#fffbe0',C['G'][1],C['G'][0])));k.drawPath(p,pt(C['G'][0],1,.3))
        metall('M78.500 32C86 20 114 20 121.500 32',2.4);[stein(100+i*7,24+i*i*.75,1.5) for i in range(-2,3)];stein(100,23.5,2.8);return
    if e=='crown':
        p=path('M79 32L75 12L86 21L91 5L100 18L109 5L114 21L125 12L121 32Q100 25 79 32Z');k.drawPath(p,pt('#fff',sh=lg(80,6,120,34,C['G'][2],C['G'][1],C['G'][0])));k.save();k.clipPath(p,True);[ranke(100+s*8,25,s,.8,C['G'][0],.35) for s in(-1,1)];weich('M80 12L92 30H84L76 14Z','#ffffff',.6,1);k.restore();k.drawPath(p,pt(C['G'][0],1,.45));metall('M79 32Q100 25 121 32',1.6);[stein(x,y,1.5) for x,y in((75,11),(91,4.500),(109,4.500),(125,11))];tropfen(100,21,2.6);[stein(100+s*10,28.8,1.1) for s in(-1,1)];stein(100,28.300,1.7);return
    if e=='horns':
        for s in(-1,1):
            f=[(100+s*14,22),(100+s*30,18),(100+s*34,2),(100+s*22,-8)];p=band(f,lambda t:5*(1-t)**.8+.2,40);k.drawPath(p,pt('#fff',sh=lg(100+s*12,24,100+s*28,-6,'#3a2026','#7a5048','#f0d8b8')));k.save();k.clipPath(p,True);[linie(f'M{bz(f,t)[0]-6} {bz(f,t)[1]-3*s}Q{bz(f,t)[0]} {bz(f,t)[1]+3} {bz(f,t)[0]+6} {bz(f,t)[1]+3*s}','#241016',.45,.8) for t in[i/13 for i in range(13)]];k.drawPath(band([(a-1.4,b-1) for a,b in f],lambda t:1.2*(1-t)),pt('#ffffff',.35,bl=.5));k.restore();k.drawPath(p,pt('#1e0c12',1,.45));metall(f'M{100+s*13} 17.500Q{100+s*18} 20 {100+s*17} 27',1.1)
    if e=='fox':
        H=C['H']
        for s in(-1,1):
            x=lambda v:100+s*v;d=f'M{x(5)} 14C{x(7)} 4 {x(12)} -5 {x(21)} -10C{x(27)} 0 {x(28)} 14 {x(24)} 28C{x(18)} 20 {x(12)} 16 {x(5)} 14Z';form(d,pt('#fff',sh=lg(x(8),20,x(22),-8,H[2],H[1],C['ohr'])),ink=H[6]);k.drawPath(path(f'M{x(10)} 12C{x(12)} 4 {x(15)} -1 {x(20)} -4C{x(23)} 4 {x(23)} 12 {x(21)} 21C{x(17)} 16 {x(14)} 13 {x(10)} 12Z'),pt(C.get('innen','#ffe4d4')))
            for i in range(26):t=z.random();a=x(11+10*t);b=14+5*t;linie(f'M{a} {b}Q{a+s*1.5} {b-7} {a+s*z.uniform(0,4)} {b-z.uniform(8,15)}',z.choice((H[0],'#ffffff',H[1])),.25,.8)
            for i in range(10):t=i/9;linie(f'M{x(6+17*t)} {15+11*t}Q{x(8+16*t)} {10+9*t} {x(9+15*t)} {4+8*t}',H[i%3],.7,.9)
    if e=='':stein(116,22,1.6);metall('M112 18L121 27',.9);return
    if e=='band':
        stoff('M79.500 34C88 28 112 28 120.500 34L121 38C112 32.500 88 32.500 79 38Z',C['leder'],w=.4);[linie(f'M{81+i*2.7} {33.6-3.6*(1-((81+i*2.7-100)/20)**2)}L{82.4+i*2.7} {36.6-3.6*(1-((82.4+i*2.7-100)/20)**2)}',C['G'][1],.28) for i in range(15)];stein(100,31.5,2.6);feder(80,37,73,62,2.4,C['a']);return
    if e=='moon':
        d='M90 10C90 26 110 26 110 10C113 26 107 31 100 31C93 31 87 26 90 10Z';k.drawPath(path(d),pt('#fff',sh=lg(90,8,110,32,'#ffffff','#d0dcff','#7a8cc8')));k.drawPath(path(d),pt('#3a4478',1,.4));stein(100,17.5,1.8)
    metall(DIA,1.1);[stein(100+s*v,y,.8) for s in(-1,1) for v,y in((6.5,29.3),(12.500,30.200),(17.500,32.500))];stein(100,31,2.3);tropfen(100,37,1.4)
    if e in('chain','moon','elf'):
        for s in(-1,1):metall(f'M{100+s*19} 34Q{100+s*15} 43 {100+s*8} 30.500',.3);tropfen(100+s*14,38.8,.8)
    if e=='elf':
        for s in(-1,1):[(k.save(),k.translate(100+s*(6+i*4.6),28.6+i*i*.55),k.rotate(-90+s*(20+i*16)),stoff('M0 0C2 -2.600 6 -2.600 9 0C6 2.600 2 2.600 0 0Z','#7ad08a',w=.25),k.restore()) for i in range(3)]
def kette():
    metall('M91 92C92 99 96 104 100 106C104 104 107.500 99 108.500 92',.45);tropfen(100,108,1.3)
    if C['top'] in('halter',):metall('M93 86Q100 90 107 86',.9);stein(100,88.5,1.1)
def halo():
    k.drawCircle(100,44,46,pt('#fff',sh=rg(100,44,46,('#ffe27a',.55),('#ffe27a',0.))));k.drawCircle(100,44,36,pt(C['G'][0],1,2));k.drawCircle(100,44,36,pt(C['G'][1],1,1.3));k.drawCircle(100,44,36,pt('#fff8d8',1,.35));[stein(100+36*math.cos(a),44+36*math.sin(a),1.1) for a in[i*math.tau/16 for i in range(16)]]
# ---------------------------------------------------------------- Zusammensetzen
MIM={'':{},'suess':dict(du=-.3,bi=-.7,ba=-.4,rot=2.1),'traurig':dict(du=1.1,bi=-1.7,ba=1.3,rot=1.3,gy=.5),'frech':dict(bi=-.8,ba=-.8,rot=1.6),'leblos':dict(du=2.7,bi=.7,ba=.4,rot=0.,gy=.3)}
# Gesichtsform: Augenbreite, Neigung (Grad), Augenhöhe, Mundbreite, Gesichtsbreite
FORM={'mira':(1.02,0,1.02,1,1),'runa':(.97,2,.9,1.06,1.03),'liv':(1,1,.98,1,.98),'tamsin':(1.03,3,.95,1.08,1),'nala':(1,1,1,1.05,1.02),'pia':(1.05,-1,1.06,.93,1.03),'zara':(.98,4,.9,1.04,.98),'ayla':(1.02,4,.92,1.05,.98),'freya':(.98,1,.92,.98,1),'sira':(1,5,.95,.92,.95),'nyx':(1,4,.88,.95,.96),'brynja':(.96,1,.9,1.04,1.04),'leyla':(1.05,4,.95,1,.98),'coralia':(1.02,3,1,1.04,1),'kitsa':(1.03,6,.94,.95,.98),'ignara':(1,6,.88,1.02,.98),'felina':(1.03,7,.94,.94,.97),'morana':(1,4,.86,.95,.95),'seluna':(1.02,2,.98,.94,.97),'thalassa':(1.02,3,.95,1.08,1),'eira':(1.02,2,.96,.93,.96),'raiya':(1,4,.92,1.05,1.01),'solenne':(1.03,3,.96,1.07,1),'vespera':(1.03,5,.92,1.04,.98)}
PONY={'pia','nyx','raiya','kitsa','eira','coralia'}
def farben(c,out):
    c=dict(c);n=c['id'];C.clear();C.update(c);H=c['s'];hx=lambda q:sum(int(q[i:i+2],16) for i in(1,3,5))/765
    if out=='nacht':r_=n in('nyx','morana','vespera','leyla');C.update(a='#7a1430' if r_ else '#2a2472',b='#5a1430' if r_ else '#3c33a0',gem='#ff4a6a' if r_ else '#8a7cff',top='corset',bot='gown',coat='#3a0f22' if r_ else '#1f1a5a')
    if out=='gold':C.update(a='#e9b23a',b='#8a2a2e' if n!='solenne' else '#c04a24',gem='#ff5a4a' if n!='solenne' else '#3fd0ff',top='armor',bot='plates',coat='#8f1c30',mm='#f0b93c')
    ds='#6a2036' if hx(H)>.55 else '#3a1026';C.update(n=sum(map(ord,n)),HT=H,HS=mix(H,ds,.38),SD=mix(H,'#8a1c40',.5),HL=mix(H,'#fff2dc',.62 if hx(H)>.45 else .42),SL=mix(H,'#5a1420',.55),INK=mix(H,'#2a0a1e',.82),hell=hx(H)>.5,sh=mix(H,c.get('shadow','#a03c5a'),.6))
    h=c['h'];dk=hx(h)<.24;rr,gg,bb=(int(h[u:u+2],16) for u in(1,3,5));warm=not dk and rr>bb+30 and gg>bb+12;tip=mix(h,'#a8481a' if warm else '#3a1a90',.32);b=mix(h,'#8a8ac8',.22) if dk else h
    C['H']=(mix(b,'#ffffff',.26 if not dk else .2),b,mix(b,tip,.4),mix(tip,'#12061c',.15),mix(b,'#4a1c10' if warm else '#1a0830',.34),mix(b,'#2a0e0c' if warm else '#100420',.62),mix(b,'#0a0214',.8),mix(b,'#ffffff',.8 if not dk else .62))
    br='#5a4220' if n=='solenne' else c.get('brow') or mix(h,'#1a0a10',.35);C['BR']=(br,mix(br,'#ffffff',.18),mix(br,'#000000',.4));e=c['eye'];C['IR']=(mix(e,'#04061a',.78),mix(e,'#0a1030',.25),mix(e,'#ffffff',.18),mix(e,'#ffffff',.68),mix(e,'#c07aff',.6))
    l=c.get('lip','#c0566a');C['LI']=(mix(l,'#4a0a24',.22),mix(l,'#ff8a9a',.18),mix(l,'#ffc8c8',.45));C['LI0']=mix(l,'#2a0410',.7);C['lip']=l
    C['G']=('#6a3c14','#f0b840','#fff0b0') if c.get('gold',1) else ('#3e4664','#c4cee6','#ffffff')
    m=c.get('_m');mc='#%02x%02x%02x'%tuple(int(255*min(1,v**(1/2.2))) for v in m) if m else '#c4cede';C['m']=C.get('mm') or mc
    C.setdefault('gold',1);C['leder']='#7a4a2c';C['naht']='#f4dca8';f=FORM[n];C['FA']=f[:4];C['fx']=f[4];C['pony_']=n in PONY;C['hut']=c.get('hut','#1a7c88');C['ohr']='#2a1010' if n=='felina' else '#5a2010'
C={};MI={};V='';SCH=True;OHNE=False;HOCH=292;DORF=False
# DORF: ganze Figur bis zum Boden, Beine kommen als eigene Teile (tools/dorf.py)
def saum(f):
    k.save();k.clipPath(path('M0 -40H200V312C160 322 130 326 100 326C70 326 40 322 0 312Z'),True);f();k.restore()
def rumpf():
    k.save();k.clipRect(skia.Rect.MakeLTRB(0,0,200,214));koerper();k.restore()
def szene(i,v,sch,ohne=False):
    global k,V,SCH,OHNE
    OHNE=ohne
    out=v if v in('nacht','gold') else '';V=v;SCH=sch;farben(F[i],out);MI.clear();MI.update(dict(du=0,bi=0,ba=0,rot=1.,gy=0));MI.update(MIM.get(v,{}))
    sf=skia.Surface(W*K,HOCH*K);k=sf.getCanvas();k.clear(0);k.scale(K,K);k.translate(100,66);k.scale(.9,.9);k.translate(-100,-62)  # Hüte und Hörner brauchen oben Platz
    def e(f,*a,**w):
        random.seed(C['n']);q=skia.Paint();a_=w.get('a',.45)
        if sch and a_:q.setImageFilter(skia.ImageFilters.DropShadow(w.get('dx',.3),w.get('dy',1.4),1.6,1.6,col('#1e0a34',a_).toColor()))
        k.saveLayer(None,q);f(*a);k.restore()
    if C['ex']=='sun':e(halo,a=0)
    if C.get('wing'):e(fluegel,C['wing'],C.get('wc') or {'engel':'#fff0cc','drache':'#a82434'}[C['wing']],a=.3)
    if C['ex']=='fox':e(schweif,C['H'][1],C.get('tip','#fff4e4'),a=.3)
    if C.get('coat'):e((lambda:saum(lambda:umhang(C['coat'],out=='nacht'))) if DORF else (lambda:umhang(C['coat'],out=='nacht')),a=.3)
    e(haar_hinten);e(rumpf if DORF else koerper);e(kette,a=.5,dy=.6);e((lambda:saum(unterteil)) if DORF else unterteil);e(oberteil)
    if C['top']=='armor':e(schulterschutz)
    e(unterarme,a=.12);e(requisit);e(haende,a=.35,dy=.8);e(kopf,dy=2.2);e(haar_vorn);e(schmuck,dy=.9)
    return sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32)/255
def licht(a,al,gr=(800,1168)):
    c=np.where(al[...,None]>.004,a[...,:3],0);hart=(al>.5).astype(np.float32);q=K/8
    li=np.clip(hart-gf(shift(hart,(9*q,-15*q),order=0),7*q),0,1);re_=np.clip(hart-gf(shift(hart,(6*q,15*q),order=0),7*q),0,1);c=c+(1-c)*(li[...,None]*np.array([1,.72,.45])*.42)+(1-c)*(re_[...,None]*np.array([.45,.7,1.])*.28)
    hell=np.clip((c.max(-1)-.88)*4,0,1)*al;gl=gf(c*hell[...,None],(11,11,0));c=1-(1-np.clip(c,0,1))*(1-gl*.22);g=c.mean(-1,keepdims=True);c=np.clip(g+(c-g)*1.07,0,1);c=c*c*(3-2*c)*.22+c*.78
    return Image.fromarray((np.dstack([c,al])*255).round().astype(np.uint8),'RGBA').resize(gr,3)
# ---------------------------------------------------------------- Handzeichen
# ID-arm.webp, 1920x342: sieben Unterarme mit Hand (je 234 breit = 52x76 Einheiten, Ellbogen bei 26|66),
# danach ein Flicken (280x320 = Einheiten 40..110 | 118..198): die Figur ohne den Arm auf der Hüfte
POSEN=['offen','peace','daumen','faust','zeigen','rock','drei']
def kapsel(p,w,nagel=False,schatten=.4):
    """Finger entlang der Punkte p, Spitze am Ende"""
    H,D,L=C['HT'],C['HS'],C['HL'];q=path('M'+'L'.join(f'{x} {y}' for x,y in p));k.drawPath(q,pt(C['INK'],1,2*w+.62));k.drawPath(q,pt(H,1,2*w))
    v=lambda d:path('M'+'L'.join(f'{x+d} {y}' for x,y in p));k.save();k.clipPath(band([p[0],*p[1:]],lambda t:w,24));k.drawPath(v(w*.75),pt(D,schatten,w*.9,.35));k.drawPath(v(-w*.45),pt(L,.7,w*.5,.3));k.restore()
    if nagel:
        (a,b),(x,y)=p[-2],p[-1];l=math.hypot(x-a,y-b) or 1;k.save();k.translate(x+(x-a)/l*.1,y+(y-b)/l*.1);k.rotate(math.degrees(math.atan2(y-b,x-a))+90);n=C.get('nail') or C['lip'];k.drawOval(skia.Rect.MakeLTRB(-w*.68,-w*.95,w*.68,w*.75),pt(mix(n,'#000000',.35)));k.drawOval(skia.Rect.MakeLTRB(-w*.55,-w*.85,w*.55,w*.6),pt(n));k.drawCircle(-w*.2,-w*.35,w*.16,pt('#ffffff'));k.restore()
def hand(pose):
    H,D,L,SL,ink=C['HT'],C['HS'],C['HL'],C['SL'],C['INK']
    # Zeigefinger rechts (Daumenseite), kleiner Finger links: Grundpunkt, Spitze, Breite
    G=[((4.1,-46.5),(5.6,-56.5),1.5),((1.35,-47.3),(1.6,-58.8),1.55),((-1.45,-46.8),(-2.4,-57.3),1.48),((-4.05,-45.4),(-6.3,-53),1.3)]
    auf={'offen':(0,1,2,3),'peace':(0,1),'faust':(),'daumen':(),'zeigen':(0,),'rock':(0,3),'drei':(0,1)}[pose]
    if pose=='peace':G[0]=((3.6,-46.5),(7.9,-57),1.55);G[1]=((.9,-47.3),(-2.2,-58.6),1.6)
    if pose=='offen':G[0]=((4.1,-46.5),(7.4,-56),1.5);G[1]=((1.35,-47.3),(2.4,-58.8),1.55);G[3]=((-4.05,-45.4),(-7.6,-52.4),1.3)
    if pose=='rock':G[3]=((-4.05,-45.4),(-6,-54),1.35)
    if pose=='drei':G[0]=((3.9,-46.5),(6.3,-57),1.55);G[1]=((1.1,-47.3),(.2,-59),1.6)
    if pose=='daumen':
        kapsel([(1.6,-44),(2.6,-50),(2,-56.4)],1.95)
        form('M-3.6 -34C-6.4 -37 -7 -44 -5.4 -47.500C-2 -49 3 -49 5.6 -47C7 -43 6.4 -37 3.6 -34Z',H,[('M2 -49C5 -44 4 -38 1 -33H8V-49Z',D,.35,.6)],w=.4)
        for n,y in enumerate((-46.3,-43.2,-40.2,-37.4)):kapsel([(-3.9+n*.2,y),(3.9-n*.35,y+.3)],1.42-.05*n,schatten=.15)
        linie('M-3.700 -47.300H3','#ffffff',.3,.35,.2);return
    for n in auf:a,b,w=G[n];m=((a[0]+b[0])/2+.25*(n-1.5)*-.5,(a[1]+b[1])/2);kapsel([(a[0],a[1]+3),a,m,b],w);[linie(f'M{a[0]+(b[0]-a[0])*t-w*.7} {a[1]+(b[1]-a[1])*t}q'.replace('q','Q')+f'{a[0]+(b[0]-a[0])*t} {a[1]+(b[1]-a[1])*t+.45} {a[0]+(b[0]-a[0])*t+w*.7} {a[1]+(b[1]-a[1])*t}',SL,.2,.6) for t in(.33,.66)]
    if pose in('offen','drei'):kapsel([(3,-38),(6.8,-41.5),(9.7,-46.8)],1.72)
    p='M-3.7 -33C-5 -36 -6.300 -40 -5.700 -45.800C-3.500 -47.600 3 -48.500 5.700 -46.800C6.500 -43 6.400 -38 3.700 -33Z';k.drawPath(path('M-5.700 -45.800C-6.300 -40 -5 -36 -3.700 -33M5.700 -46.800C6.500 -43 6.400 -38 3.700 -33' if pose not in('offen','drei') else 'M-5.700 -45.800C-6.300 -40 -5 -36 -3.700 -33M5.700 -46.800C6.200 -45 6.100 -43.500 5.900 -42.500M4.900 -36C4.600 -35 4.200 -34 3.700 -33'),pt(ink,1,.5))
    k.save();k.clipPath(path(p),True);k.drawPath(path(p),pt('#fff',sh=lg(-6,-46,6,-34,mix(H,L,.35),H,mix(H,D,.25))));weich('M3 -48C5 -43 4 -38 2 -33H8V-48Z',D,.3,.8);weich('M1 -34C1 -39 3 -42 6 -43L6 -34Z',L,.35,.9)
    linie('M5.500 -43.300C2 -44.500 -1 -43.600 -3 -41.500M5.300 -42.300C2.500 -41.500 1 -39 .8 -35M-5 -43.300C-3 -43.800 0 -45.300 1.600 -46.600',SL,.24,.7);k.restore()
    zu=[n for n in range(4) if n not in auf]
    for n in zu:x=(4.1,1.35,-1.45,-4.0)[n];y=(-46.7,-47.4,-46.9,-45.5)[n];kapsel([(x,y),(x*.96,y+5.2)],1.42,True,.25)
    if pose not in('offen','drei'):kapsel([(5,-37.5),(3.2,-40.6),(-1.6 if pose!='zeigen' else 0,-41.3)],1.62,True,.3)
    if pose=='drei':pass
def unterarm(astra=None):
    H,D,L,ink=C['HT'],C['HS'],C['HL'],C['INK'];d='M-5.6 .8C-6.300 -8 -5 -22 -3.600 -34.500L3.600 -34.500C5 -22 6.300 -8 5.600 .8C4.800 5.900 -4.800 5.900 -5.600 .8Z'
    form(d,pt('#fff',sh=lg(-6,0,6,0,mix(H,L,.3),H,mix(H,D,.35))),[('M2.500 -36C3 -20 4 -8 2 6H8V-36Z',D,.4,1.2)],[('M-3.400 -32C-3.900 -20 -4 -8 -3.400 0',L,1.4,.7,.6),('M-2.500 3.300Q0 4.400 2.600 3.100',D,.5,.6,.3)],rand=False);linie('M-3.600 -34.500C-5 -22 -6.300 -8 -5.600 .8C-4.800 5.900 4.800 5.900 5.600 .8C6.300 -8 5 -22 3.600 -34.500',ink,.45)
    if astra:
        c,g2=astra;q='M-5.900 -1C-6.500 -9 -5.200 -21 -3.900 -31L3.900 -31C5.200 -21 6.500 -9 5.900 -1Z';stoff(q,c,verlauf=.45);k.save();k.clipPath(path(q),True);linie('M-3.600 -30C-4.200 -20 -4.400 -10 -4 -2',mix(c,'#ffffff',.55),.9,.8,.4)
        for y in range(5):linie(f'M-6 {-5-y*5.200}Q0 {-2.600-y*5.200} 6 {-5-y*5.200}',C['G'][1],.24,.9);stern((-1)**y*1.6,-6.4-y*5.2,.6,g2)
        k.restore();metall('M-6 -1Q0 1.300 6 -1',1.5);metall('M-3.900 -31Q0 -30 3.900 -31',1);return
    if C['top']=='hemd':stoff('M-6.600 3.500C-7 0 -7 -3 -6.500 -6.500Q0 -4.500 6.500 -6.500C7 -3 7 0 6.600 3.500C5 7.500 -5 7.500 -6.600 3.500Z',C['a'],muster=lambda:(k.save(),k.translate(-100,-140),karo(C['a']),k.restore()));linie('M-6.500 -5.400Q0 -3.400 6.500 -5.400','#ffe6c0',.2,.7)
    cu=C['cuff']
    if cu:
        cc=C['leder'] if cu=='l' else C['G'][1];b=lambda y:6.2+y*.068;q=f'M{-b(-13)} -13L{-b(-29)} -29Q0 -27.500 {b(-29)} -29L{b(-13)} -13Q0 -11 {-b(-13)} -13Z';stoff(q,cc,verlauf=.35);k.save();k.clipPath(path(q),True)
        for j in range(7):y=-14.5-j*2;linie(f'M-7 {y}Q0 {y+1.8} 7 {y}',mix(cc,'#0a0418',.6) if j%2 else mix(cc,'#ffffff',.6),.3,.7)
        k.restore();[metall(f'M{-b(y)} {y}Q0 {y+1.7} {b(y)} {y}',1) for y in(-13,-29)];stein(0,-20,1.5)
ASTRA={'':('#26409f','#9fd4ff'),'nacht':('#3a1450','#f0a0e0'),'gold':('#5c1420','#ffd890')}
def armbild(sc=.9,astra=None):
    """Streifen mit allen sieben Handzeichen"""
    global k
    S=9;aus=Image.new('RGBA',(1920,342))
    for n,pose in enumerate(POSEN):
        bild=[]
        for sch in(False,True):
            sf=skia.Surface(468,684);k=sf.getCanvas();k.clear(0);k.scale(S,S);k.translate(26,66);k.scale(sc,sc);k.saveLayer(None,skia.Paint());unterarm(astra);k.translate(0,-34);k.scale(1.2,1.2);k.translate(0,34);hand(pose);k.restore();bild.append(sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32)/255)
        aus.paste(licht(bild[1],bild[0][...,3],(234,342)),(n*234,0))
    return aus
def armdatei(i,ziel,v):
    a=szene(i,v,True,True);b=licht(a,szene(i,v,False,True)[...,3]);aus=armbild();aus.paste(b.crop((160,472,440,792)),(1638,0));aus.save(f"{ziel}/{F[i]['id']}{'-'+v if v else ''}-arm.webp",quality=86,method=5)
def armastra(d,ziel,v):
    """Astra: Flicken kommt aus anime.py"""
    farben(next(c for c in F if c['id']=='sira'),'');h='#f4c4a4';C.update(HT='#efbd9c',HS='#cf8570',HL='#ffe8d6',SL='#a85444',INK='#5a2a3c',nail='#6fb8f0',G=('#6a3c14','#f0b840','#fff0b0'),cuff='',top='',gem='#5fe4fa');aus=armbild(1.,ASTRA[v]);b=Image.open(d).convert('RGBA').resize((800,1168),3);aus.paste(b.crop((160,472,440,792)),(1638,0));aus.save(f"{ziel}/astra{'-'+v if v else ''}-arm.webp",quality=86,method=5)
def heldin(i,ziel,nur=None):
    n=F[i]['id'];al=szene(i,'',False)[...,3];b=licht(szene(i,'',True),al);A=np.asarray(b).astype(np.float32)
    if not nur or '' in nur:b.save(f'{ziel}/{n}.webp',quality=88,method=5)
    for v in('zu','suess','traurig','frech','leblos'):
        if nur and v not in nur:continue
        a=np.asarray(licht(szene(i,v,True),al)).astype(np.float32);m=(np.abs(a-A)[...,:3].max(-1)>5).astype(np.float32);m[340:]=0;m[:120]=0;m[:,:300]=0;m[:,500:]=0;m=np.clip(gf(maximum_filter(m,9),1.6)*1.25,0,1);Image.fromarray(np.dstack([a[...,:3],a[...,3]*m]).round().astype(np.uint8),'RGBA').save(f'{ziel}/{n}-{v}.webp',quality=90,method=5)
    for v in('','nacht','gold'):
        if not nur or 'arm' in nur:armdatei(i,ziel,v)
    for v in('nacht','gold'):
        if nur and v not in nur:continue
        licht(szene(i,v,True),szene(i,v,False)[...,3]).save(f'{ziel}/{n}-{v}.webp',quality=88,method=5)
if __name__=='__main__':
    from multiprocessing import Pool
    a=[q for q in sys.argv[1:] if not q.startswith('+')];nur=[q[1:] for q in sys.argv[1:] if q.startswith('+')] or None;os.makedirs(a[0],exist_ok=True);ids=[i for i,c in enumerate(F) if not a[1:] or c['id'] in a[1:]]
    with Pool(min(len(ids),os.cpu_count())) as p:p.starmap(heldin,[(i,a[0],nur) for i in ids],1)
