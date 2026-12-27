neko.repo ||= 'dopolalife/NekoAI'
const $=q=>document.querySelector(q), all=[...neko.catalog].sort((a,b)=>Number(b.name==='Neko')-Number(a.name==='Neko')), repo=neko.repo?'https://github.com/'+neko.repo:''
const prefs=(k,v)=>{try{if(v===undefined)return localStorage.getItem('neko.'+k);localStorage.setItem('neko.'+k,v)}catch{}}
let en=(prefs('lang')||navigator.language).startsWith('en'), index=0, only=false, current, release, timer
const t=(a,b)=>en?b:a, fav=new Set((prefs('fav')||'').split(',').filter(Boolean))
const create=(tag,value='')=>{let el=document.createElement(tag);el.textContent=value;return el}
function link(target,label,href){let a=create('a',label);a.href=href;target.append(a)}
const spriteLoads=new Map(), spriteRequests=new WeakMap()
function readySprite(url){
 if(!spriteLoads.has(url)){
  const image=new Image()
  image.src=url
  const loaded=image.decode().catch(error=>{spriteLoads.delete(url);throw error})
  spriteLoads.set(url,loaded)
 }
 return spriteLoads.get(url)
}
async function draw(el,c,row=0){
  const request=Symbol();spriteRequests.set(el,request)
  const card=el.parentElement?.closest('#grid')||el.tagName==='SPAN'
  const source=card?'Portraits/':row===0?'Idle/':''
  const url='media/'+source+c.name+'.png'
  el.removeAttribute('aria-busy')
  if(!card&&row!==0){
   // Keep the lightweight idle pose visible until the full sheet is decoded.
   el.setAttribute('aria-busy','true')
   try{await readySprite(url)}catch{
    if(spriteRequests.get(el)===request)el.removeAttribute('aria-busy')
    return false
   }
   if(spriteRequests.get(el)!==request)return false
   el.removeAttribute('aria-busy')
  }
  el.style.backgroundImage='url('+url+')'
  el.style.backgroundSize=card?'100% 100%':row===0?'2400% 100%':'2400% 4100%'
  el.style.setProperty('--period',row===0?'2s':row===4?'2.86s':[2,19,20].includes(row)?'.89s':[1,3,10,27,34].includes(row)?'1.07s':[6,22,23,26,29,37].includes(row)?'1.64s':'1.2s')
  if(card)el.style.animation='none'
  el.style.backgroundPositionY=(row*2.5)+'%'
  el.getAnimations?.().filter(a=>a.animationName==='sprite').forEach(a=>a.currentTime=0)
  return true
}
function choose(delta){
 clearTimeout(timer)
 index=(index+delta+all.length)%all.length
 draw($('#actor'),all[index])
 $('#active').textContent=all[index].name
 $('.hello span').textContent=t('Ciao, sono ','Hi, I’m ')+all[index].name+'!'
}
$('#next').onclick=()=>choose(1)
$('#prev').onclick=()=>choose(-1)
$('#actor').onclick=async()=>{
 clearTimeout(timer)
 const companion=all[index]
 if(await draw($('#actor'),companion,3))timer=setTimeout(()=>choose(0),1070)
}
window.attachPack=(name,body)=>{
 if(current?.name!==name)return
 const a=$('dialog a')
 a.href='data:application/octet-stream;base64,'+body
 a.removeAttribute('aria-disabled')
}
function grid(){
 let grid=$('#grid');grid.replaceChildren()
 for(let c of all){
  if(only&&!fav.has(c.name)||$('#category').value&&$('#category').value!==c.category||!c.name.toLowerCase().includes($('#search').value.toLowerCase().trim()))continue
  let card=create('button'), img=create('span'),name=create('strong',(fav.has(c.name)?'♥ ':'')+c.name),category=create('small',t(c.category,({Animali:'Animals',Tecnologia:'Tech',Magia:'Magic'})[c.category]||c.category))
  card.setAttribute('aria-label',t('Scopri ','Meet ')+c.name)
  img.className='sprite';draw(img,c);card.append(img,name,category);grid.append(card)
  card.onclick=()=>{
   current=c;draw($('#model'),c);$('#motion').value='0'
   $('dialog h2').textContent=c.name;$('dialog p').textContent=t(c.personality,c.en)
   $('dialog a').download=c.name+'.nekopack'
   const a=$('dialog a')
   if(offline){
    a.removeAttribute('href');a.setAttribute('aria-disabled','true')
    let script=create('script');script.src='media/offline/'+c.name+'.js'
    script.onload=()=>script.remove()
    script.onerror=()=>{script.remove();if(current===c){a.href='media/'+c.name+'.nekopack';a.removeAttribute('aria-disabled')}}
    document.head.append(script)
   }else a.href='media/'+c.name+'.nekopack'
   star();$('dialog').showModal()
  }
 }
 if(!grid.childElementCount)grid.append(create('p',t('Nessun personaggio trovato.','No companions found.')))
 if($('#store-count'))$('#store-count').textContent=grid.querySelectorAll('button').length+' / '+all.length+' '+t('personaggi','companions')
}
function star(){$('#star').textContent=fav.has(current.name)?'♥':'♡';$('#star').setAttribute('aria-pressed',String(fav.has(current.name)))}
$('#star').onclick=()=>{let name=current.name;if(fav.has(name))fav.delete(name);else fav.add(name);prefs('fav',[...fav].join(','));star();grid()}
$('#motion').onchange=e=>draw($('#model'),current,+e.target.value)
$('#close').onclick=()=>$('dialog').close()
$('#search').oninput=$('#category').onchange=grid
$('#favs').onclick=()=>{only=!only;$('#favs').setAttribute('aria-pressed',String(only));grid()}
// Only link to files returned by the public GitHub Releases endpoint or a local build.
const offline=location.protocol==='file:'
if(offline)$('#mobile .primary').href='https://dopolalife.github.io/NekoAI/mobile/'
const mobileDevice=/iPhone|iPad|Android/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1)
const device=mobileDevice?'':/Win/.test(navigator.platform)?'Windows':/Mac/.test(navigator.platform)?'macOS':/Linux/.test(navigator.platform)?'Linux':''
const platforms=['macOS','Windows','Linux'].sort((a,b)=>Number(b===device)-Number(a===device))
let status=offline?'local':'loading'
function files(r){
 const results=[]
 for (const asset of r?.assets||[]){
  const name=asset.name
  if(!/^nekoai[\w. +()-]+$/i.test(name)||!Number.isSafeInteger(asset.size)||asset.size<=0)continue
  if(offline){
   if(!/^\.\.\/Installers\/(macOS|Windows|Linux)\/[^/]+$/.test(asset.url))continue
  }else if(asset.state!=='uploaded'||!asset.browser_download_url?.startsWith(repo+'/releases/download/'))continue
  const format=name.split('.').pop().toUpperCase()
  const platform=({DMG:'macOS',EXE:'Windows',MSI:'Windows',APPIMAGE:'Linux',DEB:'Linux',ZIP:/windows|win64/i.test(name)?'Windows':''})[format]
  if(!platform)continue
  let arch=/universal/i.test(name)?'Universal':/aarch64|arm64|silicon/i.test(name)?(platform==='macOS'?'Apple Silicon':'ARM64'):/amd64|x86_64|x64|intel/i.test(name)?(platform==='macOS'?'Intel':'x64'):''
  results.push({platform,arch,name,digest:asset.digest,format:format==='APPIMAGE'?'AppImage':format,url:offline?asset.url:asset.browser_download_url,size:(asset.size/1048576).toFixed(1)+' MiB'})
 }
 const rank=a=>['Universal','EXE','MSI','DEB','DMG','AppImage','ZIP'].indexOf(a.arch==='Universal'?a.arch:a.format)
 return results.sort((a,b)=>rank(a)-rank(b))
}
function button(parent,label,href,kind='primary',asset){
 const a=create('a',label)
 a.href=href;a.className=kind
 if(asset){a.title=asset.name;a.download=asset.name}
 parent.append(a)
}
function downloads(){
 const v=$('#versions'),quick=$('#quick'),actions=create('div'),cards=create('div'),summary=create('div')
 v.replaceChildren();quick.replaceChildren();actions.className='actions';cards.className='platforms';summary.className='summary'
 const packages=files(offline?{assets:neko.local}:release)
 const match=packages.find(a=>a.platform===device&&(device==='macOS'?a.arch==='Universal':a.arch!=='ARM64'))
 const releases=repo+'/releases'
 const pending=status==='loading'
 const note=pending?t('Verifica delle versioni in corso…','Checking releases…'):
  status==='error'?t('GitHub non risponde. Riprova dalla pagina delle release.','Unable to check GitHub. Try the releases page.'):
  !packages.length?(offline?t('Nessun installer nella cartella locale.','No installers in the local folder.'):t('La prima release è in preparazione.','The first release is in progress.')):
  offline?t('Versione beta · Anteprima locale','Beta release · Local preview'):
  (status==='snapshot'?t('Ultima verifica al momento della pubblicazione','Last checked at publication'):t('Versione disponibile','Available release'))+' · '+release.tag_name
 if(match){
  button(actions,t('Scarica per ','Download for ')+device,match.url,'primary',match)
 }else{
  button(actions,mobileDevice?t('Download desktop','Desktop downloads'):t('Scegli il download','Choose download'),'#downloads')
 }
 actions.firstElementChild.insertAdjacentHTML('afterbegin','<svg><use href="#down"/></svg>')
 button(actions,'GitHub',repo,'ghost')
 actions.lastElementChild.insertAdjacentHTML('afterbegin','<svg viewBox="0 0 24 24"><path d="M12 1C6 1 1 6 1 12c0 5 3 9 7.5 10.5.5.1.8-.2.8-.6v-2c-3.1.6-3.8-1.3-3.8-1.3-.5-1.3-1.2-1.6-1.2-1.6-1-.7.1-.7.1-.7 1.1.1 1.7 1.1 1.7 1.1 1 1.8 2.7 1.3 3.3 1 .1-.7.4-1.2.7-1.5-2.5-.3-5.1-1.3-5.1-5.5 0-1.2.4-2.2 1.1-3-.1-.3-.5-1.4.1-2.9 0 0 .9-.3 3 1.1 1.8-.5 3.8-.5 5.6 0 2.1-1.4 3-1.1 3-1.1.6 1.5.2 2.6.1 2.9.7.8 1.1 1.8 1.1 3 0 4.2-2.6 5.2-5.1 5.5.4.4.8 1.1.8 2.1v2.9c0 .4.3.7.8.6C20 21 23 17 23 12 23 6 18 1 12 1Z"/></svg>')
 quick.append(actions,create('p',match?[offline?t('Beta locale','Local beta'):release.tag_name,match.format,match.arch,match.size].filter(Boolean).join(' · '):note))
 summary.append(create('strong',note));button(summary,'GitHub Releases ↗',releases,'textlink')
 const req={macOS:'macOS 12+ · Apple Silicon / Intel',Windows:'Windows 10 / 11 · x64',Linux:'x64 · WebKitGTK 4.1'}
 const how={macOS:t('Apri il DMG e trascina NekoAI in Applicazioni.','Open the DMG and drag NekoAI to Applications.'),Windows:t('Avvia il file EXE o MSI e segui le istruzioni. Per la versione portatile estrai lo ZIP.','Run the EXE or MSI and follow the instructions. Extract the ZIP for the portable version.'),Linux:t('Installa il DEB con il gestore pacchetti o rendi eseguibile il file AppImage dalle proprietà.','Install the DEB with your package manager or mark the AppImage as executable in file properties.')}
 for(const platform of platforms){
  const card=create('article'),items=packages.filter(a=>a.platform===platform),links=create('div')
  if(platform===device)card.className='detected'
  card.append(create('small',platform===device?t('SISTEMA RILEVATO','DETECTED SYSTEM'):t('REQUISITI','REQUIREMENTS')),create('h3',platform),create('span',req[platform]))
  links.className='installers'
  for(const a of items){
   button(links,[a.format,a.arch,a.size].filter(Boolean).join(' · ')+' ↓',a.url,'primary',a)
  }
  if(items.some(a=>/^sha256:[a-f0-9]{64}$/i.test(a.digest))){
   const checks=create('details');checks.append(create('summary',t('Verifica SHA-256','Verify SHA-256')))
   for(const a of items)if(/^sha256:[a-f0-9]{64}$/i.test(a.digest)){
    checks.append(create('b',a.format),create('code',a.digest.slice(7)))
   }
   links.append(checks)
  }
  if(!items.length)links.append(create('span',pending?t('Verifica…','Checking…'):status==='error'?t('Stato sconosciuto','Status unknown'):offline?t('Non incluso in questa anteprima','Not included in this preview'):t('Non ancora disponibile','Not yet available')))
  card.append(links,create('p',how[platform]));cards.append(card)
 }
 v.append(summary,cards)
}
async function resolveDownloads(){
 if(offline)return
 try{
  const response=await fetch('https://api.github.com/repos/'+neko.repo+'/releases',{credentials:'omit',signal:AbortSignal.timeout(7000)})
  if(!response.ok)throw Error()
  release=(await response.json()).find(r=>!r.draft&&files(r).length)||null
  status='live'
 }catch{
  release=neko.snapshot
  status=files(release).length?'snapshot':'error'
 }
 downloads()
}
function translate(){
 choose(0)
 if($('#movie'))$('#movie').textContent=t('▷  Guarda i personaggi in azione  ·  14 s','▷  Watch the companions in motion  ·  14 s')
 document.documentElement.lang=en?'en':'it';$('#lang').textContent=en?'IT':'EN'
 document.title=t('NekoAI • Download per macOS, Windows e Linux','NekoAI • Download for macOS, Windows and Linux')
 document.querySelectorAll('[data-en]').forEach(e=>{e.dataset.it??=e.innerHTML;e.innerHTML=t(e.dataset.it,e.dataset.en)})
 document.querySelectorAll('[data-en-alt]').forEach(e=>{e.dataset.itAlt??=e.alt;e.alt=t(e.dataset.itAlt,e.dataset.enAlt)})
 $('#search').placeholder=t('Cerca per nome','Search by name')
 const cat=$('#category'),old=cat.value
 cat.replaceChildren(new Option(t('Tutte le categorie','All categories'),''))
 for(let c of new Set(all.map(x=>x.category)))cat.add(new Option(t(c,({Animali:'Animals',Tecnologia:'Tech',Magia:'Magic'})[c]||c),c))
 cat.value=old
 $('#motion').replaceChildren()
 t('Riposo|Cammina|Corri|Salta|Dormi|Sveglia|Siedi|Sbadiglia|Mangia|Bevi|Balla|Ridi|Piangi|Rabbia|Arrossisci|Saluta|Cadi|Scala|Segui|Insegui|Scappa|Gioca|Leggi|Studia|Scrivi|Computer|Pensa|Festeggia|Paura|Noia|Carezze|Accessori|Incontro|Sul bordo|Passeggiata|Nasconditi|Aggrappati|Osserva|Notifica|Porta file|Messaggio','Idle|Walk|Run|Jump|Sleep|Wake up|Sit|Yawn|Eat|Drink|Dance|Laugh|Cry|Angry|Blush|Wave|Fall|Climb|Follow|Chase|Flee|Play|Read|Study|Write|Computer|Think|Celebrate|Scared|Bored|Pet|Accessories|Meet|On edge|Stroll|Hide|Hold on|Watch|Notify|Carry files|Message').split('|').forEach((m,i)=>$('#motion').add(new Option(m,i)))
 $('#questions').replaceChildren()
 function faq(q,a){
  let d=create('details');d.append(create('summary',q),create('p',a));$('#questions').append(d);return d
 }
 faq(t('Come installo NekoAI?','How do I install it?'),t('Verifica la provenienza del pacchetto e confronta la sua impronta SHA-256 con quella pubblicata. Su Mac apri il DMG e trascina NekoAI in Applicazioni. Su Windows avvia il file MSI o EXE. Su Linux usa il gestore pacchetti per il DEB. La beta può essere priva di firma certificata. Se il sistema blocca il file, non disattivare le protezioni.','Check the source and compare the SHA-256 checksum with the published one. On Mac open the DMG and drag NekoAI to Applications. On Windows run the MSI or EXE. On Linux open the DEB with your package manager. Beta builds may lack a trusted signature. Keep system protections enabled if blocked.'))
 link(faq(t('L’AI funziona offline?','Does AI work offline?'),t('Installa Ollama e scarica un modello locale adatto al tuo computer. Selezionalo in NekoAI. Dopo il download la chat locale può funzionare offline. I servizi esterni richiedono internet e possono avere costi.','Install Ollama and download a local model that fits your hardware. Select it in NekoAI. Local chat can then work offline. External services require internet and may cost money.')),'Ollama ↗','https://ollama.com/download')
 link(faq(t('Posso usarlo sul telefono?','Can I use it on my phone?'),t('Puoi aprire l’anteprima web sperimentale dal browser e aggiungerla alla schermata Home. Include personaggi, timer e note; la chat richiede un provider configurato. La bozza Android è in test e la versione iOS è in sviluppo. Non ci sono ancora app su Google Play o App Store. Su iPhone il personaggio rimane dentro NekoIA, senza sovrapporsi alle altre app.','You can open the experimental web preview in your browser and add it to your Home Screen. It includes companions, a timer and notes; chat needs a configured provider. The Android draft is being tested and the iOS app is in development. No Google Play or App Store release is available yet. On iPhone, the companion stays inside NekoIA.')),t('Scopri la versione mobile →','Explore mobile development →'),'#mobile')
 faq('Privacy',t('Il sito salva preferiti, lingua e tema nel browser. Non include pubblicità o strumenti di analisi. Online, il gestore del sito e GitHub per il controllo delle release ricevono dati tecnici come l’indirizzo IP.','The site keeps favorites, language and theme in your browser. No advertising or analytics. Online, the site host and GitHub for release checks receive technical information such as your IP address.'))
 faq('Changelog • 0.1.0-beta.2',t('Interfaccia rinnovata, nuovo logo Neko, stato reale del modello locale e modifica dei messaggi in chat. Restano 25 compagni originali, selezione singola, timer e documenti.','Refreshed interface, new Neko icon, real local model status and chat message editing. Includes 25 original companions, single selection, timer and documents.'))
 faq('Roadmap',t('Prossime verifiche previste su Windows e Linux. Obiettivi successivi includono pacchetti firmati e contenuti della community con moderazione.','Windows and Linux validation is planned. Later goals include signed packages and moderated community content.'))
 let d=faq(t('Licenze e supporto','Licenses and support'),t('Consulta LICENSE nella cartella del progetto. Ogni pacchetto .nekopack include autore e licenza. I modelli AI hanno licenze proprie.','See LICENSE in the project folder. Every .nekopack includes its author and license. AI models have separate licenses.'))
 if(repo){for(let [label,path] of [['GitHub',''],[t('Segnala un problema','Report a bug'),'/issues'],['README','/#readme'],['LICENSE','/blob/HEAD/LICENSE']])link(d,label,repo+path)}
 grid();downloads();theme(document.documentElement.classList.contains('dark'))
}
$('#lang').onclick=()=>{en=!en;prefs('lang',en?'en':'it');translate()}
function theme(dark){document.documentElement.classList.toggle('dark',dark);$('#theme').innerHTML='<svg><use href="#'+(dark?'sun':'moon')+'"/></svg>';$('#theme').setAttribute('aria-label',dark?t('Attiva tema chiaro','Use light theme'):t('Attiva tema scuro','Use dark theme'))}
const preferredTheme=matchMedia('(prefers-color-scheme: dark)')
function automaticTheme(){const saved=prefs('theme');if(!saved||saved==='auto')theme(preferredTheme.matches)}
theme(prefs('theme')==='dark');automaticTheme();preferredTheme.addEventListener('change',automaticTheme)
$('#theme').onclick=()=>{let dark=!document.documentElement.classList.contains('dark');prefs('theme',dark?'dark':'light');theme(dark)}
$('#auto-theme').onclick=()=>{prefs('theme','auto');automaticTheme()}
function menu(open){$('.links').classList.toggle('open',open);$('#menu').setAttribute('aria-expanded',String(open))}
$('#menu').onclick=()=>menu(!$('.links').classList.contains('open'))
document.addEventListener('click',e=>{if(!e.target.closest('#menu'))menu(false)})
document.addEventListener('keydown',e=>{if(e.key==='Escape')menu(false)})
for(let i=0;i<9;i++){
 let petal=create('b');petal.style.cssText='left:'+(i*13+3)+'%;animation-delay:-'+i*3.2+'s;animation-duration:'+(7+i*.6)+'s';$('#petals').append(petal)
}
if(neko.video){
 const dialog=create('dialog'),close=create('button','×'),video=create('video'),show=create('button')
 dialog.id='trailer';dialog.setAttribute('aria-label','NekoAI • Video')
 close.setAttribute('aria-label','Chiudi / Close')
 video.src='media/neko.mp4';video.controls=true;video.playsInline=true;video.preload='none'
 show.id='movie';show.className='ghost'
 show.onclick=()=>{dialog.showModal();video.play().catch(()=>{})}
 close.onclick=()=>dialog.close();dialog.onclose=()=>video.pause()
 dialog.append(close,video);document.body.append(dialog);$('#showcase').append(show)
}
if(neko.screenshot){let i=create('img');i.alt='NekoAI desktop';i.src='media/app.png';i.loading='lazy';$('#showcase').append(i)}
choose(0);draw($('#walker'),all.find(c=>c.name==='Kitsune'),1);translate()
resolveDownloads()
