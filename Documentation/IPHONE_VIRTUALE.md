# iPhone virtuale sul Mac

Usiamo il Simulatore ufficiale Apple incluso in Xcode. Non è un clone dei dati del tuo iPhone personale e non è una cornice web presentata come iOS.

Sul Mac controllato il 27 dicembre 2026: macOS 26.6.2, Xcode assente, simctl non disponibile. La pagina ufficiale di Xcode è stata aperta nell’App Store. Il download non è stato avviato dall’assistente. Prima dell’installazione serve spazio sufficiente anche per il runtime iOS, oltre all’app Xcode. Non vengono eliminati documenti o applicazioni personali per fare spazio.

1. Installa Xcode gratuito da https://apps.apple.com/it/app/xcode/id497799835 e completa il primo avvio. Eventuali password o conferme di sistema vanno inserite direttamente nei pannelli Apple.
2. In Xcode > Settings > Components seleziona un runtime iOS e installalo. Le etichette possono cambiare con la versione.
3. L’avviatore usa `BuildScripts/iphone_simulator.py`: controlla la presenza reale di Xcode e di un runtime, crea il dispositivo “NekoIA iPhone”, avvia il Simulatore e apre la beta mobile in Safari.

Il sito mostra la beta web reale. Il progetto nativo iOS è in Source/Mobile/ios e richiede una successiva compilazione e verifica con Xcode. Nessuna compilazione o installazione su iPhone fisico è stata dichiarata completata. Il Simulatore non include l’intero ecosistema di app e servizi del telefono personale.

Documentazione Apple: https://developer.apple.com/documentation/safari-developer-tools/installing-xcode-and-simulators
