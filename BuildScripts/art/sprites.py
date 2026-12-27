"""Original 96px chibi rigs. Each frame is drawn from joints, paths and cel layers."""
from catalog import *
from PIL import Image,ImageDraw,ImageFilter,ImageColor
from math import sin,cos,pi,exp,sqrt
from functools import lru_cache
import base64
ink='#241d38';white='#fffaf2';gold='#ffca56';pink='#ff8da7';mint='#7bf8ec';violet='#ac94ff'
N=24
S=96
@lru_cache(None)
def tone(k,n):
    if isinstance(k,str):k=ImageColor.getrgb(k)
    return tuple(int(max(0,min(255,u+n*m))) for u,m in zip(k,(1,1.14,.6)))
def sprite(i,a,frame):
    canvas=Image.new('RGBA',(S+32,S+32))
    d=ImageDraw.Draw(canvas)
    c,b=palette[i]
    dark=tone(c,-44); shade=tone(c,-21); high=tone(c,31); rim=tone(c,54)
    t=frame*2*pi/N
    f=frame*8/N
    phase=t+i*.72
    s=sin(t)*2;h=cos(t)*2
    x=0;y=0;angle=0;scale=1.48
    def xy(u,v):
        return round(63.5+scale*(x+u-angle*v)),round(64+scale*(y+v+angle*u))
    def pts(coords):return [xy(*j) for j in zip(coords[::2],coords[1::2])]
    def p(k,*v):d.polygon(pts(v),k)
    def l(k,w,*v):d.line(pts(v),k,max(1,round(w*scale)),joint='curve')
    def r(k,x1,y1,x2,y2,rad=0,o=None):
        left,top=xy(x1,y1);right,bottom=xy(x2,y2)
        d.rounded_rectangle((min(left,right),min(top,bottom),max(left,right),max(top,bottom)),round(rad*scale),k,o,width=2)
    def e(k,u,v,w,z=None,o=None):
        a,b=xy(u,v);rx=round(w*scale);ry=round((w if z is None else z)*scale)
        d.ellipse((a-rx,b-ry,a+rx,b+ry),k,o,width=2)
    def star(k,u,v,w=4):
        p(k,u,v-w,u+w*.26,v-.8,u+w,v,u+w*.26,v+.8,u,v+w,u-w*.26,v+.8,u-w,v,u-w*.26,v-.8)
    def heart(u,v):
        p('#ed597e',u-4,v-1,u-2,v-3,u,v-1,u+2,v-3,u+4,v-1,u,v+4)
        l(white,1,u-3,v-1,u-2,v-2)
    def gem(u,v,k,sz=2.5):
        e(ink,u,v,sz+.8);e(tone(k,-36),u,v,sz);e(k,u-.3,v-.55,sz-.65);e(white,u-.75,v-1,.55)
    def petal(u,v,sz=1,k=pink):
        for j in range(5):e(k,u+2*sz*sin(j*2*pi/5),v-2*sz*cos(j*2*pi/5),1.45*sz)
        e(gold,u,v,sz);e(white,u-.45,v-.5,.36)
    def tuft(u,v,z=1):
        p(shade,u,v,u+3*z,v-3,u+4*z,v-1,u+7*z,v-4,u+5*z,v+1,u,v+2)
    def bow(u,v,k):
        for z in [-1,1]:
            p(tone(k,-45),u,v,u+z*5,v-3,u+z*5,v+3,u,v+1)
            p(k,u,v,u+z*4.5,v-2.8,u+z*4,v+1.6,u,v)
            l(white,.65,u+z*3,v-1.6,u+z*4,v-1.6)
        gem(u,v,gold,1.65)
    walk=a in [1,2,17,19,20,34]
    run=a in (2,19,20)
    sit=a in [4,6,22,23,24,25,29,33]
    air=i in [4,7,11,14,21,22,23]
    tech=i in [2,14,19,24]
    wave=2.3*sin(phase-.65)
    # Ground contact, compression, launch, hang time, landing and settling.
    progress=frame/N
    leap=max(0,min(1,(progress-.17)/.62))
    jump=4*leap*(1-leap)*9.4
    load=2.6*(exp(-((progress-.135)/.077)**2)+exp(-((progress-.815)/.076)**2))
    if walk:y-=(1.65 if run else 1.15)*(1-cos(2*t));x+=.9*sin(t)
    if a in (3,27):y+=load-jump
    if a==16:y+=1.8-5.8*(1+cos(t))*.5
    if a==35:y+=14*(1+cos(t))
    if a==36:y+=3+s
    if a==33:y+=2
    if sit:y+=2.6
    if air:y-=1.4+1.9*sin(phase)
    if a in (10,11,13,28,30,31,32,40):y-=1.1*(1-cos(2*t))
    if a in (10,18,26,32,37):x+=s
    if a in (13,28):x+=.7*sin(t*4)
    if a==34:l(violet,2,-27,25,27,25)
    if a==33:r(violet,-28,16,28,18)
    if a==17:
        for xx in [-17,17]:l('#bc896c',3,xx,-24,xx,27)
        for yy in range(-23,26,11):l('#f8c08a',2,-17,yy+sin(t)*3,17,yy+sin(t)*3)
    if a==36:r('#9999ee',-27,-17,27,-14)
    # Articulated tail with travelling motion and distinct tip markings.
    if i in (0,1,9,15,20,24,18):
        bush=i in (0,9); tail=[]
        for j in range(18):
            q=j/17
            u=6+19*sin(q*1.67)+q*q*(1.9*sin(phase-1.7*q)-2.5*q)
            v=16+4*sin(q*pi)-q*q*21+q*3.3*sin(phase-1.45*q)
            width=2.55+4.4*sin(q*pi)-1.9*q**7 if bush else 2.5+sin(q*pi)*.45
            if i==18:width=4.8-3*q;v-=q*4
            tail.append((u,v,width))
        for u,v,w in tail:e(ink,u,v,w+1)
        for j,(u,v,w) in enumerate(tail):
            col=(white if i==9 else b) if bush and j>=13 else (b if i==24 and j>10 else c)
            e(tone(col,-36),u,v,w)
        for j,(u,v,w) in enumerate(tail):
            col=(white if i==9 else b) if bush and j>=13 else (b if i==24 and j>10 else c)
            e(col,u-.45,v-.8,max(.55,w*.87))
        if i in (18,24):
            for u2,v2,w2 in tail[4::4]:l(dark,1,u2-1,v2-1,u2+2,v2+1)
        if bush:
            l(high,1.3,18,13,21,12+wave*.4,22,11+wave*.4)
            u2,v2,w2=tail[13]
            p(b if i==0 else white,u2-w2*.76,v2,u2-2,v2+4,u2,v2+1,u2+2,v2+3,u2+w2*.72,v2)
        if i==18:star(gold,u,v,4)
        if i==1:gem(u,v,gold,1.7)
    if i in (3,7,12,13):
        for z in (-1,1):
            wing=3*sin(phase-.9)
            p(ink,7*z,9,18*z,4,28*z,wing-3,26*z,11,22*z,10,19*z,16,12*z,15)
            p(white if i==13 else dark,7*z,9,18*z,5,27*z,wing-1,25*z,10,21*z,9,19*z,15,15*z,13,12*z,17)
            l(b,1.4,12*z,10,19*z,7,25*z,2+wing)
            l(b,1,19*z,7,20*z,12)
    if i==20:p(b,6,9,25,5+s,22,10,27,13+s,6,13)
    # Feet alternate between a planted stance and a toe-off.
    foot=ink if i in (6,20) else gold if i==10 else dark
    if not air and i!=8:
        for z in [-1,1]:
            lift=max(0,sin(t)*z)
            yy=20.8-(3 if sit and a!=33 else 0)
            if walk:yy-=lift*(5 if run else 3.8)+y
            if a in (3,16,27):yy-=jump*.16
            u=z*(7 if sit else 6.1)+(cos(t)*3.2*z if walk or a==33 else 0)
            e(foot,u,yy,4.7,3.8,ink);e(b if i in [0,16,10] else c,u,yy-.6,3.35,2.1)
            if i in (0,1,9,15,16,17):l(shade,.7,u+1,yy,u+1,yy+1.3)
    y+=.58*sin(phase)
    if i not in (8,11,21,22,23):
        r(dark,-11,4,11,19 if not sit else 16,7,ink)
        e(c,0,10,10,7);e(b,0,13,6.8,4.8);e(tone(b,30),-1,12,4,3)
    if i==4:
        p(c,-11,6,-11,17+wave,-6,15,1,20-wave,6,16,12,18+wave,11,7)
        p('#bce4ff',-10,15+wave,-6,14,2,18-wave,6,14,11,16+wave,12,18+wave,6,16,1,20-wave,-6,15,-11,17+wave)
    if i in (5,12,13):
        p(tone(b,-49),-7,8,7,8,13,19,-13,19)
        p(b,-6,8,6,8,12,17,-12,17);p(c,-7,8,0,15,7,8)
        for k in [-8,-4,4,8]:l(white,.8,k*.7,13,k,17)
    if i in (2,14,19):
        r(ink,-7,10,7,16,2)
        for j in range(3):r(mint,-5+2*j,12+sin(phase-j),-4+2*j,14)
        e(gold,4,13,1)
    if i in (0,1,9,15,16,20,24,3,18,10,17,5,12,13,6):
        scarf=['#e74352','#9261dc',mint,'#ea744f',b,'#cb3c65','#65bc88',b,b,'#4371cd','#ed5555',b,'#783355','#448ddd',b,'#f16a9a','#5ba69d','#c566ae','#e59450',b,b,b,b,b,mint][i]
        if i in (0,9,10,20):
            p(tone(scarf,-36),-7,9,-14,9,-20,11+wave,-17,13+wave,-20,16+wave,-11,14,-6,11)
            l(scarf,1.3,-10,11,-16,12+wave)
        r(ink,-11,6,11,11,2);r(scarf,-10.4,6,10.4,10.4,2)
        l(tone(scarf,39),1,-7,9,5,9)
        if i in (5,6,13,15,17):bow(0,11,scarf)
        else:
            gem(0,11.3,gold,2.5)
            if i in (0,1,15,16):l('#733e49',.8,-1,12,1,12)
    Y=y;X=x
    # Breathing, anticipatory head lead and delayed ear response.
    y+=.72*sin(phase-.38)
    angle=.022*sin(phase-.5)
    if a in (10,15,26,30,32):angle=.13*sin(t-.4)
    if a==4:y+=2;angle=.09
    if a==5:y+=2*(1+cos(t))
    if a==7:y-=1.45*(1-cos(t))
    if a==29:y+=1.6
    if a==30:y+=s*.45
    if a in (18,37):x+=sin(t+.6)*1.3
    if a in (3,27):y+=load*.45
    if a==11:y-=1-cos(2*t)
    if i in (0,1,9,15,24):
        for z in (-1,1):
            twitch=3.4*exp(-((progress-(.28 if z>0 else .44))/.063)**2)
            top=(-23.6 if i in (0,9) else -21.4)+.75*sin(phase+z*.8)+twitch
            if a in [4,12,28]:top+=6
            tip=16.7+twitch*.46
            p(ink,3*z,-11,tip*z,top-1.6,(tip+1.3)*z,top,18*z,1)
            p(shade,4*z,-10,tip*z,top,17.4*z,-1)
            p(c,4*z,-11,tip*z,top,16*z,-3)
            p(dark,8*z,-12,(tip-.9)*z,top+3,15.8*z,-5)
            p(b if i==24 else '#f68c9e',10*z,-11,(tip-1.35)*z,top+5.4,15.2*z,-7)
            p(white if i in [0,9,15] else high,10*z,-10,13*z,-14,13*z,-12,16*z,-14,14*z,-8)
            if i==0:p('#553043',12*z,top+4,tip*z,top,(tip+.3)*z,top+5,15*z,top+3,14*z,top+5)
            if i==9:p(c,10*z,-7,21*z,-9,18*z,-3,22*z,-1,12*z,5)
    if i in (6,16):
        for z in (-1,1):
            e(b if i==6 else dark,z*13,-12,6.4,o=ink)
            e('#ea8296' if i==16 else '#827093',z*13,-12,3.4)
    if i==17:
        for z in (-1,1):
            u=z*8+1.8*sin(phase+.7*z);v=-22+1.3*sin(phase+z)
            l(ink,10,z*7,-10,u,v);e(ink,u,v,5)
            l(c,8,z*7,-10,u,v);e(c,u,v,4)
            l(pink,4,z*7,-10,u,v);e(pink,u,v,2)
    if i in (3,12,18):
        for z in (-1,1):
            p(gold if i!=12 else '#743669',8*z,-11,15*z,-22,16*z,-10)
            if i==12:l(b,2,12*z,-16,15*z,-15)
            if i==18:
                l(gold,3,z*11,-11,z*16,-21,z*15,-22)
                l(gold,3,z*15,-19,z*20,-22)
            if i!=12:p(b,12*z,-6,23*z,-11,18*z,-2)
    if i==19:
        e('#9596c8',0,-4,20,19,ink)
        e(c,0,-5,19,18)
        e(white,-7,-19,4,2)
        r('#8267ae',-20,-4,-16,3,2,ink)
        r('#8267ae',16,-4,20,3,2,ink)
        l(b,2,13,-16,17,-20,17,-24)
        e(b,17,-25,2)
    if i in (2,14):
        l(ink,2,0,-12,0,-19,5+wave,-21)
        e(b,5+wave,-21,3)
    if i==13:
        e(gold,0,-22+wave,10,3)
        e((0,0,0,0),0,-22+wave,7,1.3)
    if i in (7,21,22,23):
        p(c,-17,0,-14,-13,-10,-10,-8,-21,-4,-16,3+wave,-24,9,-12,15,-18,16,0)
        if i==22:e(c,-6,-17+wave,3)
        if i==21:p(c,-14,0,-3,19,10+wave,22,7,14,15,2)
        else:e(c,0,8,14,10)
    if i in (8,11) and walk:
        for z in (-1,1):e(dark,z*7+z*h,(17 if i==8 else 21)+z*s,4,2,ink)
    if i==8:
        y+=5+s*.46
        e(c,0,1,19,14)
        r(dark,-21,2,21,11,5)
        r(c,-20,1,20,8,5)
        e(high,9,-9,5,3)
    elif i==11:
        y+=3
        def sun(k,radius):
            pts=[]
            for j in range(10):
                alpha=pi*j/5
                dist=radius if j%2==0 else .54*radius
                pts+=[dist*sin(alpha),-dist*cos(alpha)]
            p(k,*pts)
        sun(dark,25)
        y-=2
        sun(c,24)
        e(b,-3,-9,2)
    else:
        if i==5:
            for z in (-1,1):
                e(dark,16*z,-6,6,8,ink)
                e(c,16*z,-7,5)

        radius=2 if i==14 else 9 if i in (2,24) else 12
        if tech or i in [20,21]:
            r(dark,-17,-15,17,8,radius)
            r(c,-17,-16,17,6,radius)
            r(high,-11,-15,6,-13,1)
        else:
            e(dark,0,-3,17.8,12.9)
            e(shade,-.4,-4.2,17.3,12.7)
            e(c,-1,-5.7,16.3,11)
            e(high,-3.5,-11,10,4.5)
            e(c,-2,-8,12.6,6)
            l(rim,1,-11,-12,-8,-14,-5,-14)
            e(rim,-3,-14,0.75)
            if i in (0,1,9,15,3,18):
                for z in (-1,1):
                    p(shade,13*z,-5,20*z,-4,18*z,-2,21*z,-1,17*z,3,10*z,5)
                    p(c,13*z,-6,19*z,-4,16*z,-3,19*z,-1,14*z,1,12*z,1)
        if i in (4,10):e(white,0,0,13,8)
        if i in (0,9,3,16,18):
            for z in [-1,1]:p(b if i!=9 else white,0,8,z*10,7,z*16,4,z*20,-1,z*14,0,z*16,-2,z*9,1,0,4)
            e(b if i!=9 else white,0,5,8,3.8)
        if i in (5,12,13):
            e('#f59496',0,-2,14,10);e('#ffe6d4',0,-2,13.4,9)
            p(c,-14,-1,-15,-12,13,-13,15,-1,8,-8,7,-4,2,-8,-4,-4,-4,-7)
            star(white if i!=13 else gold,-12,-8,4)
        if i==20:
            r('#ffd6bc',-13,-6,13,1,3)
            r(b,-16,-11,16,-8)
            star(white,0,-10,3)
        if i in (2,14,19,24,21):
            r('#49406e',-15,-11,15,6,radius//2);r('#1c203c',-14,-10,14,5,radius//2);l('#424669',1.25,4,-9,9,-9,12,-7)
            l('#534870',2,-11,-6,-8,-8,-4,-8)
            if i!=21:
                for z in (-1,1):r(b,z*18-2,-6,z*18+2,1,1,ink)
        if i==6:
            for z in (-1,1):e(b,z*7,-1,5.8,5.2)
        if i==18:
            for z in [-1,1]:l(gold,1,z*4,4,z*13,6,z*19,3,z*23,6+wave)
        if i==23:p(b,-10,3,-8,-10,-4,-6,3,-15,5,-7,10,-8,11,3,0,7)
        if i==22:e(white,7,-11,3,2)
        if i==5:
            for z in (-1,1):
                e('#ffb6cd',z*15,-11,3,3)
                for k in range(5):e(white,z*15+int(3*cos(2*pi*k/5)),-11+int(3*sin(2*pi*k/5)),1)
                e(gold,z*15,-11,1)
        if i==7:star(gold,0,-10,4)
        if i==1:e(gold,0,-10,3);e(c,1,-11,2)
        if i==15:p('#e3d6e0',3,-15,9,-15,6,-9)
        if i==3:
            for xx in [-3,0,3]:e(b,xx,-11+abs(xx)//2,1)
    # Silhouette and costume details unique to each companion.
    if i==0:
        p('#f07239',-4,-15,0,-10,4,-15,2,-14,0,-13,-2,-14)
        p(white,-1.7,-10,0,-12,1.7,-10,0,-7.7)
        for z in (-1,1):
            l('#ffe6ad',1.2,z*5,-7,z*8,-8)
            l('#e35a43',1,z*11,2,z*15,.5)
            l('#e35a43',1,z*11,4,z*14,3)
    if i==1:
        for j in [0,1]:gem(16,-11+j*3,gold,1.3)
        star(gold,-10,-10,1.9);star(white,6,-12,1.45)
    if i in (2,14,19,24):
        for z in (-1,1):
            l(white,.8,z*15,-5,z*15,-2)
            e(b,z*16,3,1)
        if i==2:
            r('#38426c',-6,-16,6,-12,1)
            for u in (-3,0,3):l(mint,1,u,-15,u,-13)
        if i==14:
            for j in [-1,0,1]:r(b,9+3*j,-14,10+3*j,-13)
        if i==19:l('#ffe4b9',1,-13,-13,-10,-15,-7,-15)
        if i==24:star(mint,0,-12,3.5)
    if i==3:
        for u in [-5,0,5]:p(gold,u-2,-14,u,-19+abs(u)*.45,u+2,-14)
        for z in [-1,1]:p(white,3*z,3,5*z,3,4*z,5.5)
    if i==4:
        e('#cde6ff',10,-12,2.4);star(white,10,-12,2.3);bow(-10,-12,'#719fff')
    if i in (5,12,13):
        for z in (-1,1):
            p(shade,12*z,-11,17*z,-7,15*z,8,13*z,5,12*z,9,11*z,1)
            l(high,1.3,14*z,-6,13*z,1)
            e(gold,z*13,6,1)
            l(high,1.3,5*z,-13,9*z,-12)
        if i==5:petal(13,-9,1.3,'#fff8eb');petal(16,-5,.74,'#ffb8cb')
        if i==12:gem(12,-10,gold);star(gold,-6,-12,2)
        if i==13:bow(13,-9,'#73bcff')
    if i==6:
        e(white,0,4,4,2.7)
        l('#45845b',1.6,11,-11,17,-20)
        p('#7ed67d',15,-17,9,-18,8,-22,13,-21)
        p('#4fb16f',15,-16,19,-20,22,-18,19,-16)
    if i==7:star('#ffde81',0,-11,4);star(white,8,-9,1.6)
    if i==8:
        e('#dffff0',-9,-6,3.3,2);e(white,-13,-3,1.2)
        e('#9bf9db',14,5,2);e(white,12,4,.65)
        p('#419e84',-4,-12,0,-18,6,-19,4,-14,0,-12)
        l('#b0fb74',1.5,0,-14,4,-18)
    if i==9:
        p('#9bb4ed',-8,-15,0,-7,8,-15,0,-12);star(white,0,-10,3.4)
    if i==10:
        l('#5679ce',4,-16,-7,-9,-14,9,-14,16,-7)
        for z in (-1,1):e('#dc4558',z*16,-4,3.8,5,ink);e('#ff9662',z*16,-5,2,2.5)
    if i==11:
        l('#fff4ab',1.6,-14,-5,-9,-7,-6,-11)
        star(white,-6,-8,2.1);e(white,0,-15,1.4)
    if i==15:petal(-12,-10,1.4,'#ff91b5');petal(-16,-7,.7,'#ffd3ce')
    if i==16:
        e(b,0,4,6,4)
        l('#aa633f',1,-3,-9,0,-10,4,-9)
        for u in (-2,1):l('#aa633f',1,u,-11,u+1,-8)
    if i==17:bow(10,-13,'#ed7298')
    if i==18:gem(0,-11,'#ff696f');l(gold,1,-6,-8,-3,-10,0,-7,3,-10,6,-8)
    if i==20:
        r('#d4deed',-5,-13,5,-8,1,ink);star('#556893',0,-10.5,2.5)
    if i in [21,22,23]:
        star(white if i==22 else gold,-6,-11,2.4)
        e(b,8+wave,-18,1.9);e(white,8+wave,-18,.6)
    # Multi-tone irises with glints and a partial eyelid during the blink.
    iris=['#ad5428','#b081ef',mint,'#13877d','#5f86d3','#ab466c','#574461','#f265cc','#1c8b87','#3c63ab','#2d598b','#ae5b56','#a32f58','#5286cc',mint,'#4095ae','#794232','#ce5884','#20747a','#fb914d','#553f64','#b49bff','#326ed5','#ae3934',mint][i]
    luminous=tech or i in (1,7,21)
    blink=max(0,1-abs(progress-.75)*13) if a in (0,1,6,8,9,18,21,22,23,24,25,26,34,37,39,40) else 0
    if a==5:blink=max(0,1-progress*2.7)
    for z in (-1,1):
        u=z*(6.6 if i in (5,12,13) else 7.1)+(s*.78 if a in (18,37) else .4*sin(phase))
        v=-1.1-(1 if i==20 else 0)
        eye=iris if luminous else ink
        if a in (4,29) or blink>.85:
            l(eye,1.45,u-2.7,v,u-1.3,v+.9,u+1,v+.9,u+2.7,v)
        elif a in [10,11,15,27,30,32]:
            l(eye,1.7,u-2.7,v+.6,u-.8,v-1.6,u+.9,v-1.6,u+2.7,v+.6)
        else:
            w=3.45 if a==28 or i in (5,12,13) else 2.85
            power=1-blink
            e(eye,u,v,w,3.65*power)
            if luminous:
                e('#262441',u,v-.2,w-.9,2.8*power)
                l(iris,1.1,u-1,v+power,u+1,v+power)
            else:
                e(iris,u,v+1.25*power,w-.7,1.95*power)
                e(ink,u,v-.65,w-.7,2.25*power)
                l(tone(iris,65),.9,u-1,v+2*power,u+1,v+2*power)
            if power>.45:
                e('#ffffff',u-1,v-1.65*power,1.05);e(white,u+1.2,v+power,.56)
            if i in (5,12,13,17):l(ink,1.25,u+z*1.5,v-2,u+z*4.5,v-3.1)
            if a in (2,13,19):l(ink,1.4,u-z*3,v-3,u+z*3,v-5)
        if a==12:r('#70c8ff',u-1,1,u+1,7+z*s,1)
        elif i not in (0,20):
            e('#fb8797' if not tech else '#9c80ea',z*10,3,3 if a==14 else 2,1)
            l('#ffd0b5',.7,z*10-.6,3,z*10,2.5)
        if i in (1,15,17,9):
            for j in (1,3):l('#675778' if i!=1 else '#f7beeb',.65,13*z,j,18*z,j-1+j*.35)
    if i==10:p(gold,-3,2,3,2,0,5)
    elif a in (7,8,11,16,28,40):
        speech=1.6+1.2*sin(3*t+.4*sin(t))
        e(ink,0,3,2,3 if a==7 else speech)
        if speech>1.3:e(pink,0,4,1)
    elif a in (12,13):l(ink,1,-2,4,0,2,2,4)
    elif a!=4:
        if i in (0,1,9,15,16,17,6):p(ink if i!=1 else pink,-1.45,1.1,1.45,1.1,0,2.8)
        l(eye,1,-3,3,-2,4,0,2.8,2,4,3,3)
    angle=0;y=Y;x=X
    # Forelegs follow the opposing leg, with a delayed wrist.
    for z in (-1,1):
        u=z*(11+.45*sin(phase-.73));v=13+.7*sin(phase-.58)
        if walk:u+=z*2.1*cos(t+.45);v+=z*3*sin(t+.45)
        if a in (3,10,16,27,28,36):u=z*15;v=7+z*s-jump*.75
        if a==36:v=-14
        if a==17:u=17*z;v=-8+3*s*z
        if a in (15,32) and z==1:u=17.4+3*sin(2*t);v=3+2.2*cos(t)-1.4*sin(2*t)
        if a in (7,26,29) and z==1:u=4;v=5+s*.5
        if a in (8,9,22,23,24,25,39):u=7*z;v=12+s
        if a==12:u=7*z;v=5+s
        if i not in (8,11) or a in [15,32,36,17,26,7,29]:
            l(ink,5,z*8,13,u,v);l(shade,3.5,z*8,13,u,v)
            e(ink,u,v,3.75,3.8);e(dark,u,v,3,3.15);e(white if i in [0,9,17,4] else c,u-.2,v-.6,2.65,2.45)
            if a in (15,32) and z==1:
                e(pink,u,v+.1,1.24)
                for j in [-1,0,1]:e(pink,u+j*1.64,v-1.55+abs(j)*.7,.5)
            else:e(high,u-.7,v-1.6,.6)
    # Props and effects
    if a in (2,19,20):
        for j in range(3):l(white,1,-29+((f+j)%4),9+j*4,-21+j,9+j*4)
    if a==19:e(gold,23,11+s,3)
    if a==20:
        p(pink,-29,2,-23,-4,-20,1,-17,-3,-18,8,-22,5,-25,9)
    if a in (4,7):
        for j in range(2):
            u,v=17+j*5,-9-j*9-f
            l(white,2,u,v,u+4,v,u,v+5,u+4,v+5)
    if a==5:
        for j in range(3):
            l(gold,2,18,-5-4*j,24+sin(t),-6-5*j)
    if a==8:
        e('#f9c383',0,9+s,5,o=ink)
        for u,v in [(-2,8),(2,10),(0,12)]:e('#9d5551',u,v+s,1)
        if cos(t)<-.5:e(c,2,6+s,2)
    if a==9:
        e(white,5,11+s,3,o=ink)
        r(white,-5,7+s,4,15+s,1,ink)
        l('#a86659',1,-3,8+s,3,8+s)
        l(pink,2,-2,7+s,0,3)
    if a==10:
        l(pink,2,20,1+s,20,-7+s,25,-5+s)
        e(pink,18,1+s,2)
    if a==11:
        for z in (-1,1):
            l(gold,2,z*19,-4,z*(24+abs(s)),-8)
            l(gold,2,z*19,0,z*25,0)
    if a==13:
        for z in (-1,1):l('#f45663',2,14+z*4,-16+s,14+z,-16+s,14+z,-20+s)
    if a in [14,30,32]:heart(20+h,-10+s)
    if a==15:star(gold,24,-3+s,3)
    if a==16:
        for z in (-1,1):l(white,2,20*z,-14-f,20*z,2-f)
    if a==18:p(white,21,-4+s,22,6+s,24,3+s,28,5+s)
    if a==21:
        u=20
        v=16-2*jump
        e(pink,u,v,6,o=ink)
        l(white,2,u-5,v+s,u,v,u+5,v-s)
        e(white,u-2,v-3,1)
    if a in (22,23):
        for z in (-1,1):
            p(violet if a==22 else mint,0,11,z*11,8,z*11,18,0,20)
            p(white,0,10,z*9,8,z*9,16,0,18)
            l(ink,1,z*2,12,z*7,11)
            l(ink,1,z*2,15,z*6,14)
        if a==23:star(gold,20,-7+s)
        else:p('#d9d4f3',0,10,s*3,7,s*3,16,0,18)
    if a==24:
        r(white,-10,11,8,19,0,ink)
        for j in range(2):l('#9182b2',1,-8,13+j*3,-3+3*sin(t),13+j*3)
        l(gold,3,-1+3*sin(t),16,8+3*sin(t),6+h)
        e(ink,-1+3*sin(t),16,1)
    if a==25:
        r('#858cbc',-11,9,11,18,2,ink)
        r(white,-13,18,13,20,1,ink)
        star(mint if int(f)%2 else white,0,13,3)
    if a==26:
        for j in range(3):e(white,17+4*j,-6-4*j,2 if j==int(f/2.67) else 1)
    if a in (27,31):
        if a==31:p(gold,-10,-14+s,-11,-22+s,-5,-18+s,0,-25+s,5,-18+s,11,-22+s,10,-14+s)
        else:
            for j in range(12):e([mint,pink,gold][j%3],(20+j%6*2)*(-1 if j<6 else 1),-20+(j*11+4*f)%40,1)
        star(white,0,-18+s,2)
    if a==28:
        e('#86d7ff',20,-8+s,2,4)
        l(gold,3,-23,-16,-22,-9)
        e(gold,-22,-5,1)
    if a==29:
        e(white,-20,-2+s,2+sin(t))
    if a==30:
        r('#ffdaaf',-10+3*s,-22,9+3*s,-16,3,ink)
        for j in range(3):l('#d59b97',1,-6+3*s+j*4,-16,-6+3*s+j*4,-19)
    if a==32:
        e(mint,-20,-1+s,6,5,ink)
        for z in (-1,1):e(ink,-20+z*2,-1+s,1)
    if a==37:
        e(ink,15,7,5)
        e(mint,15,7,3)
        e(white,14+s//2,6,1)
        l(ink,3,18,10,23,15)
    if a in (38,40):
        r(white,10,-23+s,27,-11+s,4,ink)
        p(white,14,-12+s,12,-7+s,20,-12+s)
        if a==38:
            l(pink,3,18,-21+s,18,-17+s)
            e(pink,18,-14+s,1)
        else:
            for j in range(3):e(ink,14+j*4,-17+s,2 if j==int(f/2.67) else 1)
    if a==39:
        r('#ffd267',-10,9+s,-3,16+s,1,ink)
        r(white,-7,9+s,8,16+s,1,ink)
        r('#ffc659',-10,12+s,10,20+s,2,ink)
        l(white,1,-7,14+s,0,14+s)
    # Character-specific idle signatures
    if a==0:
        if i in (0,3,4,7,11,13,18,21,22,23):
            star(b,22+wave,-10+s,3 if sin(t)>0 else 2)
        elif i in (2,14,19,24):
            for j in range(3):r(mint,20+j*3,-12-2*sin(t-j),21+j*3,-9)
        elif i in (5,15,17):heart(-21,-10+wave)
        elif i in (8,10):e(white,20,-4+wave,1.75+sin(t))
        elif i in (6,16):e(b,18,-8+wave,2);l(mint,2,18,-11+wave,21,-14+wave)
        elif i==12:star(gold,-20,-12+s)
        elif i==20:l(b,1,18,-4+wave,22,-9+wave)
    # Keep the outline within the transparent cell throughout acrobatic poses.
    left,top,right,bottom=canvas.getbbox()
    dx=max(18-left,0)+min(110-right,0)
    dy=max(18-top,0)+min(110-bottom,0)
    if a==35:dy=max(18-top,0)
    if dx or dy:
        corrected=Image.new('RGBA',canvas.size)
        corrected.paste(canvas,(dx,dy));canvas=corrected
    canvas=canvas.crop((16,16,112,112))
    mask=canvas.getchannel('A').filter(ImageFilter.MaxFilter(3))
    out=Image.new('RGBA',canvas.size,ink)
    out.putalpha(mask)
    out.alpha_composite(canvas)
    return out

def build_one(i):
    meta=items[i];name=meta['name']
    sheet=Image.new('RGBA',(S*N,S*41))
    for a in range(41):
        for j in range(N):
            frame=sprite(i,a,j)
            sheet.paste(frame,(j*S,a*S))
    file=base/f'Assets/Sprites/{name}.png'

    sheet.save(file,compress_level=7)
    for folder,w in [('Portraits',S),('Idle',N*S)]:
        path=base/'Assets'/folder
        path.mkdir(exist_ok=True)
        sheet.crop((0,0,w,S)).save(path/f'{name}.png')
    folder=base/'Characters'/name
    folder.mkdir(exist_ok=True)
    config=dict(version=1,name=name,personality=meta['personality'],author='NekoAI',license='MIT',columns=N,rows=41,fps=20)
    (folder/'character.json').write_text(json.dumps(dict(**config,asset=f'../../Assets/Sprites/{name}.png'),indent=2,ensure_ascii=False))
    config['asset']='data:image/png;base64,'+base64.b64encode(file.read_bytes()).decode()
    (base/f'CharacterStore/{name}.nekopack').write_text(json.dumps(config,ensure_ascii=False))
    print(name,file.stat().st_size,flush=True)
def board():
    result=Image.new('RGBA',(S*5,S*5),'#282341')
    for i in range(25):result.alpha_composite(sprite(i,0,0),(S*(i%5),S*(i//5)))
    result.resize((960,960),Image.Resampling.NEAREST).save(base/'Assets/Branding/roster.png')
if __name__=='__main__':
    import sys
    board()
    if 'preview' not in sys.argv:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=4) as pool:list(pool.map(build_one,range(25)))
