# Formato Markdown

Il file si apre bene in Obsidian e resta leggibile altrove.

- **Un solo `#`**, il titolo. Capitoli `## 3. Titolo`, sezioni `### 3.2 Titolo`. In cima un indice dei capitoli con collegamenti: `[[#3. Titolo]]`.
- **Formule** in LaTeX: `$...$` nella riga (senza spazi interni accanto ai dollari), `$$...$$` su righe proprie. Nelle tabelle la barra verticale si scrive `\mid` o `\vert`, altrimenti rompe la colonna.
- **Codice** in blocchi con il linguaggio indicato.
- **Immagini**: `![Didascalia](immagini/cap03-nome.png)`, percorso relativo e senza spazi.
- **Schemi** nuovi: blocchi `mermaid` per flussi, alberi e stati; per grafici di dati genera un PNG in `immagini/` con matplotlib o R, quello installato. In mermaid metti tra virgolette le etichette con parentesi o simboli.

Riquadri, sempre con lo stesso significato:

```markdown
> [!info] Definizione – Varianza
> ...

> [!example] Esempio – Tre lanci di moneta
> ...

> [!note] Integrazione
> Non è nel materiale del docente: ...

> [!warning] Attenzione – imprecisione nel materiale
> `file.pdf`, p. 12 dice ... È corretto ..., perché ...

> [!danger] Dove si sbaglia
> Confondere ... con ...

> [!question] Quanto vale la varianza di una costante?
> > [!success]- Risposta
> > Zero, perché ...
```

Il `-` dopo `[!success]` tiene chiusa la risposta: il lettore prova prima da solo. Dentro un riquadro ogni riga, anche vuota, anche di una formula `$$`, comincia con `>`. Non mettere in riquadri la spiegazione normale: se tutto è evidenziato, niente lo è.

Fonte a fine sezione: `*Fonte: 3.1 Modelli Lineari.pdf, p. 14-16*`
