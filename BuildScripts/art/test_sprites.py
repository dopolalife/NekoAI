from pathlib import Path
import base64,json
from PIL import Image
root=Path(__file__).resolve().parents[2]
items=json.loads((root/'Assets/catalog.json').read_text())
assert len(items)==25
all_rows=set()
for item in items:
    name=item['name']
    pack=json.loads((root/f'CharacterStore/{name}.nekopack').read_text())
    path=root/f'Assets/Sprites/{name}.png'
    assert pack['asset'].startswith('data:image/png;base64,')
    assert base64.b64decode(pack['asset'].split(',')[1],validate=True)==path.read_bytes()
    sheet=Image.open(path)
    assert sheet.mode=='RGBA' and sheet.size==(2304,3936)
    for a in range(41):
        frames=[]
        for f in range(24):
            tile=sheet.crop((96*f,96*a,96*(f+1),96*(a+1)))
            x,y,right,bottom=tile.getbbox()
            assert x>0 and y>0 and right<96 and (bottom<96 or a==35)
            assert pack['columns']==24 and pack['rows']==41 and pack['fps']==20
            frames.append(tile.tobytes())
        assert len(set(frames))==24, ('static',name,a)
        assert tuple(frames) not in all_rows, ('duplicate',name,a)
        all_rows.add(tuple(frames))
print(len(all_rows),'unique rows')
