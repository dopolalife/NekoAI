const lines = {
 drag:['Passaggio in prima classe!','Dove si atterra?','Non ho il paracadute!','Volo senza biglietto!','Mi fido del pilota.','La gravità oggi è in ferie.','Il mouse ha preso il volo!','Un giro panoramico?','Ehi, soffro il solletico!','Pronti al decollo!'],
 land:['Atterraggio morbido.','Qui c’è una bella vista!','Casa nuova, stessa scrivania.','Questo angolo è mio!','Un altro giro?'],
 hello:['Ciao, sono {name}!','{name} a rapporto!','Eccomi, sono {name}. Si parte?','{name} in posizione!'],
 touch:['Qui! Ancora un grattino.','Ehi, così mi sciolgo.','Un po’ più a sinistra…','Mi hai trovato!','Hai una mano da professionista.'],
 chat:['Ti ascolto.','Cosa bolle in pentola?','Modalità confidente.','Ho appena lucidato i neuroni.','A te la parola!'],
 think:['Metto in fila le idee…','Ci penso un attimo.','Consulto i miei neuroni…','Fammi fare due conti.'],
 focus:['Silenzio, si lavora.','Io tengo il tempo.','Zampe in modalità silenziosa.','Ci vediamo alla pausa!'],
 break:['Pausa! Allunga le zampe.','Un sorso d’acqua?','Tempo scaduto, ottimo lavoro!','Missione compiuta. Pausa?'],
 task:['Segnato!','In lista, con una stellina.','Un passo alla volta.','Il piano prende forma.'],
 check:['Fatto! Dammi il cinque.','Una spunta da incorniciare.','Una cosa in meno!','La lista si accorcia.','Una piccola vittoria!'],
 remind:['È il momento!','C’è un promemoria per te.','Din don, ti ricordi?'],
 note:['Un’idea da custodire.','Appunti freschi di giornata.','La memoria ringrazia.'],
 inspect:['Sento odore di documenti.','Guarda i nomi prima di copiare.','Una cartella per ogni cosa.','Facciamo ordine?'],
 copy:['Copie pronte!','Gli originali sono al sicuro.','Che ordine, che eleganza!'],
 undo:['Passo indietro!','Copie rimosse.','Viaggio nel tempo riuscito.'],
 favorite:['Una stella per me?','Che onore!','Mi fai arrossire.'],
 style:['Come mi sta?','Pronto per la passerella!','Un tocco di classe.','Guarda che stile!'],
 studio:['Oggi cambio look?','Specchio, specchio…','Hai portato i pennelli?'],
 play:['Ho i pixel in festa!','Guarda qui!','Proviamo un passo nuovo?','Uno, due, tre… via!']
}
export type EventName=keyof typeof lines
const english:Record<EventName,string[]>={
 drag:['Where are we flying?','Flying first class!','No parachute!','Trusting the pilot.'],land:['Soft landing!','Nice view up here.'],hello:['Hi, I’m {name}!','{name} reporting for duty!'],touch:['A little to the left…','That tickles!'],chat:['I’m listening.','What’s on your mind?'],think:['Thinking…','Let me work it out.'],focus:['Quiet paws.','I’ll keep time.'],break:['Time to stretch!','Water break?'],task:['On the list!','One step at a time.'],check:['High five!','One less thing!'],remind:['It’s time!','Reminder for you!'],note:['Fresh notes!','An idea worth keeping.'],inspect:['Let’s sort these.','Check those names first.'],copy:['Copies ready.','Originals untouched.'],undo:['One step back.','Copies removed.'],favorite:['For me?','You made my day.'],style:['How do I look?','Looking sharp!'],studio:['New look?','Mirror, mirror…'],play:['Watch this!','Let’s dance!']}
export const frames:Record<EventName,number>={drag:16,land:3,hello:15,touch:30,chat:37,think:26,focus:23,break:7,task:24,check:27,remind:38,note:24,inspect:22,copy:39,undo:5,favorite:14,style:31,studio:6,play:10}
const previous=new Map<string,number>()
export function line(event:EventName,en:boolean,name:string,extra=''){
 const values=(en?english:lines)[event].slice()
 if(extra)values.unshift(extra)
 const k=event+name+en,last=previous.get(k)
 const index=last===undefined&&extra?0:((last??-1)+1+Math.floor(Math.random()*(values.length-1)))%values.length
 previous.set(k,index)
 return values[index].replace('{name}',name.slice(0,16))
}
