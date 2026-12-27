"""Generate the original spring vista for the website. Run from Website/ with Pillow."""
from PIL import Image,ImageDraw
from random import Random
from math import sin,cos,exp
random=Random(395)
r=random.randint
pick=random.choice
W,H=300,215
im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
def mix(a,b,x):return tuple(round(i+(j-i)*x) for i,j in zip(a,b))
for y in range(H):
 d.line((0,y,W,y),mix((138,188,253),(255,237,226),min(y/128,1)))
def line(x,y,w,c):d.line((x,y,x+w,y),c)
def cloud(x,y,w):
 for i in range(13):
  u=x+r(-w,w);a=r(3,14);b=r(3,9)+int(15*exp(-abs(u-x)/13))
  d.ellipse((u-a,y-b,u+a,y+3),'#fffbf5')
 for i in range(25):
  u=x+r(-w-15,w+15);v=y+r(0,7);line(u,v,r(5,20),pick(['#fffbf5','#ecebff','#fff3ef']))
for x,y,w in [(50,54,23),(202,72,23),(280,50,24),(-8,83,27),(162,89,18),(295,94,12)]:cloud(x,y,w)
for i in range(16):
 x,y=r(0,280),r(15,100);line(x,y,r(6,23),'#fff7ef')
for y in range(67,137):
 w=int(6+(y-67)**1.29*.5)
 c=mix((126,135,222),(210,193,245),(y-67)/70)
 line(81-w,y,2*w,c)
 line(81-w,y,int(w*.7),mix((178,172,226),(232,210,239),(y-67)/70))
for x in range(39,128):
 a=abs(x-81); y=int(67+max(0,(a-6)*2)**.78)
 end=int(85+6*sin(x/2)+r(0,7)+.4*a)
 if a<32:
  d.line((x,y,x,max(y,end)),pick(['#fff9f9','#f4f1ff']) if x<84 else '#dfe1ff')
for i,c in enumerate(['#a69de0','#817ac9','#6361a3']):
 for x in range(W):
  h=int(119+sin(x/26+i*2.7)*10+cos(x/12+i)*3+9*i)+r(-1,1)
  d.line((x,h,x,160),c)
  if i and r(1,3)==1:
   d.polygon([(x-2,h+2),(x,h-r(2,7)),(x+2,h+2)],c)
for x,y in [(242,111),(247,113),(252,118),(238,121)]:
 d.rectangle((x,y,x+8,y+30),'#74609b')
for i in range(4):
 x=240;y=85+i*12;w=12+i*3
 d.rectangle((x-w//2,y,x+w//2,y+13),'#805780')
 for j in range(-w//2+2,w//2,4):d.rectangle((x+j,y+3,x+j+1,y+7),'#ffcb9c')
 d.polygon([(x-w,y-2),(x-w+5,y),(x,y-8),(x+w-5,y),(x+w,y-2),(x+w-3,y+3),(x-w+3,y+3)],'#554577')
 line(x-w+4,y+3,w*2-8,'#ce7490')
d.line((240,66,240,81),'#554577');d.rectangle((239,72,241,74),'#554577')
d.rectangle((0,144,W,173),'#a2c6fa')
for i in range(200):line(r(0,295),r(144,172),r(3,24),pick(['#e4f4ff','#ccdaff','#92b2ea']))
for x in range(W):
 y=round(172-18*abs(x-150)/150+3*sin(x/35))+r(-1,1)
 d.line((x,y,x,H),'#8fca9b')
 line(x,y,1,'#dbed9b')
 if x<65 or x>229:
  h=r(2,9)
  d.polygon([(x-3,y),(x+1,y-h),(x+3,y)],pick(['#8aca99','#69ac8e','#5b988e']))
for i in range(2700):
 x,y=r(0,299),r(165,214)
 if y<173 and 55<x<240:continue
 line(x,y,r(0,4),pick(['#acdc8e','#7cba95','#c0e79a','#65ad89']))
for k in [-1,1]:
 def u(x):return x if k<0 else W-x
 for v in range(3):
  a,b=(14,63) if k<0 else (24,95)
  c=pick(['#5e3b63','#714865','#59395d'])
  d.line([(u(2),167),(u(a),90),(u(a-6),58),(u(b),12)],c,8)
  d.line([(u(a),95),(u(43),63),(u(63),62)],c,4)
  d.line([(u(a),90),(u(6),0)],c,10)
 for cx,cy,radius in [(0,40,41),(15,6,54),(62,3,28),(2,90,18),(40,49,20),(91,-6,19),(30,14,30)]:
  if k<0:cx-=18
  for i in range(70):
   x=u(cx+r(-radius,radius));y=cy+r(-radius//2,radius//2);m=r(2,9)
   d.ellipse((x-m,y-m,x+m,y+m),pick(['#db77a1','#ec8eb1','#fd9cbd','#fcb1cc']))
  for i in range(210):
   x=u(cx+r(-radius,radius));y=cy+r(-radius//2-6,radius//2-2)
   line(x,y,r(0,3),pick(['#ffcecf','#fff1e0','#ffaac4','#ffe2d9']))
for i in range(340):
 x=r(0,299);y=r(167,213)
 if abs(x-150)<55 and y<185:continue
 c=pick(['#fff6b8','#f282ac','#fffaf6','#e4bcfa','#ffd75e'])
 d.line((x,y,x+1,y+3),'#528578')
 line(x-1,y,2,c);d.point((x,y-1),c)
for i in range(44):
 x,y=r(1,298),r(10,165);d.line((x,y,x+2,y-1),pick(['#ffe0ed','#fdaecf','#fff4ec']))
for x,y in [(101,40),(92,44),(114,36)]:
 d.line([(x-3,y-1),(x,y+1),(x+3,y-1)],'#665e96')
im.save('media/garden.png',optimize=True)
