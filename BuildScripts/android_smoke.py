"""Run against a disposable Android emulator, never a user's phone."""
from pathlib import Path
import subprocess,time,json,hashlib,re
for attempt in range(12):
    subprocess.run(['adb','shell','uiautomator','dump','/sdcard/neko-window.xml'],check=True,capture_output=True)
    screen=subprocess.check_output(['adb','exec-out','cat','/sdcard/neko-window.xml'])
    if b'NekoAI' in screen and (b'compagni' in screen or b'Compagno' in screen or b'Porta una pausa' in screen):break
    time.sleep(2)
else:raise SystemExit('Native Android UI did not show expected companion content')
assert subprocess.check_output(['adb','shell','pidof','org.nekoai.mobile']).strip()
Path('android-window.xml').write_bytes(screen)
Path('android-smoke.png').write_bytes(subprocess.check_output(['adb','exec-out','screencap','-p']))
print('PASS: native Android APK installed; process and companion screen found on disposable emulator')

expected=json.loads(Path('Source/Mobile/package.json').read_text())['version']
info=subprocess.check_output(['adb','shell','dumpsys','package','org.nekoai.mobile'],text=True)
assert 'versionName='+expected in info, 'Installed Android version does not match package metadata'
apk=Path('Source/Mobile/android/app/build/outputs/apk/debug/app-debug.apk')
Path('android-test-report.json').write_text(json.dumps({'version':expected,'test':'Native APK installed and companion screen found on disposable Android emulator','result':'passed','development_build':True,'sha256':hashlib.sha256(apk.read_bytes()).hexdigest()},indent=2)+'\n')
