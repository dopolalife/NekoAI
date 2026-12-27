# NekoAI Mobile · 0.1.0-beta.2

Compagno per telefono sviluppato con React, TypeScript e Capacitor 8.7.2. Il desktop resta Tauri 2. Questa beta mobile comprende 25 compagni originali con selezione singola, battute al tocco, timer focus, note cifrate e chat temporanea con endpoint HTTPS compatibile OpenAI.

La prima distribuzione è una **web app installabile dalla schermata Home**, tramite il sito ufficiale. I progetti Android e iOS sono inclusi, ma non costituiscono una release App Store o Google Play. Il collaudo comprende Chromium mobile, installazione e avvio su emulatore Android e compilazione/installazione della beta iOS nel Simulatore Apple. La schermata iniziale iOS è stata acquisita e verificata; non sono test su telefoni fisici. Non promettiamo personaggi sovrapposti alle altre app su iPhone.

## Avvio dal telefono

Apri https://dopolalife.github.io/NekoAI/mobile/ e usa il menu del browser per aggiungerla alla schermata Home. Attendi il caricamento completo iniziale per l’uso offline. Compagni, timer e note funzionano senza internet; la chat richiede un provider configurato e può avere costi. Nessun modello AI locale viene eseguito sul telefono nella beta.

## Dati e permessi

La chiave API e la conversazione restano in memoria. La chiave viene rimossa quando la pagina passa in secondo piano; non viene salvata in localStorage. Ogni richiesta AI richiede conferma e invia personalità e ultimi dieci messaggi al provider scelto. Sul web l’endpoint deve supportare CORS; l’app nativa usa CapacitorHttp. Redirect automatici e URL non HTTPS sono esclusi. Le risposte sono soltanto testo: nessuna esecuzione di azioni o HTML.

Le note sono salvate solo dopo il pulsante Salva, con AES-GCM e una chiave derivata dalla passphrase tramite Web Crypto PBKDF2. Sale e nonce sono generati con crypto.getRandomValues; la chiave non è esportabile. La passphrase non è recuperabile. Il blocco in background elimina il testo e la chiave dalla memoria; salva prima di cambiare app. Cancellare i dati o disinstallare può eliminare le note. Il timer usa un orario di fine e si riallinea alla riapertura, senza promettere notifiche in background. Voce disponibile solo se il dispositivo espone voci locali.

Android richiede soltanto INTERNET e disattiva backup automatico e HTTP in chiaro. Nessun ascolto o cattura dello schermo continui. Nessuna pubblicità o telemetria di prodotto. Lo storage del browser è soggetto ai limiti del dispositivo: evitare note essenziali senza una copia separata nella prima beta.

## Build

Node 24+, Python 3 e prerequisiti nativi del sistema. [Documentazione Capacitor](https://capacitorjs.com/docs/getting-started/environment-setup).

```sh
npm ci
python3 prepare.py
npm run build
python3 prepare.py --finish
CAP_TELEMETRY_DISABLED=1 npx cap sync
```

Android: aprire `android` con Android Studio oppure eseguire il wrapper Gradle con Java 21 e Android SDK 36. Il workflow Mobile beta checks compila un APK di sviluppo e ne prova installazione e avvio su emulatore Android. L’APK di sviluppo non è firmato con una chiave stabile di distribuzione e non viene pubblicato come versione ufficiale: prima di un rilascio nativo servono chiave privata custodita, test su telefono, verifica dei permessi e istruzioni di aggiornamento.

iOS: aprire `ios/App/App.xcodeproj` con Xcode completo, scegliere un simulatore; per un telefono fisico configurare anche il team di firma. Xcode completo e runtime iOS 27.3 sono stati installati e la build Debug del simulatore ha superato compilazione, installazione e verifica visiva della schermata iniziale. Non sono presenti certificati di produzione Apple. Per il simulatore non è necessario selezionare un team a pagamento; per telefoni fisici valgono i requisiti di firma Apple. I progetti generati sono stati personalizzati con icone e schermata di avvio Neko. Nessun account o servizio a pagamento attivato.

Test browser: `Tests/mobile.py` dalla radice del progetto, con Playwright e Chromium installati. La risposta chat del test è controllata; non rappresenta una prova con chiavi reali.
