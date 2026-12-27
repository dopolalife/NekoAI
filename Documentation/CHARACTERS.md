# Creare un compagno

Apri Studio e importa un PNG, WebP o GIF quadrato fino a 4 MB oppure un file .nekopack. I fogli con più fotogrammi richiedono il pacchetto. I personaggi vengono aggiunti alla raccolta locale. Rinomina il compagno, scegli la voce e l'aspetto e premi Esporta per conservare una copia. Il formato di scambio è limitato ai dati del personaggio, alla griglia e all'asset. Le preferenze di voce e gli accessori rimangono locali all'importazione.

## Schema v1
Un file UTF-8 è un oggetto JSON con version numerico 1, name, author, license, personality testuali, fps, columns, rows interi fra 1 e 64 e asset come data URL base64 di immagine PNG, GIF o WebP. Ogni lato dell’immagine può arrivare a 4096 px, le celle devono essere quadrate. Usa solo immagini originali o con autorizzazione. L'importatore legge campi noti e non accetta URL remoti, HTML, SVG né codice eseguibile. Non esegue una scansione antivirus.

Vedi CharacterStore/Kitsune.nekopack. Le righe seguono Assets/Animations/rows.json dall'indice zero. Gli sprite inclusi hanno 24 colonne, 41 righe, celle da 96 px. Una riga assente ricade su Riposo. Per modificare i disegni da sorgente vedi BuildScripts/art/README.md. Il catalogo iniziale associa lo stesso nome ai PNG e ai file di configurazione. Aggiungi i crediti in ogni pacchetto. Un contributo passa da revisione manuale della licenza e test prima dell’inclusione.
