"""Record our installed iOS app in Apple's Simulator and create a Reel draft.

No mocked UI, account access, microphone recording or social publication.
The optional soundtrack must be an authorized original project recording.
"""
from pathlib import Path
import argparse,subprocess,os,time,signal,json,re
p=argparse.ArgumentParser()
p.add_argument('--device',required=True)
p.add_argument('--output',type=Path,required=True)
p.add_argument('--ffmpeg',type=Path,required=True)
p.add_argument('--music',type=Path)
p.add_argument('--reuse-recording',action='store_true',help='Encode a previously captured recording without recording again')
p.add_argument('--duration',type=int,default=18)
a=p.parse_args()
if not re.fullmatch(r'[A-Fa-f0-9-]{36}',a.device) or not 5<=a.duration<=30:p.error('Expected simulator UUID and duration 5–30 seconds')
a.output=a.output.resolve();a.output.mkdir(parents=True,exist_ok=True)
env={**os.environ,'DEVELOPER_DIR':'/Applications/Xcode.app/Contents/Developer'}
def sim(*args):return subprocess.check_output(['/usr/bin/xcrun','simctl',*args],env=env,text=True).strip()
raw=a.output/'NekoIA-App-iOS-originale.mov'
if not a.reuse_recording:
 sim('get_app_container',a.device,'org.nekoai.mobile','app')
 sim('launch',a.device,'org.nekoai.mobile')
 log=a.output/'recording.log'
 with log.open('w') as stream:
  recorder=subprocess.Popen(['/usr/bin/xcrun','simctl','io',a.device,'recordVideo','--codec=h264','--mask=black','--force',str(raw)],env=env,stdout=stream,stderr=stream)
  try:
   deadline=time.monotonic()+15
   while 'Recording started' not in log.read_text():
    if recorder.poll() is not None:raise RuntimeError('Simulator recording failed: '+log.read_text())
    if time.monotonic()>deadline:raise RuntimeError('No video frames from simulator')
    time.sleep(.2)
   print('Recording actual installed iOS app',flush=True)
   time.sleep(a.duration+.5)
  finally:
   if recorder.poll() is None:recorder.send_signal(signal.SIGINT)
   recorder.wait(timeout=20)
if not raw.is_file() or raw.stat().st_size==0:raise RuntimeError('Missing recording')
font='/System/Library/Fonts/Supplemental/Arial.ttf'
bold='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
filters=(
 '[0:v]fps=30,scale=-2:1480,setsar=1[app];'
 'color=c=0x130c20:s=1080x1920:r=30[bg];'
 '[bg]drawbox=x=185:y=260:w=710:h=1500:color=0x3c2a4c:t=fill[frame];'
 '[frame][app]overlay=x=(W-w)/2:y=270:shortest=1,'
 f"drawtext=fontfile='{bold}':text='NekoIA':fontsize=35:fontcolor=0xe6c9ff:x=80:y=62,"
 f"drawtext=fontfile='{font}':text='APP iOS / BOZZA':fontsize=21:fontcolor=0xb9a2c9:x=680:y=74,"
 f"drawtext=fontfile='{bold}':text='Il tuo piccolo compagno.':fontsize=62:fontcolor=0xfff8ff:x=80:y=132,"
 f"drawtext=fontfile='{font}':text='Anche sul telefono.':fontsize=33:fontcolor=0xcab4dc:x=82:y=208,"
 f"drawtext=fontfile='{font}':text='25 compagni. Uno alla volta.':fontsize=29:fontcolor=0xe4c6ff:x=(w-text_w)/2:y=1804:enable='lt(t,10)',"
 f"drawtext=fontfile='{font}':text='Beta iOS / In sviluppo':fontsize=29:fontcolor=0xe4c6ff:x=(w-text_w)/2:y=1804:enable='gte(t,10)',"
 'format=yuv420p[v]'
)
target=a.output/'NekoIA-App-iOS-Bozza-Reel.mp4'
cmd=[str(a.ffmpeg.resolve()),'-y','-i',str(raw)]
if a.music:cmd+=['-i',str(a.music.resolve())]
cmd+=['-filter_complex',filters,'-map','[v]']
if a.music:cmd+=['-map','1:a:0','-af',f'afade=t=in:st=0:d=0.6,afade=t=out:st={a.duration-2}:d=2,loudnorm=I=-16:TP=-1.5:LRA=11','-c:a','aac','-b:a','160k','-ar','48000']
else:cmd+=['-an']
cmd+=['-t',str(a.duration),'-c:v','libx264','-preset','medium','-crf','20','-movflags','+faststart',str(target)]
with (a.output/'encoding.log').open('w') as stream:subprocess.run(cmd,check=True,stdout=stream,stderr=stream)
(a.output/'recording.json').write_text(json.dumps({'app':'org.nekoai.mobile','source':'real native iOS Simulator screen recording','duration_seconds':a.duration,'format':'1080x1920 H.264 / AAC 48 kHz' if a.music else '1080x1920 H.264 silent','music':'existing original NekoIA project recording' if a.music else None,'physical_iphone':False,'social_status':'draft only; not uploaded'},indent=2)+'\n')
print('Created',target,flush=True)
