import {useEffect,useRef,useState} from 'react'
import {createRoot} from 'react-dom/client'
import {Capacitor,CapacitorHttp} from '@capacitor/core'
import {PawPrint,MessagesSquare,Timer,LockKeyhole,Settings2,Volume2,Send,ArrowRight,ShieldCheck,Check,Pause,Play,RotateCcw} from 'lucide-react'
import catalog from '../../../Assets/catalog.json'
import {derive,seal,unlock,type Sealed} from './vault'
import {line} from '../../Frontend/reactions'
import './style.css'
type Message={role:'user'|'assistant',content:string}
type Tab='companion'|'chat'|'focus'|'notes'|'settings'
const get=(key:string)=>{try{return localStorage.getItem('neko.mobile.'+key)}catch{return null}}
const put=(key:string,value:string)=>localStorage.setItem('neko.mobile.'+key,value)
const loadVault=():Sealed|null=>{try{return JSON.parse(get('vault')||'null')}catch{return null}}
const pets=[...catalog].sort((a,b)=>Number(b.name==='Neko')-Number(a.name==='Neko'))
function App(){
 const [tab,go]=useState<Tab>('companion'),[name,choose]=useState(get('pet')||'Neko'),[quote,say]=useState('Ciao! Ti tengo compagnia?'),[error,fail]=useState(''),[reduced,reduce]=useState(matchMedia('(prefers-reduced-motion: reduce)').matches)
 const [voices,voiceList]=useState<SpeechSynthesisVoice[]>([]),[text,compose]=useState(''),[messages,chat]=useState<Message[]>([]),[busy,wait]=useState(false)
 const [endpoint,server]=useState('https://openrouter.ai/api/v1/chat/completions'),[model,selectModel]=useState(''),[token,apiKey]=useState('')
 const [now,tick]=useState(Date.now()),[minutes,duration]=useState(25),[until,setEnd]=useState(Number(get('focus')||0)),[paused,pauseAt]=useState(0)
 const [record,recordSet]=useState<Sealed|null>(loadVault),[password,pass]=useState(''),[key,keySet]=useState<CryptoKey|null>(null),[salt,saltSet]=useState<Uint8Array<ArrayBuffer>|null>(null),[notes,note]=useState(''),[saving,saveBusy]=useState(false),[saved,savedSet]=useState(false)
 const active=pets.find(p=>p.name===name)||pets[0],chatEnd=useRef<HTMLDivElement>(null),pending=useRef<AbortController|null>(null)
 const lock=()=>{keySet(null);saltSet(null);note('');pass('');savedSet(false)}
 useEffect(()=>{
  const timer=setInterval(()=>tick(Date.now()),1000),q=matchMedia('(prefers-reduced-motion: reduce)')
  const motion=()=>reduce(q.matches),v=()=>voiceList(window.speechSynthesis?.getVoices().filter(v=>v.localService)||[])
  const hide=()=>{if(document.hidden){lock();apiKey('');window.speechSynthesis?.cancel()}}
  q.addEventListener('change',motion);v();window.speechSynthesis?.addEventListener('voiceschanged',v);document.addEventListener('visibilitychange',hide)
  return()=>{clearInterval(timer);q.removeEventListener('change',motion);document.removeEventListener('visibilitychange',hide);window.speechSynthesis?.removeEventListener('voiceschanged',v);pending.current?.abort()}
 },[])
 useEffect(()=>{if(until&&now>=until){setEnd(0);put('focus','0');say('Sessione conclusa. È il momento di una pausa.')}},[now,until])
 useEffect(()=>{chatEnd.current?.scrollIntoView({block:'end'})},[messages,busy])
 const change=(name:string)=>{choose(name);put('pet',name);say('Ciao, sono '+name+'!')}
 const remaining=until?Math.max(0,until-now):paused||minutes*60000
 const clock=String(Math.floor(remaining/60000)).padStart(2,'0')+':'+String(Math.floor(remaining/1000)%60).padStart(2,'0')
 async function send(){
  if(busy||!text.trim())return
  let url:URL
  try{url=new URL(endpoint);if(url.protocol!=='https:'||url.username||url.password||url.hash||url.search)throw Error()}catch{fail('Inserisci un endpoint HTTPS completo, senza credenziali o parametri nella URL.');return}
  if(!model.trim()||!token.trim()){go('settings');fail('Configura modello e chiave API. La chiave resta solo in memoria.');return}
  if(!window.confirm('Inviare messaggio, personalità di '+active.name+' e ultimi 10 messaggi a '+url.hostname+'? Sono necessari internet e un account del provider; possono esserci costi API.'))return
  const list:Message[]=[...messages,{role:'user',content:text.trim()}]
  chat(list);compose('');wait(true);fail('');say('Sto pensando…')
  const controller=new AbortController();pending.current=controller
  const timeout=setTimeout(()=>controller.abort(),120000)
  const data={model:model.trim(),max_tokens:1024,stream:false,messages:[{role:'system',content:'Sei '+active.name+'. '+active.personality+' Rispondi in italiano. Non hai strumenti e non puoi eseguire azioni sul telefono.'},...list.slice(-10)]}
  const headers={'Content-Type':'application/json',Authorization:'Bearer '+token.trim()}
  try{
   let result:any
   if(Capacitor.isNativePlatform()){
    const response=await CapacitorHttp.post({url:url.href,headers,data,disableRedirects:true,connectTimeout:10000,readTimeout:120000,responseType:'json'})
    if(response.status<200||response.status>=300)throw Error('Il provider ha risposto con stato '+response.status+'. Controlla chiave, modello e credito disponibile.')
    result=response.data
   }else{
    const response=await fetch(url.href,{method:'POST',headers,body:JSON.stringify(data),credentials:'omit',redirect:'error',referrerPolicy:'no-referrer',signal:controller.signal})
    if(!response.ok)throw Error('Il provider ha risposto con stato '+response.status+'. Controlla chiave, modello e credito disponibile.')
    const reader=response.body?.getReader();if(!reader)throw Error('Risposta vuota')
    let body='',size=0;const decoder=new TextDecoder()
    while(true){const {done,value}=await reader.read();if(done)break;size+=value.length;if(size>1000000){await reader.cancel();throw Error('Risposta troppo grande')}body+=decoder.decode(value,{stream:true})}
    result=JSON.parse(body+decoder.decode())
   }
   const content=result.choices?.[0]?.message?.content
   if(typeof content!=='string'||!content.trim())throw Error('Il provider non ha restituito una risposta testuale compatibile.')
   chat([...list,{role:'assistant',content:content.slice(0,16000)}]);say('Eccomi! Ho una risposta per te.')
  }catch(e){fail(e instanceof Error&&e.name==='AbortError'?'Richiesta interrotta o tempo scaduto.':e instanceof TypeError?'Connessione non riuscita. Nella beta web il provider deve autorizzare il browser (CORS).':String(e instanceof Error?e.message:e));say('Non riesco a collegarmi. Controlliamo le impostazioni?')}
  finally{clearTimeout(timeout);wait(false);pending.current=null}
 }
 async function openNotes(){
  if(saving)return
  if(!record&&password.length<10){fail('Scegli una passphrase di almeno 10 caratteri. Non possiamo recuperarla.');return}
  saveBusy(true);fail('')
  try{
   if(record){const open=await unlock(password,record);keySet(open.key);saltSet(open.salt);note(open.text)}
   else{const salt=crypto.getRandomValues(new Uint8Array(16)),key=await derive(password,salt),sealed=await seal('',key,salt);put('vault',JSON.stringify(sealed));recordSet(sealed);keySet(key);saltSet(salt);note('')}
   pass('');savedSet(true)
  }catch{fail('Impossibile aprire le note. Controlla la passphrase o lo spazio disponibile.')}finally{saveBusy(false)}
 }
 async function saveNotes(){
  if(!key||!salt||saving)return
  saveBusy(true);fail('')
  try{const encrypted=await seal(notes,key,salt);put('vault',JSON.stringify(encrypted));recordSet(encrypted);savedSet(true)}catch{fail('Salvataggio non riuscito. Non chiudere questa schermata.')}finally{saveBusy(false)}
 }
 function speak(){
  if(!voices.length)return
  speechSynthesis.cancel();const sentence=new SpeechSynthesisUtterance(quote);sentence.voice=voices.find(v=>v.lang.startsWith('it'))||voices[0];speechSynthesis.speak(sentence)
 }
 const nav:[[Tab,string,typeof PawPrint],...Array<[Tab,string,typeof PawPrint]>]=[['companion','Compagno',PawPrint],['chat','Chat',MessagesSquare],['focus','Focus',Timer],['notes','Note',LockKeyhole],['settings','Impostazioni',Settings2]]
 return <div className={'mobile-shell'+(reduced||until>now?' reduced':'')}>
 <header><a className="brand" href="#" onClick={e=>{e.preventDefault();go('companion')}}><img src="./icon-192.png" alt=""/>NekoAI <span>mobile</span></a><span className="beta">BETA 0.1</span></header>
 <main>
 {error&&<div className="notice" role="alert">{error}<button aria-label="Chiudi avviso" onClick={()=>fail('')}>×</button></div>}
 {tab==='companion'&&<><div className="eyebrow">UN PICCOLO SPAZIO, TUTTO TUO</div><h1>Porta una pausa<br/>nella tua giornata.</h1><p className="lead">Un compagno alla volta. Anche sul telefono.</p>
 <section className="pet-scene"><div className="bubble" role="status">{quote}</div><button className="sprite" aria-label={'Gioca con '+active.name} onClick={()=>say(line('play',false,active.name))} style={{backgroundImage:'url(./pets/Idle/'+active.name+'.png)'}}/><div className="pet-name"><i/>{active.name}</div></section>
 <div className="quick"><button className="primary" onClick={()=>go('chat')}><MessagesSquare/>Due chiacchiere<ArrowRight/></button><button aria-label="Ascolta la battuta" disabled={!voices.length} onClick={speak}><Volume2/></button></div>
 {!voices.length&&<p className="subtle">La voce dipende dai servizi locali disponibili sul dispositivo.</p>}
 <section className="collection"><div className="section-title"><h2>I tuoi compagni</h2><span>25 inclusi</span></div><div className="pet-grid">{pets.map(p=><button key={p.name} aria-pressed={p.name===active.name} onClick={()=>change(p.name)}><img src={'./pets/Portraits/'+p.name+'.png'} loading="lazy" alt=""/><span>{p.name}</span></button>)}</div></section><p className="privacy-line"><ShieldCheck/>Nessun account NekoAI. Nessuna pubblicità.</p></>}
 {tab==='chat'&&<><div className="eyebrow">CHAT TEMPORANEA</div><h1>Parliamone,<br/>con {active.name}.</h1><p className="lead">Provider configurabile · Internet e possibili costi API.</p><div className="chat-tools"><button onClick={()=>go('settings')}><Settings2/>Configura AI</button><button disabled={busy||!messages.length} onClick={()=>{if(confirm('Cancellare questa conversazione temporanea?'))chat([])}}>Svuota chat</button></div><div className="thread">{!messages.length&&<div className="empty"><MessagesSquare/><p>Configura il tuo endpoint compatibile OpenAI. I messaggi restano in memoria durante questa sessione.</p></div>}{messages.map((m,i)=><div className={'message '+m.role} key={i}><small>{m.role==='user'?'TU':active.name}</small><p>{m.content}</p></div>)}{busy&&<p role="status">{active.name} sta pensando…</p>}<div ref={chatEnd}/></div><form className="composer" onSubmit={e=>{e.preventDefault();void send()}}><textarea maxLength={4000} aria-label="Messaggio" placeholder="Scrivi un messaggio…" value={text} onChange={e=>compose(e.target.value)}/><button className="primary" disabled={busy||!text.trim()} aria-label="Invia messaggio"><Send/></button></form></>}
 {tab==='focus'&&<><div className="eyebrow">IL TUO RITMO</div><h1>Una cosa<br/>alla volta.</h1><p className="lead">Il timer resta corretto quando riapri l’app. Nessuna notifica in background nella beta.</p><section className="focus-box"><Timer/><div className="clock" role="timer">{clock}</div><label>Durata<select disabled={!!until||!!paused} value={minutes} onChange={e=>duration(+e.target.value)}>{[5,15,25,45,60].map(n=><option value={n} key={n}>{n} minuti</option>)}</select></label><div className="quick"><button className="primary" onClick={()=>{if(until){pauseAt(Math.max(0,until-Date.now()));setEnd(0);put('focus','0')}else{const end=Date.now()+(paused||minutes*60000);setEnd(end);put('focus',String(end));pauseAt(0);say(line('focus',false,active.name))}}}>{until?<Pause/>:<Play/>}{until?'Pausa':paused?'Riprendi':'Inizia'}</button><button aria-label="Azzera timer" onClick={()=>{setEnd(0);pauseAt(0);put('focus','0')}}><RotateCcw/></button></div></section><p className="subtle">Le animazioni si fermano durante la concentrazione.</p></>}
 {tab==='notes'&&<><div className="eyebrow">NOTE PERSONALI</div><h1>Le tue idee,<br/>al sicuro qui.</h1><p className="lead">Note cifrate sul dispositivo. La passphrase non viene salvata e non può essere recuperata.</p>{key?<section className="panel"><textarea className="notes" aria-label="Le tue note" maxLength={20000} value={notes} onChange={e=>{note(e.target.value);savedSet(false)}} placeholder="Cosa vuoi ricordare?"/><div className="quick"><button className="primary" disabled={saving} onClick={()=>void saveNotes()}><Check/>{saving?'Salvataggio…':saved?'Salvate':'Salva note'}</button><button onClick={()=>{if(saved||confirm('Le modifiche non salvate andranno perse. Bloccare le note?'))lock()}}><LockKeyhole/>Blocca</button></div></section>:<form className="panel" onSubmit={e=>{e.preventDefault();void openNotes()}}><LockKeyhole/><h2>{record?'Bentornato.':'Crea il tuo taccuino.'}</h2><label>Passphrase<input type="password" autoComplete={record?'current-password':'new-password'} value={password} onChange={e=>pass(e.target.value)}/></label><button className="primary" disabled={saving||!password}>{saving?'Attendi…':record?'Sblocca note':'Crea note cifrate'}</button></form>}<p className="subtle">Salva prima di cambiare app. Quando l’app passa in secondo piano le note si bloccano e la chiave API viene rimossa dalla memoria.</p></>}
 {tab==='settings'&&<><div className="eyebrow">SCEGLI COME CONNETTERTI</div><h1>Il controllo<br/>resta a te.</h1><section className="panel"><h2>Connessione AI</h2><p>Endpoint compatibile OpenAI. Nessun servizio o modello è incluso. Confermi ogni invio; la chiave resta in memoria e si svuota in background.</p><label>Endpoint HTTPS<input type="url" value={endpoint} onChange={e=>server(e.target.value)} spellCheck={false}/></label><label>Nome del modello<input value={model} onChange={e=>selectModel(e.target.value)} spellCheck={false} placeholder="Modello del tuo provider"/></label><label>Chiave API di sessione<input type="password" autoComplete="off" value={token} onChange={e=>apiKey(e.target.value)}/></label><button onClick={()=>apiKey('')}>Rimuovi chiave dalla memoria</button><p className="subtle">Nella versione web il provider deve supportare CORS. Non esporre Ollama su internet senza un gateway HTTPS autenticato. Nessun modello locale gira sul telefono in questa beta.</p></section><section className="panel"><h2>Installazione e privacy</h2><p>Dal browser del telefono usa “Aggiungi alla schermata Home”. Dopo il caricamento completo i compagni, il timer e le note funzionano offline. La chat richiede internet. La rimozione dei dati o dell’app cancella le note.</p><p>Le animazioni sono dentro NekoAI: nessuna sovrapposizione alle altre app su iPhone. Non usiamo continuamente microfono o schermo. Nessun tracciamento pubblicitario.</p><a href="https://dopolalife.github.io/NekoAI/">Sito e download desktop ↗</a><button onClick={()=>{if(confirm('Eliminare le note cifrate e le preferenze mobili? È irreversibile.')){['vault','pet','focus'].forEach(k=>localStorage.removeItem('neko.mobile.'+k));recordSet(null);lock();choose('Neko');setEnd(0);pauseAt(0);chat([]);apiKey('')}}}>Elimina i dati mobili</button></section><p className="subtle">NekoAI Mobile 0.1.0-beta.2 · Codice e asset MIT<br/>Creato da Barboni Dennis</p></>}
 </main><nav aria-label="Navigazione mobile">{nav.map(([id,label,Icon])=><button key={id} aria-current={tab===id?'page':undefined} onClick={()=>{go(id);fail('');window.scrollTo(0,0)}}><Icon/><span>{label}</span></button>)}</nav>
 </div>
}
createRoot(document.getElementById('root')!).render(<App/> )
if('serviceWorker' in navigator&&!Capacitor.isNativePlatform()&&import.meta.env.PROD)navigator.serviceWorker.register('./sw.js').catch(()=>{})
