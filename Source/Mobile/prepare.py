"""Copy only original companion assets and generate the offline cache manifest."""
from pathlib import Path
import shutil,json,hashlib,sys
root=Path(__file__).parent.resolve();project=root.parents[1]
public=root/'public'
if '--finish' not in sys.argv:
    for sub in ('Idle','Portraits'):
        target=public/'pets'/sub;target.mkdir(parents=True,exist_ok=True)
        for p in (project/'Assets'/sub).glob('*.png'):shutil.copyfile(p,target/p.name)
    shutil.copyfile(project/'Assets/Icons/icon.png',public/'icon-512.png')
    shutil.copyfile(project/'Assets/Icons/android/mipmap-xxxhdpi/ic_launcher.png',public/'icon-192.png')
    shutil.copyfile(project/'Website/media/garden.png',public/'garden.png')
    (public/'manifest.webmanifest').write_text(json.dumps({'id':'./','name':'NekoAI Mobile','short_name':'NekoAI','start_url':'./','scope':'./','display':'standalone','background_color':'#14101e','theme_color':'#14101e','lang':'it','icons':[{'src':'icon-192.png','sizes':'192x192','type':'image/png'},{'src':'icon-512.png','sizes':'512x512','type':'image/png'}]}))
else:
    dist=root/'dist';files=sorted('./'+p.relative_to(dist).as_posix() for p in dist.rglob('*') if p.is_file() and p.name!='sw.js')
    digest=hashlib.sha256(''.join(hashlib.sha256((dist/f[2:]).read_bytes()).hexdigest() for f in files).encode()).hexdigest()[:12]
    script='const CACHE="neko-mobile-'+digest+'",FILES='+json.dumps(files)+';\n'
    script+='''self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES))));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('neko-mobile-')&&k!==CACHE).map(k=>caches.delete(k))))));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url),scope=new URL(self.registration.scope);if(e.request.method==='GET'&&u.origin===scope.origin&&u.pathname.startsWith(scope.pathname)){const key=e.request.mode==='navigate'?new URL('index.html',self.registration.scope).href:e.request;e.respondWith(caches.match(key).then(hit=>hit||fetch(e.request)))}});
'''
    (dist/'sw.js').write_text(script)
    print('Offline mobile cache:',len(files),'files, version',digest)
