"""Rebuild the offline + GitHub Pages catalog from the project tree."""
import json, os, re, shutil, hashlib
from pathlib import Path
site=Path(__file__).resolve().parent
base=site.parent
repo=os.getenv("GITHUB_REPOSITORY","")
if repo and not re.fullmatch(r"[a-zA-Z0-9_-]+/[a-zA-Z0-9_.-]+",repo):raise ValueError("Invalid repository")
catalog=json.loads((base/"Assets/catalog.json").read_text())
for sub in ('Idle','Portraits'):
    (site/'media'/sub).mkdir(exist_ok=True)
for c in catalog:
    name=c["name"]
    assert re.fullmatch("[A-Za-z]+",name)
    for sub in ('Idle','Portraits'):
        shutil.copyfile(base/f'Assets/{sub}/{name}.png',site/f'media/{sub}/{name}.png')
    shutil.copyfile(base/f"Assets/Sprites/{name}.png",site/f"media/{name}.png")
    shutil.copyfile(base/f"CharacterStore/{name}.nekopack",site/f"media/{name}.nekopack")
shutil.copyfile(base/"Assets/Icons/128x128.png",site/"media/icon.png")
data=dict(repo=repo,catalog=catalog,screenshot=(site/"media/app.png").exists(),video=(site/"media/neko.mp4").exists())
(site/"data.js").write_text("const neko="+json.dumps(data,ensure_ascii=True)+";\n")
print("Website ready",len(catalog))
if not repo:
    import base64
    # Load just the selected package when browsing over file://.
    offline=site/'media'/'offline'
    offline.mkdir(exist_ok=True)
    for c in catalog:
        name=c['name']
        payload=base64.b64encode((site/f'media/{name}.nekopack').read_bytes()).decode()
        (offline/(name+'.js')).write_text('window.attachPack("'+name+'","'+payload+'")')
# A local project can use adjacent installers without committing binaries to Pages.
# Public builds only read release metadata, never local files.
local=[]
current_version=json.loads((base/'Source/Backend/tauri.conf.json').read_text())['version']
snapshot=None
if not repo:
    from urllib.parse import quote
    root=base/'Installers'
    for f in sorted(root.glob('*/*')):
        if re.search(r'\d+\.\d+\.\d+',f.name) and current_version not in f.name:continue
        if f.is_symlink() or f.parent.is_symlink() or not f.is_file() or not f.stat().st_size:continue
        if not re.fullmatch(r'nekoai[\w. +()-]*\.(exe|msi|dmg|appimage|deb|zip)',f.name,re.I):continue
        h=hashlib.sha256()
        with f.open('rb') as binary:
            for block in iter(lambda: binary.read(1<<20),b''): h.update(block)
        local.append(dict(name=f.name,digest='sha256:'+h.hexdigest(),size=f.stat().st_size,url='../'+quote(f.relative_to(base).as_posix())))
else:
    import urllib.request
    try:
        with urllib.request.urlopen(f'https://api.github.com/repos/{repo}/releases',timeout=10) as response:
            for release in json.load(response):
                if release['draft']:continue
                assets=[{k:a.get(k) for k in ('name','size','browser_download_url','state','digest')}
                        for a in release['assets'] if a['state']=='uploaded' and a['size'] and
                        a['browser_download_url'].startswith(f'https://github.com/{repo}/releases/download/')]
                if any(re.search(r'\.(exe|msi|dmg|deb|appimage|zip)$',a['name'],re.I) for a in assets):
                    snapshot=dict(tag_name=release['tag_name'],assets=assets)
                    break
    except (OSError,ValueError,KeyError) as err:
        print("Release snapshot unavailable:",err)
with (site/'data.js').open('a') as out:
    out.write('neko.local='+json.dumps(local)+';neko.snapshot='+json.dumps(snapshot)+';\n')

mobile=base/'Source/Mobile/dist'
if (mobile/'index.html').is_file():
    shutil.copytree(mobile,site/'mobile',dirs_exist_ok=True)
    print('Mobile installable beta included')
