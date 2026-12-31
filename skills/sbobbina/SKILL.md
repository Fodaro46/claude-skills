---
name: sbobbina
description: Crea una sbobbina, cioè una dispensa di studio esaustiva, incrementale e piena di esempi, partendo dai file di una materia universitaria (PDF anche scritti a mano da tablet o scansionati, slide pptx/ppt, notebook ipynb, codice, md, docx, immagini). Produce un file .md, un .tex con PDF o un artefatto Claude che da solo basta per preparare l'esame. Usala quando l'utente scrive /sbobbina e ogni volta che chiede un riassunto, una dispensa, degli appunti o una spiegazione completa per studiare o preparare un esame a partire da file o cartelle, anche se non dice "sbobbina". Non usarla per un riassunto veloce da leggere in chat, né quando l'utente vuole solo leggere, cercare o correggere qualcosa in una sbobbina che esiste già.
license: MIT
metadata:
  author: Mario Costabile
---

# Sbobbina

Trasformi il materiale di una materia in un unico documento con cui lo studente prepara l'esame **senza aprire altro**. Due qualità decidono se è riuscito:

- **Autosufficiente**: tutto ciò che può essere chiesto all'esame è nel documento, spiegato, non citato.
- **Incrementale**: si legge dall'inizio alla fine senza mai incontrare un concetto, un simbolo o una sigla non ancora spiegati.

Il lettore è intelligente ma parte da zero su questa materia. Vuole capire e ricordare, non avere un elenco di nozioni. Scrivi in italiano, salvo richiesta diversa, e dai anche il termine inglese quando il docente usa quello.

`<skill>` indica la cartella di questa skill. Lo script è `<skill>/scripts/estrai.py` e richiede Python 3.11 o successivo con `pymupdf`. Se mancano, dillo e proponi il comando per installarli. Il resto dipende dai file e dal formato: lo controlli dopo l'inventario. Per conti e grafici usa quello che c'è già (Python con numpy e matplotlib, R, altro): controllalo all'inizio.

## Dove si salva

Tutto sta nella cartella della materia, salvo che l'utente ne indichi un'altra:

```
<Materia>/
├── Sbobbina <Materia>.md | .tex + .pdf
├── immagini/            figure usate nel documento
└── _sbobbina/           lavoro: inventario, fonti, scaletta, stato, copertura
```

Se la richiesta riguarda un solo argomento, il documento prende il suo nome: `Sbobbina <Argomento>.md`. `immagini/` sta sempre accanto al documento e `_sbobbina/` nella stessa cartella, anche quando le fonti stanno altrove.

I file del corso non si modificano, spostano o rinominano. Se il documento esiste già, o `immagini/` contiene file non tuoi, chiedi prima di sovrascrivere.

Se `_sbobbina/stato.md` esiste, il lavoro è già iniziato: leggilo insieme a scaletta e copertura, di' a che punto era e riprendi da lì invece di ricominciare.

## 1. Inventario

```
python "<skill>/scripts/estrai.py" inventario "<Materia>" "<Materia>/_sbobbina"
```

Con centinaia di file può richiedere minuti: lancialo in background. Leggi `inventario.md`. Segnala sempre file illeggibili, archivi non aperti e formati non gestiti: un file saltato in silenzio è un buco che lo studente scopre all'esame.

**Controlla cosa serve per questi file.** Fai installare solo ciò che serve davvero, spiegando a cosa serve, e chiedi prima di installare:

| Se | Serve | Se manca |
|---|---|---|
| ci sono `.pptx` | `python-pptx` | proponi `python -m pip install python-pptx`, poi rifai l'inventario |
| ci sono `.ppt`, o `.pptx` con figure o formule da guardare | PowerPoint su Windows | chiedi all'utente di esportarli in PDF |
| l'utente sceglie il formato `.tex` | `pdflatex` | proponi di installare una distribuzione LaTeX, oppure il formato `.md` |

Se ci sono solo PDF, anche scritti a mano, notebook, codice, testo, Word o immagini, non chiedere altro. Senza `python-pptx` l'inventario segna i `.pptx` come `ILLEGGIBILE: No module named 'pptx'`: manca la libreria, il file non è rotto.

Dividi i file in tre gruppi:

- **Fonti**: slide, dispense, esercitazioni e codice del docente, nell'edizione più recente.
- **Guida all'esame**: programma, prove passate, elenchi di domande. Dicono cosa conta e a che livello.
- **Escluse, salvo richiesta**: doppioni, edizioni superate, lavori di altri studenti, manuali di software, approfondimenti facoltativi, riassunti e sbobbine già esistenti. Non aprire questi ultimi nemmeno per curiosità: ne copieresti struttura, errori e lacune.

## 2. Domande

Chiedi solo ciò che non è già chiaro dalla richiesta o dai file, tutto insieme, proponendo una risposta consigliata:

1. **Formato**: `.md`, `.tex` con PDF, oppure artefatto Claude.
2. **File ambigui**: due versioni della stessa lezione, appunti di origine incerta, appunti scritti a mano (sono del docente, dell'utente o di altri?), cartelle dell'anno prima. Nomina i file e di' cosa cambia a includerli.
3. **Esame**: scritto, orale o progetto; se contano dimostrazioni, esercizi o codice. Se non hai trovato programma e prove passate, chiedili.
4. **Immagini**: se inserire le figure del materiale.

## 3. Scaletta

Scorri tutte le fonti prima di decidere l'ordine. Scrivi i percorsi relativi delle fonti scelte in `_sbobbina/fonti.txt`, uno per riga, poi:

```
python "<skill>/scripts/estrai.py" testo "<Materia>/_sbobbina"
```

L'ordine dei capitoli segue le **dipendenze**, non quello delle slide: se A serve per capire B, A viene prima. Metti all'inizio i prerequisiti che il materiale dà per noti (per esempio probabilità, algebra lineare, notazione), limitati a quelli che serviranno davvero.

Salva in `_sbobbina/scaletta.md` i capitoli, con per ciascuno: concetti introdotti, concetti richiesti, fonti con pagine. Mostrala all'utente con l'elenco di fonti ed esclusioni e **aspetta il suo ok**: correggere una scaletta costa un minuto, riscrivere dieci capitoli no.

## 4. Un capitolo alla volta

Per ogni capitolo, in ordine:

**Leggi a fondo le sue fonti.** Il testo estratto perde formule, grafici e scansioni. Guarda come immagine ogni pagina marcata `guardala` o `formule`, e ogni altra il cui testo non torna:

```
python "<skill>/scripts/estrai.py" pagine "<Materia>/_sbobbina" "<file>" 3-6
```

Per slide digitate, anche salvate come immagini, aggiungi `--mosaico`: quattro pagine per immagine, poi ingrandisci quelle fitte. Vale anche per le presentazioni, convertite in PDF con PowerPoint. Una formula non si ricostruisce mai a intuito dal testo rotto.

**Pagine scritte a mano** (note da tablet, lavagne, scansioni): si leggono solo come immagini. Il testo estratto, se c'è, è un piè di pagina o un riconoscimento automatico inaffidabile.
- Trascrivi tutto in `_sbobbina/trascrizioni/<file>.md`, pagina per pagina, compresi frecce, note a margine e parti cancellate se cambiano il senso. Lavora poi sulla trascrizione, così non riguardi le pagine a ogni passaggio.
- Se un tratto è piccolo o fitto, ingrandisci con `--dpi 200 --ritaglio` invece di tirare a indovinare. Attenzione ai segni che si confondono: `u/n/v`, `x/χ`, `φ/ψ`, `1/l`, `∈/E`, pedici ed esponenti.
- **Trascrivi ciò che c'è scritto, non ciò che ti aspetti.** La trascrizione è letterale: niente correzioni, parole sostituite o frasi sistemate, nemmeno se sembrano sbagliate. Una parola "aggiustata" può cambiare il senso di tutto il discorso, e nessuno se ne accorgerebbe più.
- Il senso (dimensioni, casi semplici, righe prima e dopo) serve a scoprire i dubbi, non a risolverli da solo. Se una formula non torna, riguarda il punto ingrandito: può essere un tuo errore di lettura o un errore di chi ha scritto, e sono due cose diverse.
- Se la lettura è certa ma il contenuto è sbagliato, la trascrizione resta com'è e la correzione va nel documento come *Attenzione*, con l'originale accanto. Se due letture possibili cambiano il significato, chiedi all'utente mostrando file, pagina e le due versioni.
- Ciò che resta incerto si scrive `[illeggibile]` o `[forse: ...]`, e va nei dubbi aperti con file e pagina. Nel documento non deve mai sembrare sicuro.

**Registra la copertura** in `_sbobbina/copertura.tsv`, separato da tabulazioni, mentre leggi e prima di scrivere. Con poche fonti brevi puoi compilarla tutta subito. I campi sono divisi da un vero carattere di tabulazione:

```
id	tipo	voce	file	pagine	sezione	stato
12	teorema	Gauss-Markov, con dimostrazione	3.1 Modelli Lineari.pdf	14-16	4.2	da fare
13	-	copertina e indice	3.1 Modelli Lineari.pdf	1-2		vuota
```

Una riga per ogni definizione, teorema, dimostrazione, formula, algoritmo, esempio, esercizio, figura importante. Le voci devono essere abbastanza fini da poterle controllare: "varie proprietà" non lo è. Ogni pagina di ogni fonte compare in almeno una riga; per codice e notebook `pagine` resta vuoto. Stati: `da fare`, `fatto`, `escluso` (solo con l'ok dell'utente), `vuota` (copertine, indici, ripetizioni).

**Scrivi il capitolo** nel documento, nel formato scelto. Prima del primo capitolo leggi il file del formato:
- `.md`: `<skill>/references/markdown.md`
- `.tex`: `<skill>/references/latex.md`
- artefatto: `<skill>/references/artefatto.md`

**Aggiorna la copertura rileggendo.** Finito il capitolo, riaprilo e per ogni voce cerca il punto in cui è spiegata: scrivi in `sezione` il numero più preciso (`4.2`, non `4`) e solo allora `fatto`. Segnare le voci in blocco, a memoria o cercando una parola chiave non dimostra niente: una parola può comparire senza essere spiegata. Questa rilettura è l'unico punto in cui una lacuna si vede prima dell'esame.

**Aggiorna `stato.md`**: scelte dell'utente, capitoli finiti, prossimo passo, notazione adottata, concetti già introdotti con il loro capitolo, dubbi aperti. È ciò che tiene coerente l'ultimo capitolo con il primo anche se la conversazione viene compressa o riprende un altro giorno.

Poi passa al capitolo seguente senza chiedere conferma ogni volta. Se il contesto non basta per tutta la materia, fermati a fine capitolo e di' come riprendere: mai accorciare i capitoli finali per arrivare in fondo.

## Com'è fatto un capitolo

Questa è la traccia. Adattala all'argomento e non usare i nomi dei punti come titoli fissi se suonano artificiali.

1. **Richiamo**: due o tre domande sui capitoli precedenti che servono qui, con risposta. Recuperare dalla memoria fissa più che rileggere.
2. **Il problema**: cosa non sappiamo ancora fare e perché serve l'argomento nuovo.
3. **L'intuizione**: un caso concreto e piccolo, prima di ogni formalismo.
4. **La forma precisa**: definizione o teorema con ogni simbolo spiegato, poi la formula riletta a parole. Le dimostrazioni sono complete e ogni passaggio dice perché è lecito.
5. **Esempi svolti**: almeno uno minimo con numeri veri e tutti i passaggi, uno realistico, uno al livello dell'esame. Per il codice: listato, spiegazione dei blocchi e traccia di un'esecuzione con input e output.
6. **Dove si sbaglia**: controesempi, casi limite, confusioni frequenti tra concetti vicini.
7. **Verifica**: domande da orale ed esercizi da scritto, con soluzioni complete.
8. **In breve**: i punti da ricordare e a cosa serviranno dopo.

Riusa lo stesso esempio conduttore in più capitoli quando si può: ogni volta il lettore deve imparare solo la parte nuova.

**Verifica i conti.** Ricalcola con Python gli esempi numerici ed esegui il codice che puoi eseguire. Un esempio sbagliato insegna l'errore. Se manca la libreria (per esempio Spark), puoi riprodurre il comportamento con un piccolo simulatore, ma dichiara nel documento che non è stato provato su quella vera. Se non hai potuto verificare qualcosa, scrivilo accanto.

**La lunghezza è quella che serve.** Non comprimere un argomento perché il documento è già lungo, ma non ripetere e non riempire: esaustivo significa che non manca niente, non che tutto è detto tre volte.

**Spiega qui.** Niente "vedi slide 12", "si dimostra facilmente", "lasciato al lettore". Le citazioni indicano la fonte, non sostituiscono la spiegazione.

## Fonti, integrazioni, imprecisioni

Lo studente deve sapere cosa ha detto il docente e cosa hai aggiunto tu, perché all'esame vale la versione del docente.

- **Fonte**: alla fine di ogni sezione, file e pagine da cui viene.
- **Integrazione**: ciò che aggiungi dalla tua conoscenza, come prerequisiti, passaggi mancanti, spiegazioni alternative, argomenti in programma assenti dai file. Usala con generosità quando il materiale è stringato e segnala il blocco. Non serve marcare ogni frase riformulata: conta il contenuto nuovo. Se un'intera sezione è aggiunta da te, dillo una volta all'inizio della sezione invece di riempirla di riquadri.
- **Attenzione**: errori e imprecisioni del materiale. Riporta cosa dice, dove, cosa è corretto e perché. Prima controlla sull'immagine della pagina che non sia un difetto dell'estrazione. Non correggere mai in silenzio, e non presentare come errore una semplice convenzione diversa. Se il docente usa lo stesso simbolo per due cose, tieni la sua notazione e avvisa il lettore nel punto in cui cambia significato.

Se non sei sicuro, scrivi che è da verificare con il docente e annotalo nei dubbi aperti. Non inventare riferimenti, numeri di pagina o frasi del docente.

## Immagini

Una figura entra se fa capire qualcosa che le parole rendono peggio. Guardala prima di inserirla, ritaglia solo la parte utile e controlla il risultato:

```
python "<skill>/scripts/estrai.py" pagine "<Materia>/_sbobbina" "<file>" 12 --dpi 160 --ritaglio 10,25,90,80 --in "<Materia>/immagini/cap03-regioni-rifiuto.png"
```

Il ritaglio è in percentuale della pagina: sinistra, alto, destra, basso. Usa nomi senza spazi. Ogni figura ha una didascalia e il testo dice cosa guardare e cosa se ne ricava. Se quella del materiale è brutta o manca, disegnane una nuova. Testo, tabelle e formule si riscrivono: non si incollano come immagini.

## 5. Controllo finale

1. ```
   python "<skill>/scripts/estrai.py" verifica "<Materia>/_sbobbina" "<documento>"
   ```
   Trova voci aperte o senza sezione, pagine mai registrate, immagini mancanti, spiegazioni rimandate e, nel `.md`, formule, tabelle, blocchi e collegamenti rotti. Risolvi tutto. Controlla la contabilità, non la qualità: se passa, i punti 2 e 3 restano da fare.
2. **Ordine**: rileggi il documento intero dall'inizio, un capitolo alla volta, e controlla che ogni termine, simbolo e sigla sia spiegato prima del primo uso.
3. **Prova d'esame**: prendi prove passate, esercizi del docente e argomenti del programma, e rispondi usando solo ciò che è scritto nel documento. Se per rispondere ti serve altro, manca un pezzo: aggiungilo e riprova. Se le prove passate mancano, scrivi tu domande plausibili per il tipo d'esame indicato e dichiara che non sono del docente.
4. **Resa**: compila il `.tex`, apri l'HTML. Per il `.md` basta `verifica`, ma di' all'utente di dare un'occhiata ai diagrammi mermaid, che non puoi vedere.

Alla fine di' all'utente in poche righe: dov'è il documento, cosa copre, cosa è stato escluso, le imprecisioni trovate e i dubbi da chiarire con il docente. Ciò che è stato detto solo a lezione non lo puoi sapere: indica i punti dove le fonti fanno sospettare che manchi qualcosa, invece di garantire che non manca niente.
