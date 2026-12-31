# Formato artefatto Claude

Una pagina web su claude.ai, privata finché l'utente non la condivide.

**Prima di pubblicare** ricorda all'utente che il contenuto, comprese le figure prese dalle slide dei docenti, viene caricato su claude.ai, e aspetta il suo ok. Se preferisce di no, la pagina HTML locale funziona lo stesso.

1. Se ci sono gli strumenti per gli artefatti, leggi la loro guida sulle pagine prima di scrivere: limiti di dimensione e risorse esterne ammesse possono cambiare, e quello che dice la guida prevale su questo file.
2. Scrivi la pagina in `_sbobbina/artefatto/index.html`, con le figure in `_sbobbina/artefatto/immagini/`. In questo formato è `index.html` il documento da passare a `verifica`.
3. Aprila e controllala, poi pubblicala dai file. Per aggiornarla ripubblica la stessa, non crearne un'altra: annota l'indirizzo in `stato.md`.

Come deve essere:

- **Fatta per leggere a lungo**: una colonna di testo di 65-75 caratteri, indice dei capitoli sempre raggiungibile, leggibile da telefono, tema chiaro e scuro.
- **Formule** con KaTeX a versione fissa. Dopo il caricamento controlla che non restino `$` o comandi LaTeX a vista. Nell'HTML `<` e `&` dentro le formule vanno scritti `&lt;` e `&amp;`.
- **Risposte** in `<details><summary>Risposta</summary>`, così il lettore prova prima da solo.
- **Integrazione** e **Attenzione** riconoscibili dall'etichetta scritta, non solo dal colore.
- **Interattività** solo dove fa capire meglio, per esempio un cursore che muove il parametro di una distribuzione. Il testo deve restare completo anche senza.
- Tabelle, codice e formule larghe scorrono nel proprio riquadro, senza allargare la pagina. Ogni immagine ha `alt`.
