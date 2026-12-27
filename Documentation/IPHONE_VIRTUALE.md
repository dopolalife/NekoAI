# Beta iOS sul Mac

Usiamo un vero dispositivo virtuale Apple. Xcode 27 gestisce i simulatori con Device Hub; l’avviatore riconosce anche Simulator.app delle versioni precedenti.

Il 27 dicembre 2026 sono stati installati Xcode e il runtime iOS 27.3 arm64. Creato il dispositivo NekoIA iPhone e completata la migrazione iniziale. Il progetto iOS ha risolto Capacitor 8.7.2, compilato la configurazione Debug per il simulatore e installato org.nekoai.mobile, versione 0.1.0, build 2. La schermata con Neko è stata verificata con una cattura reale. Al primo avvio è stato osservato un ritardo prima della comparsa dell’interfaccia: l’ottimizzazione di quel caricamento resta da completare.

## Apertura senza terminale

Apri **Tools → NekoIA iPhone Virtuale.app** nella consegna. L’avviatore richiede Xcode completo e un runtime iOS installato. Avvia il dispositivo NekoIA iPhone in Device Hub e apre l’app nativa se installata. Se la consegna include la build del simulatore, l’avviatore la installa prima di aprirla. In assenza della build nativa viene aperta esplicitamente l’anteprima web in Safari.

In Device Hub scegli NekoIA iPhone per vedere il suo schermo. L’app ha un’icona sulla Home e si apre senza barra del browser. Il Simulatore non riproduce tutti i servizi e le funzionalità hardware di un telefono reale.

## Lavorare al progetto

Apri Source/Mobile/ios/App/App.xcodeproj in Xcode. Seleziona lo schema App e il dispositivo NekoIA iPhone, quindi Run. I file web incorporati vanno ricompilati con il flusso descritto in Source/Mobile/README.md dopo ogni modifica al frontend. Non inserire chiavi API nei sorgenti.

## Distribuzione su iPhone reali

La build per iOS Simulator non è un’IPA e non si installa su un iPhone fisico. TestFlight e App Store richiedono un account Apple Developer abilitato, App Store Connect, identificatori e certificati validi, informative e controlli Apple. Nessun abbonamento o servizio a pagamento è stato attivato. Non è stato eseguito un test su iPhone fisico né del riconoscimento vocale.

Documentazione Apple: [Device Hub](https://developer.apple.com/documentation/xcode/managing-your-simulated-and-physical-devices-in-device-hub), [runtime aggiuntivi](https://developer.apple.com/documentation/xcode/downloading-and-installing-additional-xcode-components), [TestFlight](https://developer.apple.com/testflight/).
