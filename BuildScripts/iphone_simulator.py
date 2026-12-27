"""Start a real Apple iPhone Simulator when Xcode and an iOS runtime are installed.

Does not emulate iOS with a web frame or alter Apple Account/region/security settings.
"""
from pathlib import Path
import os,subprocess,json,sys,re
xcode=Path('/Applications/Xcode.app/Contents/Developer')
if not (xcode/'Applications/Simulator.app').exists():
 raise SystemExit('Installa Xcode da App Store, aprilo e completa la configurazione iniziale con il runtime iOS. Il simulatore non è ancora installato.')
env=os.environ.copy();env['DEVELOPER_DIR']=str(xcode)
def run(*args,check=True):return subprocess.run(args,env=env,check=check,capture_output=True,text=True)
def sim(*args):return run('/usr/bin/xcrun','simctl',*args).stdout
try:
 runtimes=json.loads(sim('list','runtimes','--json'))['runtimes']
 available=[r for r in runtimes if r.get('isAvailable') and '.iOS-' in r['identifier']]
 if not available:raise RuntimeError('In Xcode > Settings > Components installa un runtime iOS. Poi riapri questo avviatore.')
 runtime=max(available,key=lambda r:tuple(map(int,re.findall(r'\d+',r.get('version','0')))))
 types=json.loads(sim('list','devicetypes','--json'))['devicetypes']
 phones=[t for t in types if t['name'].startswith('iPhone')]
 device_type=next((t for t in reversed(phones) if 'Pro Max' in t['name']),phones[-1])
 existing=json.loads(sim('list','devices','--json'))['devices'].get(runtime['identifier'],[])
 device=next((d for d in existing if d['name']=='NekoIA iPhone' and d.get('isAvailable')),None)
 udid=device['udid'] if device else sim('create','NekoIA iPhone',device_type['identifier'],runtime['identifier']).strip()
 if not device or device['state']!='Booted':sim('boot',udid)
 subprocess.run(['open',str(xcode/'Applications/Simulator.app'),'--args','-CurrentDeviceUDID',udid],check=True)
 sim('bootstatus',udid,'-b')
 sim('openurl',udid,'https://dopolalife.github.io/NekoAI/mobile/')
 print('iPhone virtuale Apple avviato con NekoIA Mobile')
except (subprocess.CalledProcessError,RuntimeError,KeyError,ValueError) as error:
 raise SystemExit(str(error))
