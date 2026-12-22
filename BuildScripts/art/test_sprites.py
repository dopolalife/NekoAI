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
    assert sheet.mode=='RGBA' and sheet.size==(512,2624)
    for a in range(41):
        frames=[]
        for f in range(8):
            tile=sheet.crop((64*f,64*a,64*(f+1),64*(a+1)))
            assert tile.getbbox() and tile.getpixel((0,0))[3]==0
            frames.append(tile.tobytes())
        assert len(set(frames))>=2, ('static',name,a)
        assert tuple(frames) not in all_rows, ('duplicate',name,a)
        all_rows.add(tuple(frames))
print(len(all_rows),'unique rows')
