# NekoAI · Website

Apri `index.html` direttamente dal disco. Il sito locale non interroga GitHub. I dati dei preferiti, della lingua e del tema restano nello spazio del browser se è disponibile.

## Rigenerare il sito

Dalla radice del progetto esegui `python3 Website/build.py` con Python 3.9 o successivo. Lo script sincronizza catalogo, sprite, icona e pacchetti. Se hai uno screenshot reale puoi inserirlo in `Website/media/app.png` prima di rigenerare il sito. Senza GITHUB_REPOSITORY i pacchetti originali vengono caricati singolarmente da media/offline per i browser che impediscono il download diretto da file locali. La build locale rileva i file NekoAI* nelle sottocartelle macOS, Windows e Linux di Installers alla radice del progetto. I collegamenti relativi funzionano mantenendo Website accanto a Installers. Nessun installer viene copiato nel sito. Rigenera il sito dopo ogni modifica ai pacchetti.

Per GitHub Pages esegui lo stesso comando nel runner GitHub Actions con `GITHUB_REPOSITORY` fornito dall'ambiente. Distribuisci i file HTML, JS, CSS e la cartella media. Configura la sorgente di Pages su GitHub Actions. Il sito usa l'API GitHub delle release pubbliche e cerca la prima versione con allegati, comprese le prerelease. Verifica gli installer, le firme e le impronte prima di pubblicare la release. Il sito controlla solo origine dell'URL, estensione e dimensione dichiarata e non autentica i binari. Gli ZIP con Windows o win64 nel nome vengono considerati portatili Windows. Il sito propone il download diretto per Mac solo con pacchetto Universal, perché il browser non distingue sempre Intel e Apple Silicon. Le altre opzioni rimangono nelle schede delle piattaforme. Se GitHub non risponde viene usato l’elenco pubblico recuperato durante la build, quando presente, indicandone la provenienza. In assenza di release compare il vero link alla pagina GitHub Releases. Con la cartella locale aperta direttamente, il sito non effettua richieste automatiche a GitHub.

## Materiale originale

Dalla cartella Website, `python3 garden.py` genera il paesaggio primaverile della pagina iniziale. Il paesaggio notturno del video si rigenera con `python3 scene.py`. `python3 trailer.py` ricrea banner, GIF e video muto dei personaggi dai fogli sprite. Richiedono Pillow e, per il secondo, imageio-ffmpeg e Arial Bold di macOS (modifica il percorso del font se necessario). Il video mostra animazioni degli asset, non una registrazione dell'app. Riesegui build.py dopo la generazione.

## Verifiche

Con Playwright Python e Chromium installati, esegui `python3 smoke.py` nella cartella Website dopo la build locale senza repository. Copre i formati desktop e mobile, la selezione di un personaggio, la ricerca, la scheda animata, il cambio di lingua e tema, i preferiti e il confronto binario di un pacchetto scaricato. Per verificare la distribuzione pubblica serve una release reale.

Con accesso a internet, esegui anche `python3 check_downloads.py` per verificare la risposta reale di GitHub, la gestione degli errori di rete e i percorsi locali alle due risoluzioni. Lo script non scarica installer né modifica il repository remoto.
