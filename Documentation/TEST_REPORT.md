# Verifiche beta 0.1.0-beta.2

Controlli del 27 dicembre 2026. Le prove del frontend usano dati sintetici e un bridge Tauri esplicitamente sostituito dal test: non sono prove native di AI o sistema operativo.

| Prova | Risultato |
| --- | --- |
| TypeScript e Vite desktop | Superati; restano avvisi di bundling di lucide-react |
| Test Rust | 7 superati: documenti, anteprime Office, archivio cifrato, parser streaming e voce PCM |
| Interfaccia desktop | 25 schede, selezione singola, ricerca vuota, 6 sezioni su 750/990/1280 px; nessun errore JavaScript |
| Stato AI | Pronto, modello assente e Ollama offline verificati con risposte controllate del bridge |
| Chat | Invio, modifica con sostituzione del ramo e rigenerazione verificati con bridge di test |
| Sito locale | 360/390/768/1440 px, IT/EN, temi manuale e automatico, filtri, dialoghi, menu e ancore superati |
| Pacchetti personaggi sul sito | Download locale confrontato byte per byte con Neko.nekopack; smoke test anche su Yuki |
| Build macOS | Binario universale arm64 + x86_64 compilato in modalità release |
| Firma app macOS | Firma ad hoc verificata; nessun Developer ID né notarizzazione |
| DMG | Integrità verificata con hdiutil; montaggio in sola lettura, copia dell’app e verifica firma superati |

Le animazioni erano state verificate nella revisione precedente sui 25 personaggi e 24.600 fotogrammi; in questo aggiornamento gli sprite non sono stati ridisegnati. Non sono stati verificati su hardware reale Windows, Linux, Mac Intel, iPhone o Android. I provider AI esterni non sono stati contattati con credenziali reali durante questi test. La sintesi vocale e l’uso in background dipendono dal sistema e dalle voci installate. Nessun aggiornamento automatico firmato è attivo nella beta.

Gli screenshot dei test in Tests/captures, quando presenti, rappresentano il frontend con bridge controllato. Non rappresentano un collegamento reale a un modello AI.

Avvio nativo Mac: rilevata finestra NekoAI 990 × 701 px dopo il lancio della copia installata. La cattura della finestra non è riuscita; nessuno screenshot nativo della beta.2 viene dichiarato. Ollama non raggiungibile durante questa sessione: nessun test AI locale live dichiarato.

## Beta mobile web 0.1.0-beta.1

Superati compilazione TypeScript/Vite, 25 compagni con selezione singola, cinque sezioni su 360/390/430 px, pausa e ripresa del timer, salvataggio e riapertura delle note cifrate con passphrase, rifiuto della passphrase errata, assenza della chiave API da localStorage e risposta chat controllata nel test. Dopo aver corretto la navigazione iniziale della cache, superati anche riavvio offline dal service worker e riapertura delle note offline. Nessun test nativo Android/iOS o chiamata a provider reale dichiarato. Per i requisiti e i limiti vedere Source/Mobile/README.md.

## Pubblicazione desktop e sito

Release pubblica v0.1.0-beta.2 creata. DMG scaricato dall’URL pubblico e confrontato SHA-256 con l’originale: identici. GitHub Pages distribuito con esito success. Sito pubblico verificato HTTP 200 su 390 e 1440 px, 25 schede, Neko iniziale, URL effettivo della beta e download del pacchetto Neko confrontato byte per byte. Nessun errore JavaScript o HTTP del sito rilevato. Le piattaforme senza pacchetto verificato sono mostrate come non disponibili.

Ripetuti i test mobile dopo l’allineamento a Capacitor 8.7.2: superati. Il template ufficiale usa Android SDK 36; le dipendenze installate hanno riportato zero vulnerabilità nell’audit npm della sessione. Questo non sostituisce il collaudo nativo o una revisione completa di sicurezza. La beta mobile pubblica è stata controllata HTTP 200, con 25 compagni, Neko iniziale e riavvio offline controllato dal service worker.

## Beta iOS nativa e Reel — 27 dicembre 2026

Runtime iOS 27.3 arm64 installato e dispositivo NekoIA iPhone creato con gli strumenti ufficiali Apple. Superate risoluzione SwiftPM Capacitor 8.7.2, compilazione Debug, installazione e lancio di org.nekoai.mobile (0.1.0, build 2). La schermata iniziale è stata verificata visivamente e acquisita in Media/iOS-beta2-simulator.png. Le prime catture, prese prima del completamento del caricamento, erano vuote; una cattura successiva e la registrazione mostrano l’interfaccia completa. L’attesa al primo avvio resta un punto da ottimizzare.

Registrati 18 secondi della vera app nel Simulatore, con personaggio animato. Video Reel 1080 × 1920 H.264/AAC 48 kHz: decodificati tutti i 540 fotogrammi senza errori, esaminati quattro fotogrammi del montaggio e verificati 20 campioni distinti della regione animata. Musica originale già presente nel progetto. Video conservato come bozza locale; nessuna nuova pubblicazione o modifica della precedente programmazione social.

Non sono stati verificati iPhone fisici, registrazione del microfono, provider AI reali o distribuzione TestFlight/App Store. Il lancio riuscito non equivale al collaudo di tutte le funzionalità native.

Superate anche compilazione Release per iOS Simulator, installazione tramite avviatore e verifica visiva della schermata iniziale della build ottimizzata. L’avviatore incluso contiene quella build; la registrazione Reel è stata realizzata con la build Debug precedente, della stessa versione e con la stessa interfaccia. La build del simulatore non è un’IPA per iPhone fisici.
