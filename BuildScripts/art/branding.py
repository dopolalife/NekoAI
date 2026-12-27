"""Generate NekoAI key art and animation preview."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,random,wave,struct
from catalog import base,items
root=base/'Assets'
target=root/'Branding'
sheets=[Image.open(root/f'Sprites/{meta["name"]}.png') for meta in items]
def scene():
    rng=random.Random(222)
    sky=Image.new('RGB',(400,210))
    d=ImageDraw.Draw(sky)
    for y in range(210):
        h=min(1,y/164)
        d.line((0,y,400,y),(29+int(130*h*h),24+int(74*h*h),70+int(150*h*h)))
    for i in range(220):
        x,y=rng.randint(0,399),rng.randint(0,148)
        color=rng.choice(['#9587ed','#998aee','#7563cd','#ccbdff'])
        d.point((x,y),color)
        if i%18==0:
            d.line((x-1,y,x+1,y),color)
            d.line((x,y-1,x,y+1),color)
    d.ellipse((265,20,344,99),'#ffe3bd')
    for j in range(11):
        x,y=rng.randint(218,383),rng.randint(76,125)
        for k in range(4):
            w=rng.randint(11,58)
            d.rectangle((x-w//2,y+k,x+w//2,y+k+1),'#a18ae3')
    for j in range(2):
        x=-10
        color=['#6352ab','#3a3272'][j]
        while x<400:
            y=rng.randint(93+j*22,144+j*7)
            w=rng.randint(8,27)
            d.rectangle((x,y,x+w,177),color)
            d.rectangle((x+3,y-3,x+7,y),color)
            if rng.random()<.3:d.line((x+3,y-13,x+3,y),color)
            for k in range(x+2,x+w-2,4):
                for v in range(y+3,164,5):
                    if rng.random()<.55:d.rectangle((k,v,k+1,v+2),rng.choice(['#a791f9','#9783ce','#ffa6b9','#ffc78d']))
            x+=w+1
    d.rectangle((0,173,399,209),'#241f4b')
    d.rectangle((0,172,399,175),'#c3abff')
    d.rectangle((0,176,399,178),'#7560bb')
    for j in [182,196]:
        for x in range(-10 if j==182 else 10,400,40):
            d.rectangle((x,j,x+37,j+10),'#312859')
    return sky
def paste(img,i,a,f,x,y):
    tile=sheets[i].crop((96*f,96*a,96*(f+1),96*(a+1))).resize((64,64),0)
    img.paste(tile,(x,y),tile)
def wordmark(img):
    # Hand-built pixel lettering
    letters=['10001110011010110011100011000110001','00000000000111010001111111000001111','10000100001001010100110001010010010','00000000000111010001100011000101110','01110100011000111111100011000110001','11111001000010000100001000010011111']
    d=ImageDraw.Draw(img)
    for i,letter in enumerate(letters):
        for j,c in enumerate(letter):
            if c=='1':
                x=29+30*i+5*(j%5)
                y=40+5*(j//5)
                d.rectangle((x,y,x+4,y+4),'#f8f6ff' if i<4 else '#79f7e3')
def frame(t):
    img=scene()
    wordmark(img)
    for j,(i,action) in enumerate([(0,15),(1,4),(2,25),(5,23),(15,27),(3,3),(4,10)]):
        paste(img,i,action,(t+j)%24,-2+j*56,118-(7 if i==4 else 0))
    paste(img,11,0,t%24,270,24)
    return img
frame(2).resize((1200,630),Image.Resampling.NEAREST).save(target/'banner.png')
frames=[frame(t).resize((800,420),Image.Resampling.NEAREST) for t in range(24)]
frames[0].save(target/'companions.gif',save_all=True,append_images=frames[1:],duration=50,loop=0,disposal=1)
with wave.open(str(root/'Sounds/chime.wav'),'wb') as sound:
    sound.setparams((1,2,22050,0,'NONE','not compressed'))
    for i in range(22050):
        t=i/22050
        v=0
        for start,hz in [(0,659.26),(.14,987.77),(.28,1318.51)]:
            if t>start:
                k=t-start
                v+=math.sin(k*hz*2*math.pi)*min(k*80,1)*math.exp(-k*8)
        sound.writeframesraw(struct.pack('<h',int(6200*v*(1-t))))
