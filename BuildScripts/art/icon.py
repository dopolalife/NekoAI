from PIL import Image,ImageDraw
from pathlib import Path
import math
base=Path(__file__).resolve().parents[2]/'Assets/Icons'
im=Image.new('RGBA',(2048,2048))
d=ImageDraw.Draw(im)
def rr(x,y,w,h,r,c):d.rounded_rectangle((x*2,y*2,(x+w)*2,(y+h)*2),r*2,c)
def poly(p,c):d.polygon([(2*x,2*y) for x,y in p],c)
def star(x,y,r,c):
    poly([(x+math.cos(i*math.pi/4)*r*(.38 if i%2 else 1),y+math.sin(i*math.pi/4)*r*(.38 if i%2 else 1)) for i in range(8)],c)
rr(38,38,948,948,218,'#9886ff')
rr(43,46,938,936,215,'#211943')
for i in range(180):
    rr(48+i,51+i,928-i*2,926-i*2,211-i*.5,(38+i//4,30+i//6,82+i//2))
for f in [lambda x:x,lambda x:1024-x]:
    poly([(f(182),534),(f(196),229),(f(237),209),(f(480),374)],'#fcf9ff')
    rr(f(219)-27,205,54,54,27,'#fcf9ff')
    poly([(f(250),414),(f(255),289),(f(365),365)],'#ff94bd')
rr(178,334,668,485,227,'#b1a7ff')
rr(178,324,668,460,214,'#fcf9ff')
rr(245,416,534,288,143,'#241c48')
rr(342,489,76,141,38,'#70f3ec')
star(641,558,105,'#ffcb71')
star(512,200,76,'#ffcb71')
star(581,146,23,'#fff')
for i in [16,32,64,128,256,512,1024]:
    im.resize((i,i),Image.Resampling.LANCZOS).save(base/('icon.png' if i==1024 else f'{i}x{i}.png'))
im.resize((1024,1024),Image.Resampling.LANCZOS).save(base/'icon.icns')
im.resize((256,256),Image.Resampling.LANCZOS).save(base/'icon.ico')
