"""Run against a disposable Android emulator, never a user's phone."""
from pathlib import Path
import subprocess,time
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
