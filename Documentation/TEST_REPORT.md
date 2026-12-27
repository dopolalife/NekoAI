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
