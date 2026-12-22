"""Generate original NekoAI pixel companions. Python 3.9+, Pillow 11.3."""
from catalog import *
from PIL import Image,ImageDraw,ImageFilter,ImageColor
from math import sin,cos,pi
import base64
ink='#27213f'
white='#fff9f3'
gold='#ffcb59'
pink='#ff8da7'
mint='#73f7ea'
violet='#a48dff'
def tone(col,n):
    r,g,b=ImageColor.getrgb(col)
    return (max(0,min(255,r+n)),max(0,min(255,g+n)),max(0,min(255,b+int(n*.55))))
def sprite(i,a,f):
    canvas=Image.new('RGBA',(96,96))
    d=ImageDraw.Draw(canvas)
    c,b=palette[i]
    dark=tone(c,-44)
    high=tone(c,31)
    t=f*pi/4
    s=round(sin(t)*2)
    h=round(cos(t)*2)
    x=48
    y=48
    def p(k,*pts): d.polygon([(x+int(xx),y+int(yy)) for xx,yy in zip(pts[::2],pts[1::2])],k)
    def l(k,w,*pts): d.line([(x+int(xx),y+int(yy)) for xx,yy in zip(pts[::2],pts[1::2])],k,w)
    def r(k,x1,y1,x2,y2,rad=0,o=None):d.rounded_rectangle((x+int(x1),y+int(y1),x+int(x2),y+int(y2)),rad,k,o)
    def e(k,u,v,w,z=None,o=None):
        z=z if z is not None else w
        d.ellipse((x+int(u)-w,y+int(v)-z,x+int(u)+w,y+int(v)+z),k,o)
    def star(k,u,v,w=4):
        p(k,u,v-w,u+1,v-1,u+w,v,u+1,v+1,u,v+w,u-1,v+1,u-w,v,u-1,v-1)
    def heart(u,v):
        p(pink,u-4,v-1,u-2,v-3,u,v-1,u+2,v-3,u+4,v-1,u,v+4)
        l(white,1,u-3,v-1,u-2,v-2)
    walk=a in [1,2,17,19,20,34]
    sit=a in [4,6,22,23,24,25,29,33]
    air=i in [4,7,11,14,21,22,23]
    if air:y-=2
    if walk:y-=abs(h)
    jump=[0,2,5,8,9,8,5,2][f]
    if a in [3,16,27]:y-=jump if a!=16 else 9-jump
    if a==17:y-=f//2
    if a==35:y+=round(18+16*cos(t))
    if a==36:y+=3+s
    if a==33:y+=3
    if sit:y+=3
    if a in [10,11,13,28,30,31,32,40]:y-=abs(s)
    if a in [10,18,26,32,37]:x+=s
    if a in [13,28]:x+=(-1)**f
    if a==34:l(violet,2,-27,25,27,25)
    if a==33:r(violet,-28,16,28,18)
    if a==17:
        for xx in [-17,17]:l('#bc896c',3,xx,-24,xx,27)
        for yy in range(-23,26,11):l('#f8c08a',2,-17,yy+f,17,yy+f)
    if a==36:r('#9999ee',-27,-17,27,-14)
    # Segmented tails and wings
    wave=round(2*sin(t+i*pi/13))
    if i==0:
        p(dark,4,19,17,20,24,16,28,7,26,-2,16,2,13,11)
        p(c,6,17,17,17,23,14,27,5,26,-3,16,2,13,11)
        p(b,16,4,26,-3+wave,27,6,23,4,22,8,19,4)
    if i in (1,9,15,20,24):
        l(ink,7,4,18,18,18,23,13,23,7+wave,20,6+wave)
        l(b if i==24 else c,5,4,18,18,18,23,13,23,7+wave,20,6+wave)
    if i==18:
        for j in range(10):
            e(c,10+j*2-abs(j-6),18-(j*j)//4+wave,6-j//3,o=ink)
        star(gold,23,-4+wave,5)
    if i in (3,7,12,13):
        for z in (-1,1):
            p(white if i==13 else dark,7*z,9,18*z,4,27*z,wave,25*z,10,21*z,9,19*z,15,15*z,13,12*z,17)
            l(b,2,12*z,10,19*z,7,24*z,4+wave)
    if i==20:p(b,6,9,25,5+s,22,10,27,13+s,6,13)
    # Feet and body
    foot=ink if i in (6,10,20) else dark
    if i==10:foot=gold
    if not air and i!=8:
        for z in [-1,1]:
            yy=20-(4 if sit and a!=33 else 0)+(z*s if walk or a in (3,10,16,33) else 0)
            e(foot,z*(7 if sit else 6)+(z*h if walk else 0),yy,4,3,ink)
            l(c,1,z*6-1,yy-1,z*6+1,yy-1)
    if i not in (8,11,21,22,23):
        r(dark,-11,5,11,19 if not sit else 15,6,ink)
        e(c,0,10,10,7)
        e(b,0,13,6,4)
    if i in (0,1,9,15,16,20,24):
        r([pink,mint,gold][i%3],-11,7,11,10,2,ink)
        e(gold,0,11,2,o=ink)
    if i in (2,14,19):
        r(ink,-7,9,7,16,2)
        r(mint if f<6 else pink,-4,11,0,13)
        e(gold,4,12,1)
    if i==4:
        p(c,-11,10,-10,20,-5,17,1,21,6,17,13+wave,20,10,10)
    if i in [5,12,13]:
        p(b,-6,9,6,9,12,18,-12,18)
        p(c,-6,9,0,13,6,9)
        e(gold,0,13,2)
    # Head
    Y=y
    y+= (1 if f in (3,4,5) else 0) + (wave if air else 0)
    if a==4:y+=3
    if a==5:y+=max(4-f,0)
    if a==7:y-=abs(s)
    if a==29:y+=2
    if i in (8,11) and walk:x+=s
    if a==30:y+=s
    if a==11:y-=abs(s)
    if i in (0,1,9,15,24):
        for z in (-1,1):
            top=-23 if i in (0,9) else -20
            if a in [4,12,28]:top+=6
            p(dark,5*z,-11,17*z,top+(wave if z==1 else 0),18*z,0)
            p(c,5*z,-12,16*z,top+(wave if z==1 else 0),17*z,-1)
            p(b if i!=0 else ink,8*z,-11,15*z,top+4,15*z,-6)
            if i==9:p(c,10*z,-7,21*z,-9,18*z,-3,22*z,-1,12*z,5)
    if i in (6,16):
        for z in (-1,1):
            e(b if i==6 else dark,z*13,-12,6,o=ink)
            if i==16:e(pink,z*13,-12,3)
    if i==17:
        for z in (-1,1):
            u=z*8+(wave if z==1 else 0)
            r(c,u-4,-28,u+4,-8,4,ink)
            r(pink,u-2,-25,u+2,-12,2)
    if i in (3,12,18):
        for z in (-1,1):
            p(gold if i!=12 else '#743669',8*z,-11,15*z,-22,16*z,-10)
            if i==12:l(b,2,12*z,-16,15*z,-15)
            if i==18:
                l(gold,3,z*11,-11,z*16,-21,z*15,-25)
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
        d.ellipse((x-8,y-23+wave,x+8,y-21+wave),(0,0,0,0))
    if i in (7,21,22,23):
        p(c,-17,0,-14,-13,-10,-10,-8,-21,-4,-16,3+wave,-27,9,-12,15,-18,16,0)
        if i==22:e(c,-6,-17+wave,3)
        if i==21:p(c,-14,0,-3,19,10+wave,22,7,14,15,2)
        else:e(c,0,8,14,10)
    if i in (8,11) and walk:
        for z in (-1,1):e(dark,z*7+z*h,(17 if i==8 else 21)+z*s,4,2,ink)
    if i==8:
        y+=5+s//2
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
        radius=2 if i==14 else 9 if i in (2,24) else 13
        r(dark,-17,-15,17,8,radius)
        r(c,-17,-16,17,6,radius)
        r(high,-9,-15,8,-14,1)
        if i in (4,10):e(white,0,0,13,8)
        if i in (0,9,3,16,18):
            for z in [-1,1]:p(b if i!=9 else white,0,7,z*13,5,z*19,-3,z*9,0,0,4)
            e(b if i!=9 else white,0,4,6,3)
        if i in (5,12,13):
            r('#ffe3cc',-13,-9,13,6,7)
            p(c,-14,-1,-15,-12,13,-13,15,-1,8,-8,7,-4,2,-8,-4,-4,-4,-7)
            star(white if i!=13 else gold,-12,-8,4)
        if i==20:
            r('#ffd6bc',-13,-6,13,1,3)
            r(b,-16,-11,16,-8)
            star(white,0,-10,3)
        if i in (2,14,19,24,21):
            r(ink,-14,-10,14,5,radius//2)
            l('#534870',2,-11,-6,-8,-8,-4,-8)
            if i!=21:
                for z in (-1,1):r(b,z*18-2,-6,z*18+2,1,1,ink)
        if i==6:
            for z in (-1,1):e(b,z*7,-1,5,5)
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
    # Expression
    eye= (b if i not in (6,19) else mint) if i in (1,2,6,7,14,19,21,24) else ink
    for z in [-1,1]:
        u=z*7+(s if a in (18,37) else 0)
        v=-1-(1 if i==20 else 0)
        if a==4 or a==29 or (a==5 and f<3) or (a==0 and f==6):
            l(eye,2,u-3,v,u-1,v+1,u+2,v)
        elif a in [10,11,15,27,30,32,40]:
            l(eye,2,u-3,v+1,u,v-2,u+3,v+1)
        else:
            e(eye,u,v,3 if a==28 else 2,3)
            e(white,u-1,v-1,1)
            if a in (2,13,19):l(ink,2,u-z*3,v-2,u+z*3,v-5)
        if a==12:r('#70c8ff',u-1,1,u+1,7+z*s,1)
        else:r(pink,u-3 if a==14 else u-2,3,u+3 if a==14 else u+1,4,1)
    if i==10:p(gold,-3,2,3,2,0,5)
    elif a in (7,8,11,16,28,40):e(ink,0,3,2,3 if a==7 else 1+abs(s));e(pink,0,4,1)
    elif a in (12,13):l(ink,1,-2,4,0,2,2,4)
    elif a!=4:l(eye,1,-3,2,-2,3,0,2,2,3,3,2)
    y=Y
    # Forelimbs
    for z in (-1,1):
        u=z*11
        v=13
        if walk:v+=s*z
        if a in (3,10,16,27,28,36):u=z*16;v=5+z*s
        if a==36:v=-14
        if a==17:u=17*z;v=-8+3*s*z
        if a in (15,32) and z==1:u=18+s;v=5+h
        if a in (7,26,29) and z==1:u=4;v=5+s//2
        if a in (8,9,22,23,24,25,39):u=7*z;v=12+s
        if a==12:u=7*z;v=5+s
        if i not in (8,11) or a in [15,32,36,17,26,7,29]:
            l(dark,4,z*8,12,u,v)
            e(c,u,v,3,3,ink)
            e(high,u-1,v-1,1)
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
            l(gold,2,18,-5-4*j,23+f//2,-6-5*j)
    if a==8:
        e('#f9c383',0,9+s,5,o=ink)
        for u,v in [(-2,8),(2,10),(0,12)]:e('#9d5551',u,v+s,1)
        if f>4:e(c,2,6+s,2)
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
        for j in range(2):l('#9182b2',1,-8,13+j*3,-6+f,13+j*3)
        l(gold,3,-4+f,16,5+f,6+h)
        e(ink,-4+f,16,1)
    if a==25:
        r('#858cbc',-11,9,11,18,2,ink)
        r(white,-13,18,13,20,1,ink)
        star(mint if f%2 else white,0,13,3)
    if a==26:
        for j in range(3):e(white,17+4*j,-6-4*j,2 if j==f%3 else 1)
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
        e(white,-20,-2+s,2+f//3)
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
            for j in range(3):e(ink,14+j*4,-17+s,2 if j==f%3 else 1)
    if a==39:
        r('#ffd267',-10,9+s,-3,16+s,1,ink)
        r(white,-7,9+s,8,16+s,1,ink)
        r('#ffc659',-10,12+s,10,20+s,2,ink)
        l(white,1,-7,14+s,0,14+s)
    # Character-specific idle signatures
    if a==0:
        if i in (0,3,4,7,11,13,18,21,22,23):
            star(b,21+wave,-10+s,3 if f%4 else 2)
        elif i in (2,14,19,24):
            for j in range(3):r(mint,19+j*3,-10-(j+f)%4,20+j*3,-9)
        elif i in (5,15,17):heart(-21,-10+wave)
        elif i in (8,10):e(white,20,-4+wave,1+f%3)
        elif i in (6,16):e(b,18,-8+wave,2);l(mint,2,18,-11+wave,21,-14+wave)
        elif i==12:star(gold,-20,-12+s)
        elif i==20:l(b,1,18,-4+wave,22,-9+wave)
    # Anchor body and protect edges when jumping
    box=canvas.getbbox()
    if box[1]<18 and a!=35:
        shifted=Image.new('RGBA',canvas.size)
        shifted.paste(canvas,(0,18-box[1]))
        canvas=shifted
    mask=canvas.getchannel('A').filter(ImageFilter.MaxFilter(3))
    out=Image.new('RGBA',canvas.size,ink)
    out.putalpha(mask)
    out.alpha_composite(canvas)
    return out.crop((16,16,80,80))

def build():
    board=Image.new('RGBA',(320,320),'#282341')
    for i,meta in enumerate(items):
        name=meta['name']
        sheet=Image.new('RGBA',(512,2624))
        for a in range(41):
            for f in range(8):
                frame=sprite(i,a,f)
                sheet.paste(frame,(f*64,a*64))
                if not a+f:board.alpha_composite(frame,(64*(i%5),64*(i//5)))
        file=base/f'Assets/Sprites/{name}.png'
        sheet.save(file)
        folder=base/'Characters'/name
        folder.mkdir(exist_ok=True)
        config=dict(version=1,name=name,personality=meta['personality'],author='NekoAI',license='MIT',columns=8,rows=41,fps=8)
        (folder/'character.json').write_text(json.dumps(dict(**config,asset=f'../../Assets/Sprites/{name}.png'),indent=2,ensure_ascii=False))
        config['asset']='data:image/png;base64,'+base64.b64encode(file.read_bytes()).decode()
        (base/f'CharacterStore/{name}.nekopack').write_text(json.dumps(config,ensure_ascii=False))
    board.resize((960,960),Image.Resampling.NEAREST).save(base/'Assets/Branding/roster.png')
if __name__=='__main__':build()
