"""Apply original Neko icons and launch screens to generated Capacitor projects."""
from pathlib import Path
import shutil,json,subprocess,re
root=Path(__file__).resolve().parents[1]
android=root/'Source/Mobile/android/app/src/main/res'
if android.exists():
 for directory in (root/'Assets/Icons/android').glob('mipmap-*'):
  target=android/directory.name;target.mkdir(exist_ok=True)
  for f in directory.iterdir():
   if f.is_file():shutil.copyfile(f,target/f.name)
 shutil.copyfile(root/'Assets/Icons/android/values/ic_launcher_background.xml',android/'values/ic_launcher_background.xml')
 for f in android.glob('drawable*/splash.png'):f.unlink()
 (android/'drawable/splash.xml').write_text('''<?xml version="1.0" encoding="utf-8"?><layer-list xmlns:android="http://schemas.android.com/apk/res/android"><item><shape><solid android:color="#14101E"/></shape></item><item android:gravity="center" android:width="120dp" android:height="120dp" android:drawable="@mipmap/ic_launcher"/></layer-list>''')
 p=android/'values/styles.xml';p.write_text(p.read_text().replace('<item name="android:background">@drawable/splash</item>','<item name="windowSplashScreenBackground">#14101E</item>\n        <item name="windowSplashScreenAnimatedIcon">@mipmap/ic_launcher</item>\n        <item name="postSplashScreenTheme">@style/AppTheme.NoActionBar</item>'))
 p=root/'Source/Mobile/android/app/src/main/AndroidManifest.xml';p.write_text(p.read_text().replace('android:allowBackup="true"','android:allowBackup="false" android:usesCleartextTraffic="false"'))
 p=root/'Source/Mobile/android/app/build.gradle';p.write_text(p.read_text().replace('versionName "1.0"','versionName "0.1.0-beta.2"'))
 for p in (root/'Source/Mobile/android').rglob('*.gradle'):
  if any(x in p.parts for x in ('build','node_modules','.gradle')):continue
  p.write_text('\n'.join(line.rstrip() for line in p.read_text().splitlines()).rstrip()+'\n')
ios=root/'Source/Mobile/ios/App/App/Assets.xcassets'
if ios.exists():
 version=json.loads((root/'Source/Mobile/package.json').read_text())['version'].split('-')[0]
 project=root/'Source/Mobile/ios/App/App.xcodeproj/project.pbxproj'
 settings=re.sub(r'MARKETING_VERSION = [^;]+;',f'MARKETING_VERSION = {version};',project.read_text())
 settings=re.sub(r'CURRENT_PROJECT_VERSION = [^;]+;','CURRENT_PROJECT_VERSION = 2;',settings)
 project.write_text(settings)
 for f in (ios/'Splash.imageset').glob('*.png'):f.unlink()
 shutil.copyfile(root/'Assets/Icons/icon.png',ios/'Splash.imageset/Neko.png')
 (ios/'Splash.imageset/Contents.json').write_text(json.dumps({'images':[{'filename':'Neko.png','idiom':'universal'}],'info':{'version':1,'author':'xcode'}}))
 p=root/'Source/Mobile/ios/App/App/Base.lproj/LaunchScreen.storyboard';s=p.read_text().replace('contentMode="scaleAspectFill"','contentMode="scaleAspectFit"').replace('<color white="1" alpha="1" colorSpace="custom" customColorSpace="genericGamma22GrayColorSpace"/>','<color red="0.07843" green="0.06275" blue="0.11765" alpha="1" colorSpace="custom" customColorSpace="sRGB"/>');p.write_text(s)
 subprocess.run(['sips','-z','1024','1024',str(root/'Assets/Branding/mascot.png'),'--out',str(ios/'AppIcon.appiconset/AppIcon-512@2x.png')],check=True,stdout=subprocess.DEVNULL)
print('Neko branding and Android privacy defaults applied')
