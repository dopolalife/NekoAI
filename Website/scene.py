from PIL import Image,ImageDraw,ImageFont
import random as r,math
r.seed(13)
im=Image.new("RGB",(480,220))
d=ImageDraw.Draw(im)
def mix(a,b,x):return tuple(round(i+(j-i)*x) for i,j in zip(a,b))
for y in range(220):
 d.line((0,y,480,y),mix((22,20,60),(164,114,200),min(1,y/152)**1.4))
for _ in range(335):
 x,y=r.randrange(480),r.randrange(120)
 c=r.choice(['#958bd3','#c78ed4','#ffebda'])
 if r.random()<0.05:d.line((x,y-2,x,y+2),c);d.line((x-1,y,x+1,y),c)
 d.point((x,y),c)
for i in range(44,23,-1):
 d.ellipse((391-i,53-i,391+i,53+i),mix((80,58,125),(176,127,185),((44-i)/21)**2))
d.ellipse((368,30,414,76),'#ffe7c0')
for _ in range(45):
 x,y=r.randrange(480),r.randrange(69,145)
 for j in range(4):
  w=r.randint(4,24);d.rectangle((x-w,y+j*2,x+w,y+j*2+1),r.choice(['#bf88c6','#a173bb']))
for layer,c in enumerate(['#73569e','#533f81','#302860']):
 for x in range(480):
  y=int(128+layer*22+13*math.cos(x/23+layer*4)+7*math.sin(x/12)+r.randint(-2,2))
  d.line((x,y,x,220),c)
for x in range(0,480,9):
 y=r.randrange(135,184)
 d.rectangle((x,y,x+8,203),'#40356e')
 for k in range(12):
  u=x+r.randrange(3)*3;v=y+r.randrange(8)*4+2
  d.line((u,v,u+1,v),r.choice(['#fdc59f','#9976c2']))
for i in range(4):
 y=131-i*10;w=20-3*i
 d.rectangle((282-w//2,y,282+w//2,y+14),'#312651')
 for j in range(-2,3):d.rectangle((282+j*3,y+1,283+j*3,y+5),'#efa5ae')
 d.polygon([(282-w,y-1),(282-w,y-4),(285-w,y-2),(282,y-10),(279+w,y-2),(282+w,y-4),(282+w,y-1)],'#241f48')
d.line((282,77,282,98),'#241f48')
for x in range(0,480,25):
 d.rectangle((x,160,x+3,192),'#1c1738')
 d.rectangle((x-1,159,x+4,161),'#413664')
for y in (166,177):d.rectangle((0,y,480,y+2),'#241f48')
d.rectangle((0,187,479,220),'#1a1731')
for y in range(187,221,5):d.line((0,y,480,y),'#463865')
for j in range(200):
 x,y=r.randrange(480),r.randrange(188,220);d.line((x,y,x+r.randint(2,17),y),'#292044')
d.polygon([(438,190),(454,94),(394,49),(398,43),(457,74),(467,0),(480,0),(480,190)],'#211938')
for i,c in enumerate(['#3b214a','#763763','#b35283','#e783a2']):
 for j in range(88):
  x=r.randrange(364,500);y=int(24+0.28*(x-365)+r.randrange(-56,7)-i*8)
  a=r.randrange(6,23);d.ellipse((x-a,y-9,x+a,y+8),c)
for x,y in [(421,59),(443,77)]:
 d.line((x,31,x,y+4),'#312044')
 d.rounded_rectangle((x-5,y,x+5,y+14),3,'#ffb086')
 for j in [1,6,11]:d.line((x-5,y+j,x+5,y+j),'#fc8c81')
 for j in [-1,14]:d.rectangle((x-3,y+j,x+3,y+j+1),'#272043')
for _ in range(50):
 x,y=r.randrange(295,480),r.randrange(32,212);d.line((x,y,x+2,y-1),'#f894bb')
im.save("media/sky.png")
