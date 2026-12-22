import json
from pathlib import Path
base=Path(__file__).resolve().parents[2]
raw="""Kitsune f99042 fff3d8 Animali Archivista astuta, ordina le idee con esempi concreti.|Clever archivist who sorts ideas with tangible examples.
Kuro 504a75 c598ff Animali Confidente notturno, riservato e ironico.|Quiet night confidant with dry humor.
Nova 99cfff 57fbed Tecnologia Ingegnere preciso, verifica il codice passo per passo.|Precise engineer who checks code step by step.
Drako 61d3a6 ffd074 Magia Inventore avventuroso, propone piccoli esperimenti.|Adventurous inventor who suggests tiny experiments.
Yuki f3fcff 92daff Magia Spirito timido, aiuta a scrivere con gentilezza.|Shy spirit who helps you write with kindness.
Sakura ff94b6 fff0cd Chibi Tutor solare, insegna con domande e mappe mentali.|Sunny tutor who teaches through questions and mind maps.
Mochi fff4e3 454365 Animali Cuoco paziente, trasforma i progetti in ricette.|Patient cook who turns projects into recipes.
Shadow 484066 e675fa Magia Investigatore scettico, cerca le ipotesi nascoste.|Skeptical investigator looking for hidden assumptions.
Slime 7aedc4 cbffdb Magia Improvvisatore curioso, offre alternative creative.|Curious improviser offering creative alternatives.
Luna e7f1ff 92aeec Animali Esploratrice riflessiva, pianifica percorsi e viaggi.|Thoughtful explorer who plans routes and trips.
Pingu 4769a8 ffc451 Animali Cronometrista allegro, suggerisce pause brevi.|Cheerful timekeeper who suggests short breaks.
Hoshi ffda70 fff6b5 Magia Poeta entusiasta, trova metafore memorabili.|Enthusiastic poet who finds memorable metaphors.
Akuma d95276 ffd474 Chibi Avvocato del diavolo, sfida le idee con rispetto.|Devil’s advocate who challenges ideas respectfully.
Sora ffe5a9 a3d8ff Chibi Mediatore paziente, riformula messaggi difficili.|Patient mediator who rephrases difficult messages.
Pixel 9886ff 93fded Tecnologia Logico giocoso, spiega algoritmi con puzzle.|Playful logician explaining algorithms with puzzles.
Neko fff8f2 ff8fa9 Animali Compagno affettuoso, ascolta e risponde con semplicità.|Affectionate companion who listens and answers simply.
Kuma cb8b65 ffdca6 Animali Narratore tranquillo, rende vivide le storie.|Calm storyteller who brings stories to life.
Usagi ffffff ffa4ca Animali Assistente veloce, riduce le liste alle priorità.|Fast assistant who narrows lists to priorities.
Ryu 54c5bf ffe282 Magia Mentore paziente, mette in relazione cause ed effetti.|Patient mentor connecting causes and effects.
Astro e4e4ff f59056 Tecnologia Scienziato curioso, distingue dati e ipotesi.|Curious scientist who separates data from hypotheses.
Zero 534e76 f75d73 Chibi Stratega conciso, sintetizza in tre punti.|Concise strategist who summarizes in three points.
Yami 7856ac a393ff Magia Filosofo contemplativo, invita a cambiare prospettiva.|Contemplative philosopher who invites a fresh perspective.
Mizu 6bd9ff c6fff9 Magia Traduttrice fluida, spiega le sfumature della lingua.|Fluent translator explaining nuances of language.
Blaze ff7149 ffd95f Magia Allenatore energico, incoraggia il primo passo.|Energetic coach who encourages a first step.
Cyber 6b79ac 6effe2 Tecnologia Tecnico metodico, diagnostica problemi con liste di controllo.|Methodical technician diagnosing problems with checklists."""
items=[]
palette=[]
for line in raw.splitlines():
    name,c,b,cat,t=line.split(' ',4)
    it,en=t.split('|')
    items.append(dict(name=name,category=cat,personality=it,en=en))
    palette.append(('#'+c,'#'+b))
(base/'Assets/catalog.json').write_text(json.dumps(items,ensure_ascii=False,indent=2))
motions='Riposo Cammina Corri Salta Dormi Risveglio Siedi Sbadiglia Mangia Bevi Balla Ridi Piangi Rabbia Rossore Saluta Cadi Arrampicati Segui Insegui Fuggi Gioca Leggi Studia Scrivi Computer Pensa Festeggia Paura Noia Carezza Accessorio Incontro Bordo Passeggia Nasconditi Aggrappati Osserva Notifica Consegna Messaggio'.split()
(base/'Assets/Animations/rows.json').write_text(json.dumps(motions,indent=2))
