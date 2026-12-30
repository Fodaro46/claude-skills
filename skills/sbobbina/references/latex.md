# Formato LaTeX

Consegna `.tex` e PDF compilato. Se la materia è lunga, metti i capitoli in `_sbobbina/capitoli/capNN.tex` mentre lavori e riuniscili alla fine in un unico `.tex`.

## Preambolo di partenza

```latex
\documentclass[11pt,a4paper]{report}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage[italian]{babel}
\usepackage{lmodern,microtype,geometry}
\geometry{margin=2.5cm}
\usepackage{amsmath,amssymb,amsthm,mathtools}
\usepackage{graphicx,booktabs,longtable,tikz}
\usepackage{listings}
\lstset{basicstyle=\ttfamily\small,breaklines=true,frame=single,columns=fullflexible,
  literate={à}{{\`a}}1 {è}{{\`e}}1 {é}{{\'e}}1 {ì}{{\`i}}1 {ò}{{\`o}}1 {ù}{{\`u}}1}
\usepackage[most]{tcolorbox}
\newtcolorbox{definizione}[1]{breakable,colback=blue!4,colframe=blue!50!black,title={Definizione -- #1}}
\newtcolorbox{esempio}[1]{breakable,colback=green!4,colframe=green!40!black,title={Esempio -- #1}}
\newtcolorbox{integrazione}{breakable,colback=gray!8,colframe=gray!70!black,title={Integrazione}}
\newtcolorbox{attenzione}{breakable,colback=orange!8,colframe=orange!80!black,title={Attenzione: imprecisione nel materiale}}
\newcommand{\fonte}[1]{\par\smallskip{\footnotesize\itshape Fonte: #1\par}}
\usepackage[hidelinks]{hyperref}
```

`\part` e `\chapter` per la struttura, `\tableofcontents` in testa, `\label` e `\ref` per i rimandi interni. Le soluzioni degli esercizi vanno in fondo al capitolo, non subito sotto la domanda, così il lettore prova prima da solo.

Nei nomi dei file dentro `\fonte` proteggi `_`, `&`, `%` e `#` con la barra rovesciata. I percorsi in `\includegraphics` sono relativi al `.tex` e senza spazi.

## Compilazione

Dalla cartella del documento, almeno due volte per indice e rimandi:

```
pdflatex -interaction=nonstopmode -halt-on-error "Sbobbina X.tex"
```

Compila dopo ogni capitolo: gli errori si trovano subito. Poi cerca nel `.log` `Undefined`, `undefined references` e `Overfull \hbox` oltre 20pt, e guarda alcune pagine del PDF come immagini. Se manca un pacchetto, di' quale e chiedi prima di installarlo. Alla fine togli solo i file ausiliari creati da te (`.aux`, `.log`, `.toc`, `.out`).
