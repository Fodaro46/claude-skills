# sbobbina

Crea una sbobbina, cioè una dispensa di studio completa, partendo dai file di una materia universitaria. L'obiettivo è un unico documento con cui preparare l'esame senza riaprire le slide.

Una volta installata, scrivi a Claude Code `/sbobbina` oppure una richiesta come "fammi una sbobbina di questa materia" indicando la cartella con i file.

## Cosa legge

| Materiale | Dove funziona |
|---|---|
| PDF scritti a macchina | Ovunque |
| PDF scritti a mano o scansionati | Ovunque: Claude legge le pagine come immagini |
| Notebook, codice, Markdown, Word, immagini | Ovunque |
| Presentazioni `.pptx` | Testo ovunque. Per vedere anche figure e formule serve PowerPoint su Windows |
| Vecchie presentazioni `.ppt` | Solo su Windows con PowerPoint |

## Cosa produce

A scelta: un file Markdown (adatto a Obsidian), un file LaTeX con PDF oppure un artefatto Claude. I file del corso non vengono modificati.

## Requisiti

Servono sempre Python 3.11 o successivo e `pymupdf`:

```bash
python -m pip install pymupdf
```

Il resto dipende da cosa usi:

| Se vuoi | Serve anche |
|---|---|
| Usare PDF, anche scritti a mano, notebook, codice, Word o immagini | Niente |
| Leggere il testo dei `.pptx` | `python -m pip install python-pptx` |
| Vedere figure e formule delle presentazioni, o leggere i vecchi `.ppt` | PowerPoint su Windows, oppure esporti le presentazioni in PDF |
| Ottenere la sbobbina in LaTeX con PDF | Una distribuzione LaTeX con `pdflatex` |

## Limiti

- La scrittura a mano può essere letta male: i punti incerti vengono segnalati, ma vanno ricontrollati.
- Ciò che il docente ha detto solo a lezione non può comparire nel documento.

## Autore e licenza

Mario Costabile ([@mariocostabile](https://github.com/mariocostabile)). Licenza MIT, Copyright (c) 2026 Mario Costabile.
