import {line} from './reactions'
import {useEffect,useState} from 'react'
import {invoke} from '@tauri-apps/api/core'
import {emitTo,listen} from '@tauri-apps/api/event'
import {getCurrentWindow} from '@tauri-apps/api/window'
import catalog from '../../Assets/catalog.json'
import rows from '../../Assets/Animations/rows.json'
const files=import.meta.glob<string>('../../Assets/Sprites/*.png',{eager:true,import:'default'})
const portraits=import.meta.glob<string>('../../Assets/Portraits/*.png',{eager:true,import:'default'})
const idle=import.meta.glob<string>('../../Assets/Idle/*.png',{eager:true,import:'default'})
export const actions=[rows,'Idle Walk Run Jump Sleep Wake Sit Yawn Eat Drink Dance Laugh Cry Anger Blush Wave Fall Climb Follow Chase Flee Play Read Study Write Code Think Celebrate Fear Bored Pet Accessory Meet Edge Stroll Hide Hang Watch Notify Carry Reply'.split(' ')]
export type Pet={profile?:number,pitch?:number,rate?:number,name:string,personality:string,en?:string,category?:string,author:string,license:string,columns:number,rows:number,fps:number,asset:string,hue:number,alias:string,accessory:string,voice:string}
export const initial:Pet[]=catalog.map(p=>({...p,asset:files['../../Assets/Sprites/'+p.name+'.png'],columns:24,rows:41,fps:20,hue:0,alias:p.name,accessory:'',voice:'',author:'NekoAI',license:'MIT'}))
export function Sprite({p,row=0,size=100,still=false}:{p:Pet,row?:number,size?:number|string,still?:boolean}){
 const r=row<p.rows?row:0
 const builtin=p.asset===files['../../Assets/Sprites/'+p.name+'.png']
 const tiny=builtin&&still&&r===0
 const source=tiny?portraits['../../Assets/Portraits/'+p.name+'.png']:builtin&&!r?idle['../../Assets/Idle/'+p.name+'.png']:p.asset
 const columns=tiny?1:p.columns
 // A breath is longer than a stride. Preserve imported pack timing.
 const tempo=!builtin?1:r===0?.60:r===4?.42:[2,19,20].includes(r)?1.35:[1,3,10,27,34].includes(r)?1.12:[6,22,23,26,29,37].includes(r)?.73:1
 const period=columns/(p.fps*tempo)

 return <span aria-label={p.alias} role="img" className="sprite" style={{width:size,filter:'hue-rotate('+p.hue+'deg)'}}>
 <img draggable={false} key={source+":"+r} src={source} loading={tiny?"lazy":"eager"} alt="" style={{width:columns*100+'%',top:-100*r+'%',animation:still||columns===1?'none':'sprite '+period+'s steps('+columns+') infinite'}}/>
 {p.accessory&&<b>{p.accessory}</b>}</span>
}
export async function decode(file:File):Promise<Pet>{
 if(file.size>4000000)throw Error('Max 4 MB')
 let obj=file.name.endsWith('.nekopack')?JSON.parse(await file.text()):{version:1,asset:await new Promise<string>((ok,no)=>{const reader=new FileReader();reader.onload=()=>ok(String(reader.result));reader.onerror=no;reader.readAsDataURL(file)}),name:file.name.split('.')[0],license:'Private',author:'Local',personality:'',fps:8,columns:1,rows:1}
 const {version,asset,name,personality,license,author,fps,columns,rows}=obj
 if(version!==1||typeof asset!=='string'||!/^data:image\/(png|webp|gif);base64,[A-Za-z0-9+/]+=*$/.test(asset)||![name,personality,author,license].every(s=>typeof s==='string'&&s.length<1500)||!name.trim()||![columns,rows,fps].every(x=>Number.isInteger(x)&&x>0&&x<=64))throw Error('Invalid .nekopack')
 const im=new Image();im.src=asset;await im.decode()
 if(im.width>4096||im.height>4096||im.width/columns!==im.height/rows)throw Error('Max 4096 px • celle quadrate / square cells')
 return {name,asset,personality,author,license,fps,columns,rows,hue:0,alias:name,voice:'',accessory:'',category:'Studio'}
}
export async function pack(p:Pet){
 const asset=p.asset.startsWith('data:')?p.asset:await new Promise<string>((ok,no)=>{const r=new FileReader();r.onload=()=>ok(String(r.result));fetch(p.asset).then(x=>x.blob()).then(x=>r.readAsDataURL(x)).catch(no)})
 return JSON.stringify({...p,name:p.alias,version:1,asset})
}
type Scene={quips:boolean,p:Pet,still:boolean,state:number,en:boolean}
const quips=['Dove mi porti?','Miao, più piano!','Rotta impostata!','Sto volando!','Buu, che altezza!','Andiamo insieme!','Un giro di bambù?','Seguo la tua ombra.','Boing, boing!','Verso la luna!','Sembra ghiaccio!','Esprimi un desiderio!','Che birichino!','Tra le nuvole!','Nuovi pixel!','Miao, che vista!','Abbraccio in volo!','Hop, hop!','Tra le nuvole!','Gravità zero!','In incognito!','Svanisco?','Come un’onda!','Che scintille!','Motori accesi!']
export function Overlay({index}:{index:number}){
 const [scene,set]=useState<Scene>(),[row,act]=useState(0),[bubble,show]=useState('')
 useEffect(()=>{
 const read=()=>invoke<Scene>('pet_data',{index}).then(set)
 read()
 let timer=0
 const a=listen('refresh',read),b=getCurrentWindow().onDragDropEvent(({payload})=>{if(payload.type==='drop'){emitTo('main','files',payload.paths);invoke('reveal',{page:'docs'})}}),c=listen<{text:string,frame:number}>('bubble',e=>{show(e.payload.text);act(e.payload.frame);clearTimeout(timer);timer=window.setTimeout(()=>{show('');act(0)},3600)})
 return ()=>{a.then(f=>f());b.then(f=>f());c.then(f=>f());clearTimeout(timer)}
 },[])
 useEffect(()=>{
 if(!scene||scene.still)return
 let n=scene.p.name.charCodeAt(0),cancel=0
 const tick=setInterval(()=>{if(document.hidden)return;const action=[6,7,15,37,8,22,10,3][n++%8];act(action)
 const speed=[6,22,37].includes(action)?.73:[3,10].includes(action)?1.12:1
 cancel=window.setTimeout(()=>act(0),1000*scene.p.columns*(action===3?1:2)/(speed*scene.p.fps))},24000+index*3000)
 return ()=>{clearInterval(tick);clearTimeout(cancel)}
 },[scene?.p.name,scene?.still,scene?.p.fps])
 if(!scene)return null
 return <div className="overlay" onDoubleClick={()=>act(11)} onContextMenu={e=>{e.preventDefault();if(scene.quips){act(30);show(line('touch',scene.en,scene.p.alias));setTimeout(()=>{show('');act(0)},3000)}}} onPointerEnter={()=>act(30)} onPointerLeave={()=>act(0)} onPointerDown={e=>{if(e.button!==0)return;const x=e.screenX,y=e.screenY;const target=e.currentTarget;target.setPointerCapture(e.pointerId);target.onpointermove=m=>{if(m.buttons&&Math.hypot(m.screenX-x,m.screenY-y)>4){target.onpointermove=null;target.onpointerup=null;act(16);if(scene.quips)show(line('drag',scene.en,scene.p.alias,scene.en?'':quips[initial.findIndex(q=>q.name===scene.p.name)]));requestAnimationFrame(()=>requestAnimationFrame(()=>getCurrentWindow().startDragging().finally(()=>{if(scene.quips)setTimeout(()=>{show(line('land',scene.en,scene.p.alias));act(3);setTimeout(()=>{show('');act(0)},2400)},1600);else act(0)})))}};target.onpointerup=()=>{target.onpointermove=null;invoke('reveal',{page:'chat'+index})}}}>
 {bubble&&<div className="bubble">{bubble.length>39?bubble.slice(0,36)+'…':bubble}</div>}<Sprite size="100%" p={scene.p} row={scene.state||row} still={scene.still}/></div>
}
