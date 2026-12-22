"""Original 2:1 pixel landscape. The right side leaves space for a companion."""
from PIL import Image,ImageDraw
from random import Random
from math import sin,exp,hypot
from pathlib import Path
rng=Random(72)
r=rng.randint
W,H=540,162
art=Image.new("RGB",(W,H))
d=ImageDraw.Draw(art)
def fade(a,b,t):
 return tuple(min(255,max(0,int(u+(v-u)*t))) for u,v in zip(a,b))
for y in range(H):
 for x in range(W):
  t=min(1,y/117)
  c=fade((43,37,97),(207,131,199),t)
  c=fade(c,(255,183,148),exp(-hypot(x-450,(y-98)*2.1)/95)*1.5)
  art.putpixel((x,y),c)
for i in range(160):
 x,y=r(12,539),r(2,89)
 d.point((x,y),'#ffd9db')
 if i%16==0:
  d.line((x-1,y,x+1,y),'#ffedcb');d.line((x,y-2,x,y+2),'#ffedcb')
for radius in [33,28,23]:
 d.ellipse((463-radius,48-radius,463+radius,48+radius),fill=['#e59bba','#ffb8bb','#fff2c6'][[33,28,23].index(radius)])
for i in range(30):
 x,y=r(228,538),r(35,91)
 for j in range(3):
  a=x+r(-20,14);d.rectangle((a,y-j,a+r(7,38),y-j),rng.choice(['#fbb2bb','#e79ab9','#f9b9ba']))
for depth,col in enumerate(['#a56ba6','#745294','#493976','#2a285c']):
 y=0
 for x in range(W):
  y=y*.87+r(-2,2)
  top=int(89+depth*14+sin(x/19+depth*3)*8+sin(x/40)*9+y)
  d.line((x,top,x,H),col)
  if depth>1 and r(1,5)==1:
   d.polygon([(x-3,top+3),(x,top-r(3,14)),(x+3,top+3)],col)
for x in [290,507]:
 y=67 if x>400 else 85
 c='#292248' if x>400 else '#443166'
 d.line((x,y-15,x,y+50),c)
 for k in range(3):
  h=y+11*k;w=11+4*k
  d.rectangle((x-w//2,h,x+w//2,h+12),c)
  d.polygon([(x-w,h-1),(x-w+5,h),(x,h-7),(x+w-5,h),(x+w,h-1),(x+w-4,h+3),(x-w+4,h+3)],c)
  for a in range(-4,6,4):d.rectangle((x+a,h+4,x+a+1,h+6),'#ffc591')
for x in range(W):
 y=141+int(4*sin(x/31)+sin(x/11))
 d.line((x,y,x,H),'#211d46')
 if r(1,3)==1:d.line((x,y,x+2,y-r(2,8)),'#211d46')
 if r(1,4)==1:d.point((x,y-r(0,6)),'#ef93b6')
for root in [(542,10),(528,18),(494,5),(358,-8),(312,-5)]:
 for i in range(76):
  x=root[0]+r(-31,31);y=root[1]+r(-12,10)
  d.rectangle((x,y,x+r(2,8),y+r(2,5)),rng.choice(['#492956','#6a305f','#ab447f','#eb759e','#d45889']))
for i in range(76):
 x,y=r(220,540),r(0,161);d.line((x,y,x+2,y-1),'#ffa2c9')
for y in range(H):
 for x in range(W):
  t=max(0,min(1,(x-130)/236))
  art.putpixel((x,y),fade((35,30,62),art.getpixel((x,y)),t*t*(3-2*t)))
art.save(Path(__file__).resolve().parents[2]/'Assets/Branding/twilight.png',optimize=True)
