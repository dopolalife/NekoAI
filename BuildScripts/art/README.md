# Atlante NekoAI

Tutte le illustrazioni sono realizzate con forme geometriche originali. I file già generati sono disponibili senza dipendenze di sviluppo. Per ridisegnarli usa Python 3.9 o successivo e Pillow 11.3.0 in un ambiente isolato. Esegui dalla radice del progetto.

```sh
python3 -B BuildScripts/art/icon.py
python3 -B BuildScripts/art/sprites.py
python3 -B BuildScripts/art/branding.py
python3 -B BuildScripts/art/test_sprites.py
```

Per aggiungere un personaggio, aggiungi una riga in fondo a `raw` in catalog.py con nome univoco senza spazi, colore principale e accento RGB esadecimali senza cancelletto, categoria e due descrizioni separate da una barra verticale. Il nuovo indice corrisponde alla posizione a partire da zero. In sprites.py disegna il personaggio nel ramo corrispondente a tale indice. Adatta la tavola dei ritratti se superi i 25 elementi. La generazione riscrive il catalogo e i pacchetti, quindi conserva le modifiche nei sorgenti.

I fogli PNG RGBA hanno celle di 96 × 96 pixel. Il rettangolo del fotogramma ha origine in (96 × colonna, 96 × riga). Le 24 colonne si leggono da sinistra a destra a 20 fotogrammi al secondo di base, variando il ritmo in base al gesto, ripetendo il ciclo quando necessario. La sequenza delle righe è in Assets/Animations/rows.json. La prima rappresenta la posa a riposo. Le altre quaranta rappresentano azioni. La traslazione sul desktop, il rilevamento dei bordi e la scelta degli stati sono responsabilità dell'applicazione.

Il test confronta i dati PNG di ogni pacchetto con il relativo foglio, verifica dimensioni, canale alfa, presenza del soggetto, trasparenza nell'angolo superiore sinistro, variazione temporale per ogni riga e assenza di righe duplicate. Serve una prova separata per verificare il comportamento sul desktop.

La palette del logo combina viola notte `#241c48`, lavanda `#b1a7ff`, ambra `#ffcb71` e menta `#70f3ec`. Il banner da 1200 × 630 pixel e la GIF mostrano i personaggi in un paesaggio originale. Il suono chime.wav è composto da tre note sintetizzate con attacco e decadimento progressivi.
