"""Copy local dependency license notices without fetching external source code."""
from pathlib import Path
import json, shutil, os
root=Path(__file__).resolve().parents[1]
out=root/'Licenses'/'Dependencies'
out.mkdir(parents=True,exist_ok=True)
count=0
for folder in [root/'node_modules',root/'Source/Mobile/node_modules']:
    if not folder.exists():continue
    for p in folder.glob('**/package.json'):
        if 'node_modules' not in p.parts:continue
        try:d=json.loads(p.read_text())
        except (ValueError,OSError):continue
        notices=[f for f in p.parent.iterdir() if f.is_file() and f.name.lower().startswith(('license','licence','copying','notice'))]
        if not notices:continue
        name=(str(d.get('name',p.parent.name))+'-'+str(d.get('version','unknown'))).replace('/','__').replace('..','_')
        target=out/'JavaScript'/name;target.mkdir(parents=True,exist_ok=True)
        for f in notices:shutil.copyfile(f,target/f.name)
        count+=1
cargo=Path(os.environ.get('CARGO_HOME',Path.home()/'.cargo'))/'registry/src'
for p in cargo.glob('*/*/Cargo.toml'):
    notices=[f for f in p.parent.iterdir() if f.is_file() and f.name.lower().startswith(('license','licence','copying','notice'))]
    if not notices:continue
    target=out/'Rust'/p.parent.name;target.mkdir(parents=True,exist_ok=True)
    for f in notices:shutil.copyfile(f,target/f.name)
    count+=1
(out/'README.md').write_text('''# Dependency notices

License and notice files copied from the installed JavaScript packages and the local Rust registry. This may include build-only or target-specific dependencies in addition to those used by a binary. Versions are identified by folder name. Original NekoAI code and artwork use the root MIT license. AI models are separate downloads with their own terms. Inspect lockfiles and package metadata for the complete dependency list; this directory is not a legal audit.
''')
print('License notice folders:',count)
