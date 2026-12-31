"""Dorf: python3 tools/dorf.py img [land|bau|monster|figuren] [id ...]
bau-NAME.webp Gebäude, geruest.webp, mon-NAME.webp Monster, dorf.jpg Landschaft (2000x900),
ID[-nacht|-gold]-dorf.webp Heldin zum Laufen und Bauen (Aufbau siehe figur)"""
import sys,os,math,random,re
import numpy as np,skia
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import heldin as h
from heldin import path,pt,lg,rg,mix,linie,weich,stoff,metall,stein,blume,stern,glut,band,ranke,bz,feder
h.C.update(G=('#6a3c14','#f0b840','#fff0b0'),gem='#3fc8ff',INK='#2a1420',lip='#c0566a',leder='#7a4a2c')
R=random.Random(1)
def leinwand(w,hh,s,f,ox=None,oy=None,licht=True,gr=None):
    """f zeichnet mit Boden bei y=0 und Mitte bei x=0"""
    bild=[]
    for schatten in((0,1) if licht else (1,)):
        R.seed(5);random.seed(5);sf=skia.Surface(int(w*s*2),int(hh*s*2));h.k=sf.getCanvas();h.k.clear(0);h.k.scale(s*2,s*2);h.k.translate(w/2 if ox is None else ox,hh-14 if oy is None else oy);f();bild.append(sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32)/255)
    return h.licht(bild[-1],bild[0][...,3],gr or (int(w*s),int(hh*s)))
def P(*q):return 'M'+'L'.join(f'{a:.2f} {b:.2f}' for a,b in q)+'Z'
def kante(d,c='#2a1420',w=1.3):h.k.drawPath(path(d),pt(c,1,w))
def clip(d):h.k.save();h.k.clipPath(path(d),True)
def schatten(d,x0,x1,a=.45):h.k.drawPath(path(d),pt('#fff',a,sh=lg(x0,0,x1,0,('#1a0a30',0.),('#1a0a30',1.))))
def mauer(d,x0,y0,x1,y1,c='#a8a0a8',g=11):
    h.k.drawPath(path(d),pt(mix(c,'#1a1024',.55)));clip(d);y=y1;r=0
    while y>y0:
        x=x0-(r%2)*g*.8
        while x<x1:
            w=g*R.uniform(1.2,2.1);q=mix(c,R.choice(('#ffffff','#5a4a6a','#c8a080')),R.uniform(0,.28));rr=skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x+.5,y-g+.5,x+w-.5,y-.5),2.6,2.6);h.k.drawRRect(rr,pt('#fff',sh=lg(x,y-g,x+w*.5,y,mix(q,'#ffffff',.3),q,mix(q,'#1a1024',.3))));linie(f'M{x+2} {y-g+1.8}H{x+w-3}','#ffffff',.6,.4)
            for _ in range(3):h.k.drawCircle(x+R.uniform(1,w-1),y-R.uniform(1,g-1),R.uniform(.2,.6),pt('#1a1024',.3))
            x+=w
        y-=g;r+=1
    schatten(d,x0+(x1-x0)*.45,x1);h.k.restore();kante(d)
def bretter(d,x0,y0,x1,y1,c='#a8703c',b=9,quer=False):
    h.k.drawPath(path(d),pt(c));clip(d);n=int(((y1-y0) if quer else (x1-x0))/b)+1
    for i in range(n):
        q=mix(c,R.choice(('#ffffff','#2a1008')),R.uniform(0,.2))
        if quer:y=y0+i*b;h.k.drawRect(skia.Rect.MakeLTRB(x0,y,x1,y+b),pt('#fff',sh=lg(0,y,0,y+b,mix(q,'#ffffff',.18),q,mix(q,'#2a1008',.35))));linie(f'M{x0} {y}H{x1}','#2a1008',.9,.75);[linie(f'M{x} {y+R.uniform(2,b-2)}q'.replace('q','Q')+f'{x+12} {y+R.uniform(1,b-1)} {x+R.uniform(16,34)} {y+R.uniform(2,b-2)}','#2a1008',.35,.45) for x in np.arange(x0,x1,17)]
        else:x=x0+i*b;h.k.drawRect(skia.Rect.MakeLTRB(x,y0,x+b,y1),pt('#fff',sh=lg(x,0,x+b,0,mix(q,'#ffffff',.18),q,mix(q,'#2a1008',.35))));linie(f'M{x} {y0}V{y1}','#2a1008',.9,.75);[linie(f'M{x+R.uniform(2,b-2)} {y}Q{x+R.uniform(1,b-1)} {y+12} {x+R.uniform(2,b-2)} {y+R.uniform(16,32)}','#2a1008',.35,.45) for y in np.arange(y0,y1,17)]
    schatten(d,x0+(x1-x0)*.45,x1);h.k.restore();kante(d)
def balken(x0,y0,x1,y1,w=6,c='#6a3c22'):
    l=math.hypot(x1-x0,y1-y0);h.k.save();h.k.translate(x0,y0);h.k.rotate(math.degrees(math.atan2(y1-y0,x1-x0)));rr=skia.Rect.MakeLTRB(-w*.2,-w/2,l+w*.2,w/2);h.k.drawRect(rr,pt('#fff',sh=lg(0,-w/2,0,w/2,mix(c,'#ffffff',.35),c,mix(c,'#1a0808',.45))));[linie(f'M{l*R.uniform(0,.4)} {R.uniform(-w*.35,w*.35)}H{l*R.uniform(.5,1)}','#1a0808',.35,.5) for _ in range(5)];h.k.drawRect(rr,pt('#2a1420',1,.9));h.k.restore()
def dach(d,x0,y0,x1,y1,c='#c8503a',g=9):
    """Ziegel in Reihen, unten vor oben"""
    h.k.drawPath(path(d),pt(mix(c,'#1a0820',.5)));clip(d);y=y0-g;r=0
    rows=int((y1-y0)/(g*.72))+2
    for r in range(rows):
        y=y0+r*g*.72
        x=x0-g+(r%2)*g*.5
        while x<x1+g:
            q=mix(c,R.choice(('#ffffff','#3a1030','#ffb070')),R.uniform(0,.24));p=path(f'M{x} {y-g*.5}H{x+g}V{y+g*.35}C{x+g} {y+g*.95} {x} {y+g*.95} {x} {y+g*.35}Z');h.k.drawPath(p,pt('#fff',sh=lg(x,y-g*.4,x+g*.4,y+g*.9,mix(q,'#1a0820',.35),q,mix(q,'#ffffff',.28))));h.k.drawPath(p,pt(mix(c,'#1a0820',.7),.9,.5));x+=g
    schatten(d,x0+(x1-x0)*.5,x1,.4);h.k.restore();kante(d,w=1.6)
def giebel(x,y,b,hh,c,ueb=9,g=9):
    """Satteldach von vorn"""
    d=P((x-b/2-ueb,y),(x,y-hh),(x+b/2+ueb,y),(x+b/2+ueb-7,y+6),(x,y-hh+11),(x-b/2-ueb+7,y+6));dach(d,x-b/2-ueb,y-hh,x+b/2+ueb,y+6,c,g)
def fenster(x,y,w,hh,bogen=False,laden=None):
    d=f'M{x-w/2} {y}V{y-hh}'+(f'C{x-w/2} {y-hh-w*.7} {x+w/2} {y-hh-w*.7} {x+w/2} {y-hh}' if bogen else f'H{x+w/2}')+f'V{y}Z';h.k.drawPath(path(d),pt('#4a2a1a',1,5));h.k.drawPath(path(d),pt('#fff',sh=rg(x,y-hh*.45,hh*.9,'#fff6c0','#ffc84a','#d8742a')));linie(f'M{x} {y}V{y-hh-(w*.45 if bogen else 0)}M{x-w/2} {y-hh*.5}H{x+w/2}','#4a2a1a',1.5);weich(f'M{x-w*.4} {y-hh*.55}L{x-w*.4} {y-hh}H{x}Z','#ffffff',.6,.7);balken(x-w/2-3,y+2.5,x+w/2+3,y+2.5,4)
    if laden:
        for s in(-1,1):
            q=x+s*(w/2+2.5);bretter(P((q,y),(q+s*w*.45,y),(q+s*w*.45,y-hh),(q,y-hh)) if s>0 else P((q-w*.45,y),(q,y),(q,y-hh),(q-w*.45,y-hh)),min(q,q+s*w*.45),y-hh,max(q,q+s*w*.45),y,laden,4)
def tuer(x,y,w,hh,c='#8a5030'):
    d=f'M{x-w/2} {y}V{y-hh+w*.4}C{x-w/2} {y-hh-w*.12} {x+w/2} {y-hh-w*.12} {x+w/2} {y-hh+w*.4}V{y}Z';h.k.drawPath(path(d),pt('#3a2018',1,6));bretter(d,x-w/2,y-hh-4,x+w/2,y,c,5);[metall(f'M{x-w/2+1} {y-hh*q}H{x+w*.15}',1.3,('#1a1420','#5a5a70','#b0b0c8')) for q in(.25,.68)];stein(x+w*.3,y-hh*.42,1.3)
def busch(x,y,q,c='#4a9a3c',bl=None):
    for i in range(46):
        a=R.uniform(0,6.28);r=q*math.sqrt(R.random());X,Y=x+r*math.cos(a)*1.25,y-q*.6+r*.65*math.sin(a);t=(Y-(y-q*1.2))/(q*1.3);cc=mix(mix(c,'#ffffaa',.3),mix(c,'#0a2030',.55),min(1,max(0,t+R.uniform(-.2,.2))));h.k.save();h.k.translate(X,Y);h.k.rotate(R.uniform(0,360));h.k.drawPath(path(f'M0 0C{q*.1} {-q*.16} {q*.3} {-q*.16} {q*.4} 0C{q*.3} {q*.14} {q*.1} {q*.14} 0 0Z'),pt(cc));linie(f'M{q*.04} 0H{q*.34}',mix(cc,'#ffffff',.4),.3,.6);h.k.restore()
    if bl:[blume(x+R.uniform(-q,q),y-R.uniform(.2,1.1)*q,q*.17,c2,5,R.random()*6) for c2 in bl]
def fuss(w):h.k.drawOval(skia.Rect.MakeLTRB(-w/2,-7,w/2,9),pt('#1a1030',.32,bl=3))
def gras(x0,x1,n=26):
    for _ in range(n):x=R.uniform(x0,x1);linie(f'M{x} 4Q{x+R.uniform(-2,2)} -2 {x+R.uniform(-5,5)} {-R.uniform(4,11)}',R.choice(('#4a8a34','#7ab84a','#35702c')),1.1)
def flagge(x,y,l,c,s=1):
    balken(x,y,x,y-l,2.6,'#8a5a34');d=f'M{x} {y-l+2}C{x+s*9} {y-l-3} {x+s*16} {y-l+7} {x+s*27} {y-l+3}L{x+s*21} {y-l+10}L{x+s*27} {y-l+17}C{x+s*16} {y-l+21} {x+s*9} {y-l+11} {x} {y-l+16}Z';stoff(d,c,w=.8);h.k.drawCircle(x,y-l-1,2.4,pt('#f0b840'))
# ------------------------------------------------ Gebäude (Name, Breite, Höhe)
def feuer():
    fuss(120);glut(0,-22,58,'#ff8a2a',.6)
    for i in range(13):a=i*math.tau/13;x,y=38*math.cos(a),11*math.sin(a);d=f'M{x-8} {y}C{x-8} {y-10} {x+8} {y-10} {x+8} {y}C{x+7} {y+5} {x-7} {y+5} {x-8} {y}Z';stoff(d,'#948a98',w=.9)
    for a in((-26,3,22,-14),(26,3,-22,-14),(-4,6,6,-22)):balken(*a,8,'#7a4426')
    for d,c in(('M0 2C-24 -4 -26 -26 -12 -42C-13 -32 -8 -28 -5 -32C-7 -50 4 -60 6 -78C14 -62 25 -48 20 -28C24 -31 25 -36 24 -41C33 -22 24 -2 0 2Z',('#ff3a1a','#ff8a1e','#ffc93a')),('M0 0C-15 -4 -17 -20 -8 -30C-6 -23 -1 -24 0 -29C0 -42 5 -48 7 -56C12 -42 20 -34 16 -18C15 -6 10 -1 0 0Z',('#ff9a1e','#ffd23a','#fff2a0')),('M0 -1C-7 -4 -7 -14 -2 -20C1 -16 3 -22 4 -30C10 -20 10 -5 0 -1Z',('#ffe46a','#fff8c8','#ffffff'))):h.k.drawPath(path(d),pt('#fff',sh=lg(0,-78,0,2,*c)))
    for s in(-1,1):balken(s*78,4,s*50,8,13,'#8a5a34')
def huette():
    fuss(210);bretter(P((-66,0),(-66,-74),(0,-128),(66,-74),(66,0)),-66,-130,66,0,'#b07a44',11);[balken(x,2,x,-76,9) for x in(-66,66)];h.k.drawPath(path(P((-66,-74),(0,-128),(66,-74),(66,-60),(0,-114),(-66,-60))),pt('#1a0a30',.4,bl=2))
    c='#d8a848'
    for s in(-1,1):
        x=lambda v:s*v;d=P((0,-152),(x(96),-62),(x(88),-48),(0,-128));h.k.drawPath(path(d),pt(mix(c,'#3a1a08',.4)));
        for r in range(8):
            for i in range(26):t=(i+R.random())/26;yy=-152+90*t;xx=96*t;l=R.uniform(9,16);o=r*3.3;linie(f'M{x(xx-o*.55)} {yy+o}L{x(xx-o*.55+R.uniform(2,6))} {yy+o+l}',mix(c,R.choice(('#fff2b0','#7a4414','#ffffff')),R.uniform(0,.45)),1.5)
    balken(-20,-160,20,-140,6);balken(20,-160,-20,-140,6);tuer(-22,0,32,56);fenster(30,-24,24,22,laden='#3a8a9a');busch(-86,4,16,bl=['#ff8ab0','#fff0c0','#ffd24a']);busch(82,5,14);gras(-100,100)
def brunnen():
    fuss(130);mauer('M-46 -34C-46 -26 46 -26 46 -34V0C46 12 -46 12 -46 0Z',-48,-36,48,12,'#a8a4b4',10);h.k.drawOval(skia.Rect.MakeLTRB(-50,-46,50,-24),pt('#8a8698'));h.k.drawOval(skia.Rect.MakeLTRB(-50,-46,50,-24),pt('#2a1420',1,1.2));h.k.drawOval(skia.Rect.MakeLTRB(-40,-42,40,-27),pt('#fff',sh=lg(0,-42,0,-27,'#0e3a5a','#3ac0e0')));linie('M-22 -33Q-8 -36 6 -33','#d0faff',1.2,.8)
    for x in(-42,42):balken(x,-34,x,-104,7)
    balken(-44,-84,44,-84,6,'#8a5a34');linie('M0 -84V-56','#e8d0a0',1.6);bretter('M-10 -58H10L8 -42H-8Z',-10,-58,10,-42,'#a8703c',4);metall('M-10 -54H10',1);metall('M44 -84H56V-74',2,('#1a1420','#6a6a80','#c0c0d8'));giebel(0,-100,92,42,'#3a8a9a',10,8);gras(-60,60,18);busch(56,6,10,bl=['#fff0f4','#ff9ac0'])
def garten():
    fuss(220)
    for r in range(3):
        y=-30+r*17;h.k.drawPath(path(f'M-84 {y}C-84 {y-9} 84 {y-9} 84 {y}C84 {y+8} -84 {y+8} -84 {y}Z'),pt('#fff',sh=lg(0,y-8,0,y+8,'#8a5a38','#4a2a1c')))
        for i in range(8):
            x=-74+i*21
            if r==0:busch(x,y+1,8,'#5aa83c');[h.k.drawCircle(x+R.uniform(-7,7),y-R.uniform(3,12),2.3,pt('#fff',sh=rg(x,y-9,7,'#ff9a8a','#e0302a'))) for _ in range(3)]
            elif r==1:linie(f'M{x} {y}V{y-20}','#4a8a34',1.7);blume(x,y-22,7,['#ff8ab0','#ffd24a','#c08aff','#fff0f4'][i%4],7,i)
            else:h.k.drawOval(skia.Rect.MakeLTRB(x-8,y-13,x+8,y+2),pt('#fff',sh=rg(x-3,y-9,12,'#ffc070','#f0801a','#a8480e')));[linie(f'M{x+q} {y-12}Q{x+q*1.7} {y-5} {x+q} {y+1}','#a8480e',.7,.8) for q in(-3.5,0,3.5)];linie(f'M{x} {y-12}L{x+2} {y-17}','#4a8a34',1.8)
    for x in range(-98,100,14):bretter(P((x-4,12),(x-4,-14),(x,-20),(x+4,-14),(x+4,12)),x-4,-20,x+4,12,'#f0e0c4',9)
    balken(-102,-6,102,-6,3.6,'#e0cca8');balken(-102,5,102,5,3.6,'#e0cca8')
    balken(64,-30,64,-92,4);balken(46,-72,82,-72,4);stoff('M50 -78C56 -82 72 -82 78 -78L76 -52H52Z','#3a7ac0',w=.8);h.k.drawCircle(64,-90,9,pt('#f4dca8'));h.k.drawCircle(64,-90,9,pt('#2a1420',1,.9));[h.k.drawCircle(64+s*3,-91,1.1,pt('#2a1420')) for s in(-1,1)];linie('M60 -86Q64 -83 68 -86','#2a1420',.8);stoff('M50 -95Q64 -102 78 -95L72 -98C72 -110 56 -110 56 -98Z','#d8a848',w=.8)
def turm():
    fuss(150);mauer(P((-44,2),(-36,-170),(36,-170),(44,2)),-46,-172,46,2,'#a49cb0',12);bretter(P((-52,-168),(-52,-196),(52,-196),(52,-168)),-52,-196,52,-168,'#9a6436',9)
    for x in range(-46,50,23):balken(x,-170,x,-240 if abs(x)>40 else -196,6)
    balken(-52,-198,52,-198,5);giebel(0,-236,96,56,'#8a3aa8',12,9);tuer(0,2,28,48);[fenster(0,y,13,18,True) for y in(-76,-122)];flagge(0,-288,30,'#ff5a4a');h.k.drawOval(skia.Rect.MakeLTRB(-13,-226,13,-202),pt('#fff',sh=lg(-13,-226,13,-202,'#ffe9a8','#e0a02a','#7a4a14')));linie('M0 -236V-226','#5a3a1a',2);glut(38,-212,16,'#ffb84a',.7);h.k.drawCircle(38,-212,3.6,pt('#fff2b0'));gras(-66,66);busch(-54,5,13)
def markt():
    fuss(190);balken(-70,2,-70,-94,6);balken(70,2,70,-94,6);bretter(P((-76,2),(-76,-34),(76,-34),(76,2)),-76,-34,76,2,'#b07a44',10,True)
    for i,(c1,c2) in enumerate((('#ff9a8a','#d8302a'),('#ffe08a','#f0a01a'),('#c8f08a','#5aa82a'),('#e8b0ff','#8a3ac0'))):
        x=-54+i*36;stoff(P((x-16,-34),(x-13,-46),(x+13,-46),(x+16,-34)),'#c89a5a',w=.9)
        for a in range(9):X,Y=x-10+(a%5)*5,-46-(a//5)*5;h.k.drawCircle(X,Y,3.6,pt('#fff',sh=rg(X-1,Y-1.4,4.4,c1,c2)));h.k.drawCircle(X,Y,3.6,pt('#2a1420',.8,.4))
    n=10;w=176/n
    for i in range(n):
        x=-88+i*w;c=('#ff6b57','#fff4e0')[i%2];x2=-70+i*140/n;d=f'M{x2} -122H{x2+140/n}L{x+w} -88C{x+w} -76 {x} -76 {x} -88Z';stoff(d,c,w=.9,verlauf=.2)
    balken(-74,-122,74,-122,5);[ (h.k.drawCircle(x,-68,5,pt('#fff',sh=rg(x,-69,6,'#fffbe0','#ffc040'))),h.k.drawCircle(x,-68,5,pt('#5a3010',1,.7)),linie(f'M{x} -80V-73','#5a3010',.8),glut(x,-68,14,'#ffc84a',.5)) for x in(-48,48)];gras(-90,90,18)
def haus():
    fuss(230);mauer(P((-78,2),(-78,-26),(78,-26),(78,2)),-80,-28,80,2,'#a8a0a0',10);d=P((-78,-26),(-78,-112),(0,-180),(78,-112),(78,-26));h.k.drawPath(path(d),pt('#fff',sh=lg(-78,-150,78,-20,'#fff6e2','#f0dcb8','#c8a888')));clip(d);schatten(d,0,78,.35);h.k.restore();kante(d)
    for a in((-78,-26,78,-26),(-78,-70,78,-70),(-78,-112,78,-112),(-78,-26,-78,-112),(78,-26,78,-112),(-26,-26,-26,-112),(26,-26,26,-112),(-78,-70,-52,-112),(78,-70,52,-112),(0,-112,0,-172),(-40,-112,-20,-150),(40,-112,20,-150)):balken(*a,6.4)
    h.k.drawPath(path(P((-78,-112),(0,-180),(78,-112),(78,-98),(0,-164),(-78,-98))),pt('#1a0a30',.35,bl=3));mauer(P((40,-150),(40,-208),(62,-208),(62,-132)),40,-208,62,-130,'#b0785a',7);giebel(0,-104,156,96,'#c8503a',13,10);tuer(0,0,30,58,'#3a8a7a');fenster(-52,-34,22,26,laden='#4a9a6a');fenster(52,-34,22,26,laden='#4a9a6a');fenster(-14,-120,13,18);fenster(14,-120,13,18);[blume(-52+s*i*6,-28,4.4,c) for i,c in enumerate(('#ff8ab0','#ffd24a','#ff6a5a')) for s in(-1,1)];busch(-92,5,16,bl=['#ff9ac0','#fff0f4']);busch(94,5,15);gras(-104,104)
def schmiede():
    fuss(230);mauer(P((-86,2),(-86,-94),(20,-94),(20,2)),-88,-96,22,2,'#8a8694',12);mauer(P((-66,-90),(-60,-190),(-26,-190),(-20,-90)),-68,-192,-18,-90,'#7a7080',10);[h.k.drawOval(skia.Rect.MakeLTRB(-50+i*7,-214-i*19,-24+i*14,-194-i*17),pt('#d8d0e0',.42-.1*i,bl=4)) for i in range(3)]
    glut(-34,-26,60,'#ff7a1a',.7);d='M-60 2V-34C-60 -58 -8 -58 -8 -34V2Z';h.k.drawPath(path(d),pt('#fff',sh=rg(-34,-4,50,'#fff2a0','#ff9a1e','#c8301a','#2a0c10')));h.k.drawPath(path(d),pt('#4a4250',1,5));
    for x in(20,88):balken(x,2,x,-88,8)
    dach(P((-98,-88),(-78,-126),(76,-126),(102,-82),(98,-74)),-98,-128,102,-74,'#4a5a88',10);balken(-98,-84,100,-78,5)
    bretter(P((40,2),(40,-16),(66,-16),(66,2)),40,-16,66,2,'#7a4a2c',7);d='M30 -38C40 -36 40 -40 48 -40H78V-34C70 -33 66 -28 66 -24L72 -16H36L44 -25C42 -30 36 -30 30 -38Z';stoff(d,'#6a7088',w=1,verlauf=.5);linie('M48 -39H77','#ffffff',1.3,.8);balken(54,-44,78,-60,3.4,'#a8703c');stoff(P((46,-52),(58,-46),(53,-36),(41,-42)),'#a4afc4',w=.9);[stern(60+R.uniform(-14,14),-44-R.uniform(0,20),R.uniform(.8,2),'#ffd24a') for _ in range(8)];gras(-100,100)
def muehle():
    fuss(170);mauer(P((-56,2),(-52,-40),(52,-40),(56,2)),-58,-42,58,2,'#a8a0a8',11);d=P((-50,-40),(-34,-168),(34,-168),(50,-40));h.k.drawPath(path(d),pt('#fff',sh=lg(-50,0,50,0,'#fff8e8','#f0e0c4','#b89a90')));clip(d);[linie(f'M{R.uniform(-48,40)} {y}h'.replace('h','L')+f'{R.uniform(-30,50)} {y+R.uniform(-1,1)}','#a88a78',.5,.35) for y in range(-165,-40,5)];h.k.restore();kante(d);[balken(s*50,-40,s*34,-168,5) for s in(-1,1)];dach('M-44 -164C-40 -196 -14 -214 0 -218C14 -214 40 -196 44 -164Z',-46,-220,46,-164,'#3a7ac0',9);balken(-44,-164,44,-164,5);tuer(0,2,30,52);fenster(0,-78,18,22,True);fenster(0,-128,14,16,True);busch(-62,5,14,bl=['#ffd24a','#fff0f4']);gras(-76,76);h.k.drawCircle(0,-172,9,pt('#5a3418'));stein(0,-172,4)
def fluegel():
    for a in range(4):
        h.k.save();h.k.rotate(a*90+20);balken(0,0,0,-104,5,'#8a5a34');d=P((3,-22),(30,-26),(30,-102),(3,-102));h.k.drawPath(path(d),pt('#fff',.96,sh=lg(3,-60,30,-60,'#ffffff','#ffe8d0')));[linie(f'M3 {y}H30','#8a5a34',1.4) for y in range(-102,-20,16)];linie('M16 -102V-24M30 -102V-26','#8a5a34',1.4);kante(d,w=1);h.k.restore()
    h.k.drawCircle(0,0,8,pt('#5a3418'));stein(0,0,4)
def statue():
    fuss(120);mauer(P((-42,4),(-42,-12),(42,-12),(42,4)),-42,-12,42,4,'#b8b0c0',8);mauer(P((-30,-12),(-30,-46),(30,-46),(30,-12)),-30,-46,30,-12,'#c8c0d0',11);c='#e0a83a'
    stoff('M-13 -46C-17 -66 -12 -84 -8 -92C-12 -98 -10 -112 0 -113C10 -112 12 -98 8 -92C12 -84 17 -66 13 -46Z',c,0,[('M4 -110C10 -96 14 -70 12 -46H4C8 -66 6 -90 2 -100Z',-1,.5,1.2),('M-8 -90C-12 -76 -13 -60 -11 -48H-7C-9 -64 -7 -78 -4 -90Z',1,.7,1.2)],w=1.1);stoff('M-8 -88C-18 -86 -24 -94 -26 -112L-20 -113C-18 -102 -14 -98 -8 -98Z',c,w=1);stoff('M8 -88C16 -84 22 -76 20 -62L14 -62C15 -72 12 -76 6 -80Z',c,w=1);k=h.k;k.save();k.translate(-23,-124);k.scale(.55,.55);p=path('M-3 60V-48L0 -56L3 -48V60Z');k.drawPath(p,pt('#fff',sh=lg(-3,0,3,0,'#ffffff','#ffe08a','#b8781a')));k.drawPath(p,pt('#5a3010',1,1.4));k.restore();h.k.drawCircle(0,-102,9,pt('#fff',sh=rg(-3,-105,12,'#fff6c8',c,'#9a6014')));stein(0,-29,6);[stern(x,y,2,'#fff6c8') for x,y in((-34,-150),(20,-118),(30,-84))];glut(0,-86,60,'#ffd84a',.22);busch(-48,8,10,bl=['#ff8ab0','#ffd24a']);busch(48,8,10,bl=['#c08aff','#fff0f4']);gras(-54,54,14)
def taverne():
    fuss(260);mauer(P((-96,2),(-96,-60),(96,-60),(96,2)),-98,-62,98,2,'#b09a88',12);d=P((-104,-60),(-104,-120),(104,-120),(104,-60));h.k.drawPath(path(d),pt('#fff',sh=lg(-104,-120,104,-60,'#ffeccc','#e8cca0','#b08a78')));kante(d);[balken(*a,6.4) for a in((-104,-60,104,-60),(-104,-120,104,-120),*((x,-60,x,-120) for x in(-104,-62,-20,20,62,104)),(-104,-60,-62,-120),(104,-60,62,-120))]
    [fenster(x,-74,20,24,laden='#a84a3a') for x in(-41,41)];fenster(0,-74,18,26,True);dach(P((-120,-114),(-88,-186),(88,-186),(120,-114)),-120,-186,120,-114,'#7a4ab0',11);h.k.save();h.k.translate(0,-118);[ (bretter(P((x-16,0),(x-16,-22),(x,-40),(x+16,-22),(x+16,0)),x-16,-40,x+16,0,'#c8a070',6),fenster(x,-6,11,14),giebel(x,-18,34,24,'#7a4ab0',5,6)) for x in(-46,46)];h.k.restore();tuer(0,2,40,54,'#a84a3a');[fenster(x,-14,24,24) for x in(-60,60)];balken(78,-66,116,-66,4);linie('M92 -66V-58M110 -66V-58','#3a2018',1);bretter(P((86,-36),(86,-58),(116,-58),(116,-36)),86,-58,116,-36,'#a8703c',30);h.k.drawPath(path('M96 -53H106V-40H96Z'),pt('#ffc84a'));linie('M106 -51C111 -51 111 -43 106 -43','#fff2c0',1.6);weich('M95 -53C95 -57 107 -57 107 -53Z','#ffffff',1,.3);kante('M96 -53H106V-40H96Z',w=.8)
    [stoff(f'M{x-11} 4C{x-14} -6 {x-14} -16 {x-11} -26H{x+11}C{x+14} -16 {x+14} -6 {x+11} 4Z','#a8703c',w=1) or [metall(f'M{x-12.5} {y}H{x+12.5}',1.2,('#1a1420','#6a6a80','#c0c0d8')) for y in(-20,-2)] for x in(-108,)];gras(-120,120)
def schloss():
    fuss(400)
    def t(x,b,y,c,dh=70,f=None):
        mauer(P((x-b,2),(x-b,y),(x+b,y),(x+b,2)),x-b,y,x+b,2,'#d8cee0',13);mauer(P((x-b-6,y+16),(x-b-6,y),(x+b+6,y),(x+b+6,y+16)),x-b-6,y,x+b+6,y+16,'#c4b8d0',8);dach(P((x-b-10,y),(x,y-dh),(x+b+10,y)),x-b-10,y-dh,x+b+10,y,c,9);flagge(x,y-dh+4,24,f or '#ffd43b')
        for q in range(int(-y/62)):fenster(x,-40-q*62,13,20,True)
    t(-52,24,-206,'#e0609a',80);t(52,24,-206,'#e0609a',80);t(0,30,-250,'#8a4ae0',96,'#ff5a8a');mauer(P((-150,2),(-150,-96),(150,-96),(150,2)),-152,-98,152,2,'#cfc4d8',13)
    for i in range(16):x=-150+i*20;mauer(P((x,-94),(x,-110),(x+11,-110),(x+11,-94)),x,-110,x+11,-94,'#cfc4d8',8)
    t(-150,30,-140,'#8a4ae0',74);t(150,30,-140,'#8a4ae0',74);h.k.drawPath(path('M-32 2V-44C-32 -84 32 -84 32 -44V2Z'),pt('#6a5a78',1,8));tuer(0,2,56,74,'#7a4426');[fenster(x,-36,17,28,True) for x in(-86,86)];[stoff(f'M{x-9} -90H{x+9}V-50L{x} -42L{x-9} -50Z','#c0305a',w=.9) or stein(x,-70,3.4) for x in(-58,58)];stein(0,-90,6);[busch(x,6,15,bl=['#ff8ab0','#ffd24a','#fff0f4']) for x in(-104,-66,66,104)];gras(-180,180,40)
def geruest():
    for x in(-90,-32,32,90):balken(x,2,x,-190,6,'#c89050')
    for y in(-50,-110,-170):balken(-98,y,98,y,5,'#b07838');bretter(P((-98,y+3),(-98,y-4),(98,y-4),(98,y+3)),-98,y-4,98,y+3,'#d8a868',7,True)
    for a in((-90,-50,-32,-110),(32,-110,90,-50),(-32,2,32,-50),(-32,-170,32,-110)):balken(*a,3.6,'#a86c30')
    for x in(-90,-32,32,90):
        for y in(-50,-110,-170):[linie(f'M{x-5} {y-4+q}L{x+5} {y+q}','#f4e0b0',1.1) for q in(-1,2)]
def holz():
    fuss(130)
    for r,n in((0,5),(1,4),(2,3)):
        for i in range(n):x,y=(-44+r*11)+i*22,-9-r*18;h.k.drawCircle(x,y,10.6,pt('#fff',sh=rg(x-2,y-3,12,'#ffe6b8','#d8a060','#8a5428')));[h.k.drawCircle(x,y,q,pt('#8a5428',.7,.8)) for q in(3,5.7,8.2)];h.k.drawCircle(x,y,10.6,pt('#4a2816',1,2.4))
    [stoff(f'M{x-12} 4L{x-14} -7L{x-3} -13L{x+10} -10L{x+13} 4Z','#a49cb0',w=1) for x in(62,80)];gras(-70,90,16)
BAU={'feuer':(feuer,200,120),'huette':(huette,240,185),'brunnen':(brunnen,160,170),'garten':(garten,240,140),'turm':(turm,180,350),'markt':(markt,210,150),'haus':(haus,250,235),'schmiede':(schmiede,250,260),'muehle':(muehle,190,250),'statue':(statue,150,190),'taverne':(taverne,280,215),'schloss':(schloss,420,400),'geruest':(geruest,220,215),'holz':(holz,200,80)}
# ------------------------------------------------ Monster
def auge(x,y,r,c='#ffd23a',bx=0,by=0,boese=0):
    k=h.k;k.drawCircle(x,y,r,pt('#ffffff'));k.drawCircle(x,y,r,pt('#1a0a20',1,r*.16));k.drawCircle(x+bx,y+by,r*.62,pt('#fff',sh=rg(x+bx,y+by+r*.2,r*.7,mix(c,'#ffffff',.5),c,mix(c,'#1a0a20',.6))));k.drawCircle(x+bx,y+by,r*.3,pt('#12061a'));k.drawCircle(x+bx-r*.25,y+by-r*.28,r*.17,pt('#ffffff'))
    if boese:k.drawPath(path(f'M{x-r*1.15} {y-r*(.25+boese*.7)}L{x+r*1.15} {y-r*(.25-boese*.7)}'),pt('#1a0a20',1,r*.42))
def maul(x,y,w,hh,z=5):
    d=f'M{x-w} {y}Q{x} {y+hh*.3} {x+w} {y}Q{x+w*.7} {y+hh} {x} {y+hh}Q{x-w*.7} {y+hh} {x-w} {y}Z';h.k.drawPath(path(d),pt('#fff',sh=lg(0,y,0,y+hh,'#3a0a20','#8a1a3a')));clip(d);h.k.drawOval(skia.Rect.MakeLTRB(x-w*.5,y+hh*.6,x+w*.5,y+hh*1.4),pt('#f0697a'))
    for i in range(z):q=x-w+(i+.5)*2*w/z;h.k.drawPath(path(f'M{q-w/z} {y-1}L{q} {y+hh*.45}L{q+w/z} {y-1}Z'),pt('#fffbe8'))
    h.k.restore();kante(d,'#1a0a20',1.4)
def schleim():
    fuss(110);d='M-48 0C-56 -22 -44 -62 0 -70C44 -62 56 -22 48 0C38 8 -38 8 -48 0Z';h.k.drawPath(path(d),pt('#fff',.93,sh=rg(-12,-44,74,'#d8ffb0','#6ad04a','#1a7a4a')));clip(d);[h.k.drawCircle(R.uniform(-38,38),R.uniform(-52,0),R.uniform(1.500,5),pt('#eaffd0',.5,.8)) for _ in range(16)];weich('M-34 -42C-28 -58 -12 -63 0 -62C-14 -56 -26 -48 -30 -34Z','#ffffff',.85,1.4);weich('M20 -60C46 -40 50 -10 36 8H60V-70Z','#0a4a4a',.5,5);h.k.restore();kante(d,'#0a4a34',2);auge(-15,-36,9.500,'#ffb82a',-2,1,.5);auge(15,-36,9.500,'#ffb82a',-2,1,-.5);maul(-1,-21,15,13)
def krabbe():
    fuss(130)
    for s in(-1,1):
        for i in range(3):linie(f'M{s*30} {-22+i*3}Q{s*(52+i*3)} {-36+i*10} {s*(52-i*7)} {2+i}','#6a1420',7);linie(f'M{s*30} {-22+i*3}Q{s*(52+i*3)} {-36+i*10} {s*(52-i*7)} {2+i}','#e8503a',4.6)
        linie(f'M{s*34} -32Q{s*58} -40 {s*52} -58','#6a1420',9);linie(f'M{s*34} -32Q{s*58} -40 {s*52} -58','#f0644a',6.4);stoff(f'M{s*52} -54C{s*30} -64 {s*32} -92 {s*50} -98C{s*46} -86 {s*50} -78 {s*56} -76C{s*58} -84 {s*62} -92 {s*70} -94C{s*80} -76 {s*70} -56 {s*52} -54Z','#ff6a4a',0,[(f'M{s*44} -66C{s*38} -76 {s*42} -88 {s*47} -92C{s*42} -84 {s*46} -72 {s*50} -66Z',1,.8,1)],w=1.6)
    stoff('M-44 -20C-46 -48 -20 -56 0 -56C20 -56 46 -48 44 -20C36 -2 -36 -2 -44 -20Z','#f0583c',0,[('M-34 -32C-26 -48 -8 -51 4 -50C-12 -46 -24 -38 -28 -26Z',1,.7,1.5)],w=1.8);[h.k.drawCircle(R.uniform(-30,30),R.uniform(-46,-14),R.uniform(1,2.6),pt('#ffb090',.7)) for _ in range(14)]
    for s in(-1,1):linie(f'M{s*13} -50V-66','#6a1420',5);linie(f'M{s*13} -50V-66','#f0644a',3);auge(s*13,-70,8.500,'#4ad0ff',-1.5,1,-s*.5)
    maul(0,-28,16,13,6)
def fleder():
    for s in(-1,1):
        d=f'M{s*14} -48C{s*30} -84 {s*60} -92 {s*82} -84C{s*78} -72 {s*82} -60 {s*76} -50C{s*66} -58 {s*58} -50 {s*54} -40C{s*46} -50 {s*36} -44 {s*32} -32C{s*26} -40 {s*20} -40 {s*14} -36Z';stoff(d,'#5a34a4',w=1.7,verlauf=.5);[linie(f'M{s*16} -48Q{s*50} -84 {s*x} {y}','#c0a0ff',1.4,.6) for x,y in((80,-82),(75,-52),(54,-42))]
    stoff('M-22 -46C-24 -66 -12 -74 0 -74C12 -74 24 -66 22 -46C20 -26 8 -18 0 -18C-8 -18 -20 -26 -22 -46Z','#7a4ad0',0,[('M-12 -40C-10 -26 10 -26 12 -40C8 -46 -8 -46 -12 -40Z',1,.35,1.5)],w=1.7);[stoff(f'M{s*7} -70L{s*19} -92L{s*21} -62Z','#7a4ad0',w=1.5) or weich(f'M{s*11} -70L{s*18} -84L{s*18} -65Z','#ffa0d0',.8,.8) for s in(-1,1)];auge(-9,-54,7.4,'#ff4a5a',-1,.8,.6);auge(9,-54,7.4,'#ff4a5a',-1,.8,-.6);maul(0,-41,9,9,4)
def pilz():
    fuss(100);stoff('M-24 2C-30 -14 -24 -34 -18 -42H18C24 -34 30 -14 24 2C14 8 -14 8 -24 2Z','#f4e2c4',w=1.7);[stoff(f'M{s*14} 2C{s*12} 9 {s*30} 9 {s*28} 1Z','#c89a70',w=1.4) for s in(-1,1)];stoff('M-54 -38C-54 -78 -22 -96 0 -96C22 -96 54 -78 54 -38C38 -28 -38 -28 -54 -38Z','#b03ac0',0,[('M-42 -50C-36 -76 -14 -87 2 -87C-16 -80 -30 -66 -32 -48Z',1,.65,2)],w=1.8);[h.k.drawOval(skia.Rect.MakeLTRB(x-q,y-q*.8,x+q,y+q*.8),pt('#ffe8ff')) or h.k.drawOval(skia.Rect.MakeLTRB(x-q,y-q*.8,x+q,y+q*.8),pt('#5a1a6a',.6,.8)) for x,y,q in((-28,-56,8),(4,-76,9),(32,-56,7.500),(4,-46,6),(-10,-88,4),(24,-80,4.500))];auge(-10,-24,7,'#8aff4a',-1,.6,.6);auge(10,-24,7,'#8aff4a',-1,.6,-.6);maul(0,-12,10,9,4)
def golem():
    fuss(230);c='#7a7088'
    def fels(d,q=c):stoff(d,q,w=2.4,verlauf=.55)
    for s in(-1,1):fels(f'M{s*16} -56L{s*56} -58L{s*62} -4L{s*50} 6H{s*20}L{s*12} -6Z');fels(f'M{s*62} -168L{s*96} -152L{s*108} -112L{s*92} -98L{s*66} -112Z');fels(f'M{s*72} -100L{s*106} -108L{s*120} -56L{s*112} -26L{s*82} -22L{s*70} -48Z',mix(c,'#ffffff',.08));linie(f'M{s*84} -90L{s*92} -66L{s*86} -46','#ff8a2a',3,.95);linie(f'M{s*84} -90L{s*92} -66L{s*86} -46','#fff0a0',1.2)
    fels('M-66 -166L-24 -182H30L68 -164L74 -104L52 -50L0 -40L-54 -50L-74 -104Z');[weich(d,'#ffffff',.35,1.5) for d in('M-58 -160L-22 -176L10 -176L-40 -146Z','M-68 -106L-58 -150L-50 -110Z')];glut(0,-104,48,'#ff7a1a',.7);d='M0 -132L22 -108L10 -76L-12 -80L-22 -106Z';h.k.drawPath(path(d),pt('#fff',sh=rg(0,-104,30,'#fffbd0','#ffb02a','#e0401a')));kante(d,'#3a1420',2);[linie(q,'#ff8a2a',2.6,.9) for q in('M22 -108L48 -122L58 -146','M-22 -106L-46 -96L-58 -70','M10 -76L24 -58','M-12 -132L-24 -156')]
    fels('M-34 -176L-38 -208L-16 -228H20L40 -206L34 -174L0 -164Z',mix(c,'#ffffff',.1));[busch(x,y,q,'#5a9a4a') for x,y,q in((-50,-166,14),(54,-160,12),(4,-222,13))];[glut(s*15,-198,11,'#ffb02a',.9) or h.k.drawPath(path(f'M{s*6} -196L{s*25} -206L{s*23} -192Z'),pt('#fff6b0')) for s in(-1,1)];maul(0,-186,17,13,6)
def krake():
    fuss(240)
    for i,(a,b,cx) in enumerate(((-34,-112,-92),(34,112,92),(-26,-78,-70),(26,78,70),(-14,-40,-52),(14,40,52))):
        f=[(a,-60),(cx*1.1,-30+i*3),(b*1.05,-2),(b*1.12,-34-(i%2)*16-(24 if i<2 else 0))];p=band(f,lambda t:15*(1-t)**.7+3,40);stoff(p,'#2a8a9a',w=2.2,verlauf=.4);[h.k.drawCircle(*bz(f,t),4.6*(1-t)+1.2,pt('#b8f4e8')) or h.k.drawCircle(*bz(f,t),4.6*(1-t)+1.2,pt('#0a4a5a',.7,.8)) for t in[q/9 for q in range(2,9)]]
    stoff('M-56 -56C-78 -96 -76 -190 0 -198C76 -190 78 -96 56 -56C40 -36 -40 -36 -56 -56Z','#2aa0a8',0,[('M-46 -100C-54 -150 -30 -182 4 -188C-20 -172 -34 -140 -30 -100Z',1,.65,3)],w=2.5);[h.k.drawCircle(R.uniform(-48,48),R.uniform(-184,-130),R.uniform(2,6),pt('#a0f0e0',.4)) for _ in range(16)];auge(-23,-102,18,'#ffd23a',-3,2,.5);auge(23,-102,18,'#ffd23a',-3,2,-.5);maul(0,-76,25,24,7);p=path('M-34 -186L-40 -222L-18 -204L0 -232L18 -204L40 -222L34 -186Q0 -200 -34 -186Z');h.k.drawPath(p,pt('#fff',sh=lg(-40,-230,40,-186,'#fff0b0','#f0b840','#8a5414')));h.k.drawPath(p,pt('#4a2a10',1,2));stein(0,-203,4.500,'#ff4a5a')
MON={'schleim':(schleim,130,90),'krabbe':(krabbe,180,125),'fleder':(fleder,190,115),'pilz':(pilz,130,120),'golem':(golem,270,265),'krake':(krake,290,260)}
# ------------------------------------------------ Heldinnen fürs Dorf
# Streifen 1000x420 (1,3 je Einheit): 0 Figur ohne Beine (200x322), 260 dieselbe ohne den Arm auf der Hüfte,
# 520/600 linkes/rechtes Bein (Hüfte bei 30|8), 680/800 Unterarm mit Hammer / offener Hand (Ellbogen bei 46|84)
FA=1.3
def bein(s,c,gold=False):
    H,D,L=h.C['HT'],h.C['HS'],h.C['HL'];ink=h.C['INK'];q=lambda d:h.sp(re.sub(r'(-?[\d.]+)H(-?[\d.]+)',r'\1L\2 \1',d),s)
    d=q('M67.500 186C65 215 69 250 74 272C71 292 77 312 80 330H95C96 312 98 292 96 272C99 250 100.500 220 100 186Z');h.k.drawPath(path(d),pt('#fff',sh=lg(*(66,0,101,0) if s<0 else (99,0,134,0),mix(H,L,.35),H,mix(H,D,.5))));clip(d);linie(q('M80 200C78 230 82 256 84 270'),L,5,.45,2.4);linie(q('M79 274C82 277.500 89 277.500 93 274'),D,1.2,.45,1);h.k.restore();h.k.drawPath(path(d),pt(ink,1,.6))
    stoff(q('M71.500 288C76 291 93 291 97.500 288C97 304 96.500 318 97 330C98 337 97 342 94 342.500H74C69 342.500 69.500 336 74 331C76 318 72.500 304 71.500 288Z'),c,0,[(q('M77 294C78 310 79 322 78 332L82 333C83 318 82 304 81 294Z'),1,.55,1)],w=.7);metall(q('M71 288.500Q84 292.500 98 288.500'),1.5);linie(q('M71 339.500H97'),'#1a0a10',2,.7);stein(84 if s<0 else 116,297,1.6)
def hammerarm(astra,hammer,sc):
    def f():
        h.k.scale(sc,sc);h.unterarm(astra);h.k.translate(0,-34);h.k.scale(1.2,1.2);h.k.translate(0,34)
        if hammer:balken(-15,-41.5,24,-41.5,3.6,'#a8703c');stoff('M20 -52L31 -52L32 -31L20 -31Z','#a4afc4',w=.8,verlauf=.5);metall('M20.500 -48H31.500',.8);metall('M20.500 -35H31.500',.8)
        h.hand('faust' if hammer else 'offen')
    return leinwand(92,98,FA,f,46,84)
def figur(i,v,z):
    n=h.F[i]['id'];aus=Image.new('RGBA',(1000,420));K=h.K
    def teil(ohne):
        h.HOCH=322;h.DORF=True;a=[h.szene(i,v,q,ohne) for q in(False,True)];h.HOCH=292;h.DORF=False;return h.licht(a[1],a[0][...,3],(260,419))
    if n!='astra':
        aus.paste(teil(False),(0,0));aus.paste(teil(True),(260,0));C=h.C;schuh='#d8a030' if C['top']=='armor' and v=='gold' else mix(C['b'],'#1a0a18',.35) if C['bot'] in('gown','sarong') else '#6a3a24';sc=.9;ast=None
    beine=lambda s:leinwand(60,160,FA,lambda:(h.k.scale(.9,.9),h.k.translate(-84 if s<0 else -116,-195),bein(s,schuh)),30,8)
    aus.paste(beine(-1),(520,0));aus.paste(beine(1),(600,0));aus.paste(hammerarm(ast,True,sc),(680,0));aus.paste(hammerarm(ast,False,sc),(800,0));aus.save(f"{z}/{n}{'-'+v if v else ''}-dorf.webp",quality=88,method=5)
def astra(v,z):
    """Astra kommt aus dem fertigen Bild: Kleid nach unten verlängert, Saum gerundet, Stiefel dazu"""
    s='-'+v if v else '';b=Image.open(f'{z}/astra{s}.webp').convert('RGBA');ar=Image.open(f'{z}/astra{s}-arm.webp').convert('RGBA');o=b.copy();o.paste(ar.crop((1642,4,1914,316)),(164,476));aus=Image.new('RGBA',(1000,420))
    for nr,im in enumerate((b,o)):
        im=im.resize((234,342),3);O=im.crop((0,0,234,216));U=im.crop((0,216,234,342)).resize((234,190),3);g=Image.new('RGBA',(260,419));a=np.array(U).astype(np.float32);x=(np.arange(234)-117)/90;gr=182-16*x**2;y=np.arange(190)[:,None];a[...,3]*=np.clip(gr[None]-y,0,1);stab=slice(176,190);a[:,stab,3]=np.array(U)[:,stab,3];g.paste(O,(13,0));g.paste(Image.fromarray(a.astype(np.uint8),'RGBA'),(13,216));aus.paste(g,(260*nr,0))
    h.farben(next(c for c in h.F if c['id']=='sira'),'');h.C.update(HT='#efbd9c',HS='#cf8570',HL='#ffe8d6',SL='#a85444',INK='#5a2a3c',nail='#6fb8f0',G=('#6a3c14','#f0b840','#fff0b0'),cuff='',top='',gem='#5fe4fa');f=h.ASTRA[v]
    for q,s_ in((520,-1),(600,1)):aus.paste(leinwand(60,160,FA,lambda:(h.k.scale(.9,.9),h.k.translate(-84 if s_<0 else -116,-195),bein(s_,f[0])),30,8),(q,0))
    aus.paste(hammerarm(f,True,.9),(680,0));aus.paste(hammerarm(f,False,.9),(800,0));aus.save(f'{z}/astra{s}-dorf.webp',quality=88,method=5)
# ------------------------------------------------ Landschaft
def land(z):
    import szene as S,tempfile
    from scipy.ndimage import gaussian_filter as gf
    d=tempfile.mkdtemp();S.palme=lambda *a:None;S.strand(d);q=np.asarray(Image.open(d+'/strand.jpg').resize((2000,1111),3)).astype(np.float32)/255;W,H=2000,900;im=np.zeros((H,W,3),np.float32);hz=290;im[:hz]=q[622-hz:622];ys=622+(np.arange(130)/130)**1.2*200
    im[hz:hz+130]=q[ys.astype(int)];y,x=np.mgrid[0:H,0:W].astype(np.float32);n=S.fbm(H,W,9,14,6,3);n2=S.fbm(H,W,60,60,4,5);n3=S.fbm(H,W,3,6,3,11);ufer=372+16*np.sin(x/190+.6)+9*np.sin(x/71)+14*(n3-.5);t=np.clip((y-ufer)/(H-372),0,1)
    c=lambda s:np.array([int(s[i:i+2],16)/255 for i in(1,3,5)],np.float32);sand=c('#ecc994')*(.86+.28*n2[...,None]);g=c('#b8c85a')*(1-t[...,None]**.5)+c('#4a9040')*t[...,None]**.5;g=g*(.62+.42*n[...,None]+.34*n2[...,None]);g=g*(1-.12*(n3[...,None]>.5))
    weg=lambda yy,b,s:np.exp(-(np.abs(y-(yy+16*np.sin(x/230+s)+20*(n3-.5)))/b)**4)
    p=np.maximum(weg(640,36,0),weg(862,30,2)*.9)
    for X in(300,860,1330,1700):p=np.maximum(p,np.exp(-(np.abs(x-(X+18*np.sin(y/40)))/27)**4)*(y>640)*(y<865))
    p=np.clip((p-.35-(n2-.5)*.9)*3.2,0,1)[...,None];erde=c('#d8a874')*(.7+.36*n2[...,None]+.2*n[...,None]);g=g*(1-p)+erde*p
    m=np.clip((y-ufer)/1.5,0,1)[...,None];m2=np.clip((y-ufer-22-26*n2)/10,0,1)[...,None];im=im*(1-m)+(sand*(1-m2)+g*m2)*m
    li=np.exp(-((x-900)/900)**2)*np.exp(-((y-330)/330)**2);im=im*(1+.0*li[...,None])+li[...,None]*c('#ff9a5a')*.16*m;im[...]*=(1-.22*np.clip((y-760)/140,0,1))[...,None]
    a=(np.clip(np.dstack([im,np.ones((H,W))]),0,1)*255).astype(np.uint8);sf=skia.Surface(W,H);k=h.k=sf.getCanvas();k.drawImage(skia.Image.fromarray(a.copy(),skia.kRGBA_8888_ColorType),0,0);R.seed(9);p=p[...,0];u=ufer[0]
    def baum(X,Y,s):
        k.save();k.translate(X,Y);k.scale(s,s);k.drawOval(skia.Rect.MakeLTRB(-56,-8,66,12),pt('#1a2040',.35,bl=5));stoff('M-9 2C-5 -20 -6 -40 -10 -56H12C6 -38 7 -18 13 2Z','#7a4a30',w=1.2);[busch(a,b,q,cc) for a,b,q,cc in((-26,-44,30,'#3a8a44'),(28,-46,30,'#2f7a40'),(0,-72,36,'#4a9a48'),(-6,-50,30,'#56a84c'))];k.restore()
    def tanne(X,Y,s):
        k.save();k.translate(X,Y);k.scale(s,s);k.drawOval(skia.Rect.MakeLTRB(-40,-6,48,9),pt('#1a2040',.35,bl=4));stoff('M-6 2V-22H6V2Z','#6a4028',w=1)
        for j in range(5):b=44-j*8;yy=-14-j*25;stoff(f'M0 {yy-44}C{b*.4} {yy-18} {b*.8} {yy-6} {b} {yy}C{b*.6} {yy+7} {b*.4} {yy} {b*.2} {yy+8}C0 {yy+2} {-b*.2} {yy+8} {-b*.3} {yy+3}C{-b*.6} {yy+8} {-b*.8} {yy+3} {-b} {yy}C{-b*.8} {yy-6} {-b*.4} {yy-18} 0 {yy-44}Z',mix('#2f7a50','#8ac070',j*.07),w=1)
        k.restore()
    B=[]
    for _ in range(9000):
        X,Y=R.uniform(0,W),R.uniform(400,900);i=min(H-1,int(Y)),int(X)
        if Y>u[i[1]]+42 and p[i]<.3:B.append((Y,X))
    for Y,X in sorted(B):l=4+9*(Y-400)/500*R.uniform(.6,1.3);linie(f'M{X} {Y}Q{X+R.uniform(-1,1)} {Y-l*.6} {X+R.uniform(-4,4)} {Y-l}',R.choice(('#5a9a3a','#8ac050','#3a7a34','#a8cc5a')),.7+(Y-400)/700,.75)
    for _ in range(330):
        X,Y=R.uniform(0,W),R.uniform(430,892);i=min(H-1,int(Y)),int(X)
        if Y>u[i[1]]+50 and p[i]<.05:blume(X,Y,1.6+3.4*(Y-400)/500,R.choice(('#fff4f8','#ffd24a','#ff8ab0','#c8a0ff','#ff7a5a')),5,R.random()*6)
    for _ in range(90):
        X,Y=R.uniform(0,W),R.uniform(600,890);q=R.uniform(2,6)
        if p[min(H-1,int(Y)),int(X)]>.5:k.drawOval(skia.Rect.MakeLTRB(X-q,Y-q*.6,X+q,Y+q*.6),pt('#fff',sh=lg(X-q,Y-q,X+q,Y+q,'#fff0dc','#a08a88')));k.drawOval(skia.Rect.MakeLTRB(X-q,Y-q*.6,X+q,Y+q*.6),pt('#5a3a3a',.6,.6))
    bs=[(tanne,X+R.uniform(-9,9),436+R.uniform(0,16),R.uniform(.5,.72)) for X in(24,74,120,318,560,596,1212,1452,1690,1986)]+[(baum,X,446+R.uniform(0,12),R.uniform(.55,.75)) for X in(180,350,640,1180,1420,1500,1960)];[f(X,Y,s) for f,X,Y,s in sorted(bs,key=lambda q:q[2])]
    [(k.save(),k.translate(X,Y),busch(0,0,q,'#4a9a44',R.sample(['#ff8ab0','#ffd24a','#fff0f4','#c08aff'],2)),k.restore()) for X,Y,q in((30,760,26),(66,772,18),(1970,800,24),(1010,900,20),(380,742,14),(1900,560,16),(690,760,15),(1310,750,14))]
    Image.fromarray(sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3]).save(f'{z}/dorf.jpg',quality=86,optimize=True)
def arbeit(a):
    art,n,z=a
    if art=='land':land(z)
    elif art=='bau':f,w,hh=BAU[n];leinwand(w,hh,1.4,f).save(f'{z}/bau-{n}.webp',quality=88,method=5)
    elif art=='fluegel':leinwand(230,230,1.4,fluegel,115,115).save(f'{z}/bau-fluegel.webp',quality=88,method=5)
    elif art=='monster':f,w,hh=MON[n];leinwand(w,hh,1.4,f).save(f'{z}/mon-{n}.webp',quality=88,method=5)
    elif n[0]=='astra':astra(n[1],z)
    else:figur(next(i for i,c in enumerate(h.F) if c['id']==n[0]),n[1],z)
if __name__=='__main__':
    from multiprocessing import Pool
    z=sys.argv[1];w=sys.argv[2:3];ids=sys.argv[3:];J=[]
    if not w or 'land' in w:J.append(('land','',z))
    if not w or 'bau' in w:J+=[('bau',n,z) for n in BAU if not ids or n in ids]+[('fluegel','',z)]
    if not w or 'monster' in w:J+=[('monster',n,z) for n in MON if not ids or n in ids]
    if not w or 'figuren' in w:J+=[('figuren',(n,v),z) for n in [c['id'] for c in h.F]+['astra'] if not ids or n in ids for v in('','nacht','gold')]
    with Pool(min(len(J),os.cpu_count())) as p:p.map(arbeit,J,1)
