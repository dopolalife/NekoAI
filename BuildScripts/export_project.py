"""Export committed, distributable source plus the verified local Mac beta.

No node_modules, credentials, user databases or development caches are copied.
"""
from pathlib import Path
import subprocess,tarfile,shutil,os,stat,plistlib,json
root=Path(__file__).resolve().parents[1]
workspace=root.parents[1]
output=workspace/'outputs/NekoAI-Consegna/NekoAI'
assert not output.is_symlink(), 'Export path must be a physical directory'
output.mkdir(parents=True,exist_ok=True)
archive=workspace/'work/source-export.tar'
subprocess.run(['git','-C',str(root),'archive','--format=tar','--output',str(archive),'HEAD'],check=True)
with tarfile.open(archive) as source:
 for member in source.getmembers():
  path=Path(member.name)
  if path.is_absolute() or '..' in path.parts:raise ValueError('Unsafe source path')
  if member.issym():
   target=(output/path.parent/member.linkname).resolve()
   if output.resolve() not in target.parents:raise ValueError('External source symlink')
 source.extractall(output)
# The offline website carries its generated catalog and the installable mobile build.
shutil.copytree(root/'Website',output/'Website',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','captures'))
mac=output/'Applications/macOS/NekoAI.app'
mac.parent.mkdir(parents=True,exist_ok=True)
if mac.exists():shutil.rmtree(mac)
subprocess.run(['ditto',str(workspace/'work/release-beta2/NekoAI.app'),str(mac)],check=True)
installer=output/'Installers/macOS';installer.mkdir(parents=True,exist_ok=True)
shutil.copy2(workspace/'work/NekoAI_0.1.0-beta.2_universal.dmg',installer/'NekoAI_0.1.0-beta.2_universal.dmg')
shutil.copy2(workspace/'work/SHA256SUMS.txt',installer/'SHA256SUMS.txt')
for system in ('Windows','Linux'):
 for folder in ('Applications','Installers'):
  target=output/folder/system;target.mkdir(parents=True,exist_ok=True)
  (target/'README.md').write_text('Nessun pacchetto per questo sistema è stato verificato per questa consegna.\nLe build native sono predisposte in GitHub Actions. Non è incluso un installer vuoto.\n')
social=output/'Social/Launch-2026-12-27';social.mkdir(parents=True,exist_ok=True)
source=workspace/'outputs/NekoAI-Social/Launch-2026-12-27'
for p in source.iterdir():
 if p.is_file() and not p.name.endswith('-raw.webm'):shutil.copy2(p,social/p.name)
(social/'Audio').mkdir(exist_ok=True)
shutil.copy2(workspace/'outputs/NekoAI-Social/Branding-v2/Video/NekoIA-Musica-originale.wav',social/'Audio/NekoIA-Musica-originale.wav')
for name in ('iOS-App-Draft-2026-12-27','iOS-App-Publish-2026-12-27','TikTok-Launch-2026-12-28'):
    media=workspace/'outputs/NekoAI-Social'/name
    if (media/'VIDEO_CHECK.json').is_file() or (media/'Publication.json').is_file():
        target=output/'Social'/name;target.mkdir(parents=True,exist_ok=True)
        for p in media.iterdir():
            if p.is_file() and p.suffix in ('.mp4','.mov','.png','.txt','.md','.json'):shutil.copy2(p,target/p.name)
phone=workspace/'work/tools/NekoIA iPhone Virtuale.app'
if (phone/'Contents/MacOS/NekoIAiPhone').is_file():
    subprocess.run(['codesign','--verify','--deep','--strict',str(phone)],check=True)
    tools=output/'Tools';tools.mkdir(exist_ok=True)
    subprocess.run(['ditto',str(phone),str(tools/phone.name)],check=True)
    report=workspace/'work/ios-native-test-report.json'
    if report.is_file():shutil.copy2(report,tools/'iOS-TEST_REPORT.json')
android=workspace/'work/android-beta2'
report=android/'android-test-report.json'
if report.exists() and json.loads(report.read_text()).get('version')=='0.1.0-beta.2':
    apk=next(android.rglob('app-debug.apk'))
    target=output/'Applications/Android';target.mkdir(parents=True,exist_ok=True)
    shutil.copy2(apk,target/'NekoAI-Mobile_0.1.0-beta.2_android-development.apk')
    shutil.copy2(report,target/'TEST_REPORT.json')
    (target/'README.md').write_text('Bozza Android con firma di sviluppo. Installazione e avvio verificati su emulatore, non su telefono fisico. Nessuna release Google Play. Non è un pacchetto di produzione e gli aggiornamenti futuri possono richiedere reinstallazione. Usare dati di prova.\n')
with (output/'Sito ufficiale.webloc').open('wb') as f:plistlib.dump({'URL':'https://dopolalife.github.io/NekoAI/'},f)
launch=output/'Avvia NekoAI (Mac).app'
if not launch.exists():launch.symlink_to('Applications/macOS/NekoAI.app',target_is_directory=True)
# Check the actual installer, native signature and the expected source entry points.
for p in ('START_HERE.md','LICENSE','Source/Frontend/main.tsx','Source/Backend/Cargo.toml','Source/Mobile/package.json','Website/index.html','Website/data.js','Website/mobile/index.html'):
 assert (output/p).is_file(),p
subprocess.run(['codesign','--verify','--deep','--strict',str(mac)],check=True)
print('Export ready:',output)
