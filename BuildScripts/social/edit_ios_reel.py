"""Edit the real iOS Simulator recording for public Reel publication.

Uses only our recorded UI and the project's existing original soundtrack.
"""
from pathlib import Path
import argparse,subprocess,json,hashlib
p=argparse.ArgumentParser()
p.add_argument('--input',required=True,type=Path)
p.add_argument('--output',required=True,type=Path)
p.add_argument('--ffmpeg',required=True,type=Path)
p.add_argument('--music',required=True,type=Path)
a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
font='/System/Library/Fonts/Supplemental/Arial.ttf'
bold='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
# The opening crop magnifies the actual garden region; no app interactions are fabricated.
filters=(
 '[0:v]fps=30,split=2[screen][garden];'
 '[screen]scale=-2:1398,setsar=1,format=rgba,fade=t=in:st=2.65:d=0.35:alpha=1[app];'
 '[garden]crop=1104:975:69:924,scale=900:-2,setsar=1,format=rgba,fade=t=out:st=2.65:d=0.35:alpha=1[close];'
 'color=c=0x130c20:s=1080x1920:r=30[bg];'
 '[bg]drawbox=x=80:y=130:w=920:h=2:color=0xc9a4f0@0.18:t=fill,'
 'drawbox=x=209:y=310:w=662:h=1414:color=0x3c2a4c:t=fill:enable=gte(t\\,2.8)[base];'
 '[base][close]overlay=x=(W-w)/2:y=452:enable=lt(t\\,3)[opening];'
 '[opening][app]overlay=x=(W-w)/2:y=318:shortest=1,'
 f"drawtext=fontfile='{bold}':text='NekoIA':fontsize=37:fontcolor=0xe6c9ff:x=80:y=68,"
 f"drawtext=fontfile='{font}':text='BETA iOS':fontsize=23:fontcolor=0xb9a2c9:x=856:y=80,"
 f"drawtext=fontfile='{bold}':text='Neko prende vita.':fontsize=76:fontcolor=0xfff8ff:x=80:y=164:enable='lt(t,3)',"
 f"drawtext=fontfile='{bold}':text='Il tuo compagno, nell’app.':fontsize=65:fontcolor=0xfff8ff:x=80:y=164:enable='gte(t,3)',"
 f"drawtext=fontfile='{font}':text='Una prima anteprima della beta iOS.':fontsize=31:fontcolor=0xcab4dc:x=82:y=252:enable='lt(t,3)',"
 f"drawtext=fontfile='{font}':text='25 compagni. Uno alla volta.':fontsize=33:fontcolor=0xcab4dc:x=82:y=252:enable='between(t,3,9)',"
 f"drawtext=fontfile='{font}':text='La beta sta prendendo forma.':fontsize=33:fontcolor=0xcab4dc:x=82:y=252:enable='between(t,9.001,14)',"
 f"drawtext=fontfile='{bold}':text='Segui @urnekoapp':fontsize=35:fontcolor=0xe4c6ff:x=82:y=252:enable='gte(t,14.001)',"
 f"drawtext=fontfile='{bold}':text='Un saluto da Neko.':fontsize=46:fontcolor=0xfff4ff:x=(w-text_w)/2:y=1350:enable='lt(t,2.65)',"
 f"drawtext=fontfile='{font}':text='In sviluppo / Registrata nel Simulatore iPhone':fontsize=22:fontcolor=0xb4a0c4:x=(w-text_w)/2:y=1850,"
 'fade=t=out:st=17.6:d=0.4,format=yuv420p[v]'
)
target=a.output/'NekoIA-App-iOS-Reel-Edizione-Finale.mp4'
cmd=[str(a.ffmpeg.resolve()),'-y','-i',str(a.input.resolve()),'-i',str(a.music.resolve()),'-filter_complex',filters,'-map','[v]','-map','1:a:0','-t','18','-af','afade=t=in:st=0:d=0.3,afade=t=out:st=16:d=2,loudnorm=I=-16:TP=-1.5:LRA=11','-c:v','libx264','-preset','medium','-crf','19','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',str(target)]
with (a.output/'encoding.log').open('w') as stream:subprocess.run(cmd,check=True,stdout=stream,stderr=stream)
(a.output/'Edit.json').write_text(json.dumps({'source':'actual app org.nekoai.mobile in Apple iOS Simulator','edit':'3-second detail crop, dissolve into full app, timed feature captions and closing follow CTA','duration_seconds':18,'resolution':'1080x1920','audio':'existing original NekoIA project recording','physical_iphone':False,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()},indent=2)+'\n')
print(target)
