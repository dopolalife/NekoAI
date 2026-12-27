# Dati e permessi nella beta

L'app non installa strumenti di analytics e non richiede un account locale. Non ascolta il microfono, non legge lo schermo e non esegue comandi prodotti dal modello. Non è progettata come confine di sicurezza contro programmi malevoli già attivi con i permessi dell'utente.

## Archivio
La directory dati dell'app è org.nekoai.companion in Library/Application Support su Mac, AppData/Roaming su Windows e generalmente ~/.local/share su Linux. neko.sqlite conserva lo stato persistente in un record cifrato AES-256-GCM. La chiave viene generata localmente e affidata a Keychain, Gestione credenziali o Secret Service. Interrompere l’accesso al portachiavi può rendere il contenuto illeggibile. Nessun recupero remoto. Dopo aver sostituito un’app con firma ad hoc il Mac può chiedere conferma per accedere al portachiavi. Verifica il programma richiedente prima di consentire l’accesso.

La directory organizer contiene un registro cifrato separato per l’annullamento. Eliminandola si perde la possibilità di annullare le copie. I documenti e le copie rimangono nel filesystem. Le esportazioni JSON e Markdown sono in chiaro e non includono chiavi API. Le chat temporanee non entrano nello stato persistente. Le conversazioni già inviate a un servizio possono essere soggette alle sue regole di conservazione. Il file WAV per la riproduzione macOS è temporaneo in una cartella privata, con rimozione alla fine della riproduzione. Un arresto improvviso può lasciare file temporanei.

## Rete
Ollama usa 127.0.0.1 sulla porta 11434. Usa un'istanza fidata con modelli realmente locali e disabilita le funzioni cloud di Ollama se necessiti di isolamento. NekoAI filtra il nome dei modelli cloud ma non può controllare l'instradamento interno di server terzi. Installazione e download del modello richiedono internet. L'elenco dei modelli è interrogato al rilevamento e prima della chat locale.

OpenAI, Anthropic, Gemini, OpenRouter ed endpoint HTTPS compatibili vengono contattati soltanto su richiesta. Il consenso è richiesto per ogni invio remoto. L’invio comprende personalità e fino a dodici messaggi inclusi gli allegati testuali nel contesto. Scegli una nuova chat quando cambi fornitore. Usa solo URL affidabili senza credenziali nella query. Il testo dei documenti è separato dalle istruzioni con marcatori e trattato come non fidato. Questo non elimina il rischio di risposte fuorvianti. Il modello non dispone di strumenti per modificare file o avviare programmi.

## Limiti
I parser non sono una sandbox completa. PDF in sottoprocesso con timeout, Office XML con limiti di lettura, OCR solo per immagini con Tesseract installato. Evita documenti o immagini di provenienza incerta. Le proposte usano regole locali. Il visualizzatore Markdown non carica immagini remote dei messaggi. Non esiste ancora un servizio di aggiornamento automatico.
