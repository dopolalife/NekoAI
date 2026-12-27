"""Small loop for quick review of the revised Neko animation."""
from pathlib import Path
from PIL import Image,ImageDraw
base=Path(__file__).resolve().parents[2]
atlas=Image.open(base/'Assets/Sprites/Neko.png')
bg=Image.open(base/'Website/media/garden.png').convert('RGBA')
frames=[];durations=[]
for row,ms in [(0,80),(15,50),(3,50),(0,80),(10,50),(30,60)]:
    for j in range(24):
        frame=bg.copy()
        layer=Image.new('RGBA',bg.size)
        shadow=ImageDraw.Draw(layer)
        shadow.ellipse((111,169,189,178),fill=(43,42,85,68))
        frame.alpha_composite(layer)
        frame.alpha_composite(atlas.crop((96*j,96*row,96*(j+1),96*(row+1))).resize((166,166),0),(67,26))
        frames.append(frame.convert('RGB').resize((600,430),0))
        durations.append(ms)
pal=frames[0].quantize(colors=200)
frames=[f.quantize(palette=pal,dither=0) for f in frames]
frames[0].save(base/'Assets/Branding/Neko.gif',save_all=True,append_images=frames[1:],loop=0,duration=durations,disposal=1,optimize=False)
