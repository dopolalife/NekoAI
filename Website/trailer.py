"""Generate promotional art from NekoAI assets. Requires Pillow and imageio-ffmpeg."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import imageio_ffmpeg as ff, json
from functools import lru_cache
root=Path(__file__).resolve().parent
media=root/'media'
sky=Image.open(media/'sky.png').resize((1200,630),0).convert('RGBA')
overlay=Image.new('RGBA',sky.size)
d=ImageDraw.Draw(overlay)
for x in range(900):d.line((x,0,x,630),(20,13,39,int(206*(1-x/900))))
sky=Image.alpha_composite(sky,overlay)
font='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
def label(d,xy,string,size,color='white'):d.text(xy,string,font=ImageFont.truetype(font,size),fill=color)
@lru_cache(maxsize=6)
def asset(name):return Image.open(media/(name+'.png')).convert('RGBA')
def paste(im,name,x,y,size,frame,row):
 a=asset(name);s=a.width//24;u,v=(frame%24)*s,row*s
 im.alpha_composite(a.crop((u,v,u+s,v+s)).resize((size,size),0),(x,y-size))
def banner(i):
 im=sky.copy();d=ImageDraw.Draw(im)
 label(d,(84,166),'NekoAI',136)
 label(d,(94,330),'25 desktop companions',40,'#eadbff')
 label(d,(95,410),'OPEN SOURCE    /    BETA',21,'#b3fae4')
 for j,n in enumerate(['Kuro','Neko','Nova']):paste(im,n,580+j*185,558,286 if j==1 else 215,i,[15,10,3][j])
 return im.convert('RGB')
banner(0).save(media/'banner.png')
frames=[banner(i).resize((600,315),0) for i in range(24)]
frames[0].save(media/'neko.gif',save_all=True,append_images=frames[1:],loop=0,duration=50)
v=ff.write_frames(str(media/'neko.mp4'),(1200,630),fps=24,macro_block_size=2,quality=8)
v.send(None)
people=json.loads((root.parent/'Assets/catalog.json').read_text())
for f in range(24*14):
 scene=f//48
 if scene in [0,6]:im=banner(f)
 else:
  im=sky.copy();d=ImageDraw.Draw(im)
  label(d,(67,60),'NekoAI',60)
  label(d,(73,145),['','01  /  HELLO','02  /  FOCUS','03  /  PLAY','04  /  DANCE','05  /  REST'][scene],28,'#e1d7ff')
  for j,c in enumerate(people[5*(scene-1):5*scene]):
   x=j*224+36;name=c['name'];paste(im,name,x,544,220,f,[0,15,25,21,10,4][scene]);label(d,(x+65,560),name,24)
 v.send(im.convert('RGB').tobytes())
v.close()
