"""Inventario, estrazione e verifica del materiale di un corso. Gli originali non vengono mai modificati.

  estrai.py inventario CARTELLA_MATERIA LAVORO
  estrai.py testo      LAVORO [FILE ...]            senza FILE usa LAVORO/fonti.txt
  estrai.py pagine     LAVORO FILE 1-5,8 [--dpi N] [--mosaico] [--ritaglio x0,y0,x1,y1] [--in figura.png]
  estrai.py converti   LAVORO FILE                  ppt/pps/pptx -> pdf, serve PowerPoint
  estrai.py verifica   LAVORO DOCUMENTO

FILE e' il percorso relativo alla cartella della materia, come compare nell'inventario.
"""
import argparse
import base64
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from urllib.parse import unquote
from xml.etree import ElementTree

import pymupdf

SALTA = {"_sbobbina", ".git", ".obsidian", "node_modules", "__pycache__", ".venv", "venv", ".ipynb_checkpoints"}
TIPI = {
    "pdf": "pdf", "pptx": "pptx", "ppsx": "pptx", "ppt": "ppt", "pps": "ppt", "docx": "docx", "ipynb": "ipynb",
    **dict.fromkeys("md txt tex rst csv tsv json".split(), "testo"),
    **dict.fromkeys("py java scala c cpp h js ts r m sql sh hs pl".split(), "codice"),
    **dict.fromkeys("png jpg jpeg gif webp".split(), "immagine"),
}
POCO_TESTO = 50  # sotto questi caratteri la pagina e' quasi certamente una scansione o una figura
# shortcut: soglia tarata su pochi PDF (note OneNote 850+, slide digitate di solito 0-200), da rivedere se sfuggono pagine a mano
MOLTI_TRATTI = 300
FONT_FORMULE = re.compile(r"CMMI|CMSY|CMEX|MSBM|Math|Symbol|MTExtra", re.I)
FRASI_VUOTE = re.compile(
    r"\b(ved(?:i|ere) (?:le |la )?slide|si dimostra facilmente|[eè] facile (?:vedere|dimostrare)|"
    r"lasciat[oa] (?:al lettore|per esercizio)|TODO)\b", re.I)


def intervalli(testo):
    pagine = set()
    for parte in filter(None, (p.strip() for p in testo.split(","))):
        a, _, b = parte.partition("-")
        pagine.update(range(int(a), int(b or a) + 1))
    return pagine


def compatta(numeri):
    gruppi = []
    for n in sorted(numeri):
        if gruppi and n == gruppi[-1][1] + 1:
            gruppi[-1][1] = n
        else:
            gruppi.append([n, n])
    return ",".join(str(a) if a == b else f"{a}-{b}" for a, b in gruppi)


def apri_pdf(percorso):
    doc = pymupdf.open(percorso)
    if doc.needs_pass:
        raise ValueError("PDF protetto da password")
    return doc


def da_guardare(pag, testo_pagina):
    """Motivo per cui il testo estratto non basta, oppure None."""
    if len(testo_pagina) < POCO_TESTO:
        return "POCO TESTO"
    if any(a.type[0] == pymupdf.PDF_ANNOT_INK for a in pag.annots()):
        return "SCRITTO A MANO"
    if len(re.findall(rb"\sc\s", pag.read_contents())) > MOLTI_TRATTI:
        return "MOLTI TRATTI, forse scritto a mano"
    return None


def ha_formule(pag):
    return any(FONT_FORMULE.search(f[3]) for f in pag.get_fonts())


def nome_sicuro(rel):
    return hashlib.sha1(rel.encode()).hexdigest()[:6] + "_" + re.sub(r"[^\w.-]+", "_", rel)[-90:]


def leggi_inventario(lavoro):
    return json.loads((lavoro / "inventario.json").read_text(encoding="utf-8"))


def risolvi(lavoro, rel):
    percorso = Path(leggi_inventario(lavoro)["radice"]) / rel
    if not percorso.is_file():
        sys.exit(f"File non trovato: {percorso}")
    return percorso


def leggi_fonti(lavoro):
    righe = (lavoro / "fonti.txt").read_text(encoding="utf-8-sig").splitlines()
    return [r.strip().replace("\\", "/") for r in righe if r.strip() and not r.startswith("#")]


# --- inventario ---------------------------------------------------------------

def inventario(args):
    radice = args.cartella.resolve()
    if not radice.is_dir():
        sys.exit(f"Cartella non trovata: {radice}")
    voci, per_dimensione = [], {}
    for cartella, sotto, nomi in os.walk(radice):
        sotto[:] = sorted(d for d in sotto if d not in SALTA)
        for nome in sorted(nomi):
            p = Path(cartella) / nome
            v = {"file": p.relative_to(radice).as_posix(), "tipo": TIPI.get(p.suffix[1:].lower(), "altro")}
            voci.append(v)
            try:
                v["kb"] = round(p.stat().st_size / 1024)
                per_dimensione.setdefault(p.stat().st_size, []).append((v, p))
                if v["tipo"] == "pdf":
                    with apri_pdf(p) as doc:
                        testi = [pag.get_text().strip() for pag in doc]
                        formule = [n for n, pag in enumerate(doc, 1) if ha_formule(pag)]
                        guarda = [n for n, (pag, t) in enumerate(zip(doc, testi), 1) if da_guardare(pag, t)]
                    v.update(pagine=len(testi), caratteri=sum(map(len, testi)), da_guardare=compatta(guarda))
                    if formule:
                        v["nota"] = f"formule a p. {compatta(formule)}"
                elif v["tipo"] == "pptx":
                    from pptx import Presentation
                    v["pagine"] = len(Presentation(p).slides)
                elif v["tipo"] == "ppt":
                    v["nota"] = "formato vecchio: usare converti"
                elif v["tipo"] == "altro":
                    v["nota"] = "non gestito dallo script"
            except Exception as e:  # un file rotto va segnalato, non deve fermare l'inventario
                v["nota"] = f"ILLEGGIBILE: {e}"
    for gruppo in per_dimensione.values():
        visti = {}
        for v, p in gruppo if len(gruppo) > 1 else []:
            try:
                with open(p, "rb") as f:
                    impronta = hashlib.file_digest(f, "sha256").hexdigest()
            except OSError:
                continue
            if impronta in visti:
                v["doppione_di"] = visti[impronta]
            else:
                visti[impronta] = v["file"]
    args.lavoro.mkdir(parents=True, exist_ok=True)
    (args.lavoro / "inventario.json").write_text(
        json.dumps({"radice": str(radice), "file": voci}, ensure_ascii=False, indent=1), encoding="utf-8")
    righe = ["| File | Tipo | KB | Pagine | Caratteri | Pagine da guardare | Note |", "|---|---|---|---|---|---|---|"]
    for v in voci:
        note = "; ".join(filter(None, [v.get("nota"), v.get("doppione_di") and f"identico a {v['doppione_di']}"]))
        campi = [v["file"], v["tipo"], v.get("kb", ""), v.get("pagine", ""), v.get("caratteri", ""), v.get("da_guardare", ""), note]
        righe.append("| " + " | ".join(str(c).replace("|", "\\|").replace("\n", " ") for c in campi) + " |")
    (args.lavoro / "inventario.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print(f"{len(voci)} file, {sum(v.get('pagine', 0) for v in voci)} pagine, "
          f"{sum('doppione_di' in v for v in voci)} doppioni, "
          f"{sum('ILLEGGIBILE' in v.get('nota', '') for v in voci)} illeggibili -> {args.lavoro / 'inventario.md'}")


# --- estrazione ---------------------------------------------------------------

def testo_pdf(percorso, _):
    with apri_pdf(percorso) as doc:
        for n, pag in enumerate(doc, 1):
            t = pag.get_text().strip()
            segni = []
            if motivo := da_guardare(pag, t):
                segni.append(motivo + ": guardala")
            if ha_formule(pag):
                segni.append("formule")
            if pag.get_images():
                segni.append("immagini")
            yield f"\n===== pagina {n}{' [' + ', '.join(segni) + ']' if segni else ''} =====\n{t}"


def forme(contenitore):
    for f in contenitore:
        if f.shape_type == 6:  # gruppo
            yield from forme(f.shapes)
        else:
            yield f


def testo_pptx(percorso, _):
    from pptx import Presentation
    for n, slide in enumerate(Presentation(percorso).slides, 1):
        pezzi, segni = [], set()
        if slide._element.xpath("//*[local-name()='oMath']"):
            segni.add("formule NON estratte: guardala")
        for f in forme(slide.shapes):
            if f.has_text_frame:
                pezzi.append(f.text_frame.text)
            elif getattr(f, "has_table", False) and f.has_table:
                pezzi += [" | ".join(c.text for c in r.cells) for r in f.table.rows]
            else:
                segni.add("figure: guardala")
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            note = slide.notes_slide.notes_text_frame.text.strip()
            if note:
                pezzi.append(f"[NOTE DEL RELATORE] {note}")
        corpo = "\n".join(p for p in pezzi if p.strip())
        yield f"\n===== pagina {n}{' [' + ', '.join(sorted(segni)) + ']' if segni else ''} =====\n{corpo}"


def testo_docx(percorso, _):
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(percorso) as z:
        radice = ElementTree.fromstring(z.read("word/document.xml"))
        if any("/media/" in n for n in z.namelist()):
            yield "[contiene immagini non estratte]"
    for par in radice.iter(w + "p"):
        yield "".join(t.text or "" for t in par.iter() if t.tag.endswith("}t"))


def testo_ipynb(percorso, uscita):
    celle = json.loads(percorso.read_text(encoding="utf-8-sig")).get("cells", [])
    for n, c in enumerate(celle, 1):
        yield f"\n===== cella {n} ({c['cell_type']}) =====\n{''.join(c['source'])}"
        for k, o in enumerate(c.get("outputs", []), 1):
            dati = o.get("data", {})
            t = "".join(o.get("text", dati.get("text/plain", "")))
            if t.strip():
                yield f"--- output ---\n{t[:3000]}{' [...troncato]' if len(t) > 3000 else ''}"
            if "image/png" in dati:
                img = uscita.with_name(f"{uscita.stem}_cella{n}_{k}.png")
                img.write_bytes(base64.b64decode("".join(dati["image/png"])))
                yield f"--- immagine: {img.name} ---"


def testo(args):
    cartella = args.lavoro / "testo"
    cartella.mkdir(exist_ok=True)
    falliti = 0
    for rel in args.file or leggi_fonti(args.lavoro):
        percorso = risolvi(args.lavoro, rel)
        tipo = TIPI.get(percorso.suffix[1:].lower(), "altro")
        if tipo in ("testo", "codice", "immagine"):
            print(f"{rel}: si legge direttamente da {percorso}")
            continue
        uscita = cartella / (nome_sicuro(rel) + ".txt")
        try:
            if tipo == "ppt":
                percorso, tipo = in_pdf(args.lavoro, rel), "pdf"
            estrai = {"pdf": testo_pdf, "pptx": testo_pptx, "docx": testo_docx, "ipynb": testo_ipynb}[tipo]
            uscita.write_text("\n".join(estrai(percorso, uscita)), encoding="utf-8", errors="replace")
            print(f"{rel} -> {uscita}")
        except KeyError:
            falliti += 1
            print(f"NON ESTRATTO {rel}: tipo non gestito")
        except Exception as e:  # continua con gli altri file, ma l'uscita finale segnala il problema
            falliti += 1
            print(f"NON ESTRATTO {rel}: {e}")
    sys.exit(1 if falliti else 0)


POWERPOINT = r"""
$ErrorActionPreference = 'Stop'
$app = New-Object -ComObject PowerPoint.Application
try {
  $app.AutomationSecurity = 3
  $p = $app.Presentations.Open($env:SBOBBINA_DA, -1, 0, 0)
  try { $p.SaveAs($env:SBOBBINA_A, 32) } finally { $p.Close() }
} finally { if ($app.Presentations.Count -eq 0) { $app.Quit() } }
"""


def in_pdf(lavoro, rel):
    """PDF da guardare: il file stesso, oppure la sua conversione tramite PowerPoint."""
    origine = risolvi(lavoro, rel)
    if origine.suffix.lower() == ".pdf":
        return origine
    if TIPI.get(origine.suffix[1:].lower()) not in ("ppt", "pptx"):
        sys.exit(f"Si vedono come pagine solo pdf e presentazioni: {rel}")
    pdf = lavoro.resolve() / "convertiti" / (nome_sicuro(rel) + ".pdf")
    if not pdf.exists():
        if os.name != "nt":
            raise RuntimeError("serve PowerPoint su Windows: esportare il file in PDF a mano")
        pdf.parent.mkdir(exist_ok=True)
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", POWERPOINT],
                           env={**os.environ, "SBOBBINA_DA": str(origine), "SBOBBINA_A": str(pdf)},
                           capture_output=True, text=True, errors="replace", timeout=300)
        if r.returncode or not pdf.exists():
            raise RuntimeError(f"conversione fallita: {r.stderr.strip()[:400]}")
    return pdf


def converti(args):
    print(in_pdf(args.lavoro, args.file))


def mosaico(args, doc, numeri):
    """Quattro pagine per immagine: costa meno, va bene per slide digitate."""
    for i in range(0, len(numeri), 4):
        gruppo = numeri[i:i + 4]
        if gruppo[0] < 1 or gruppo[-1] > len(doc):
            sys.exit(f"Pagine inesistenti: il file ne ha {len(doc)}")
        larg = max(doc[n - 1].rect.width for n in gruppo)
        alt = max(doc[n - 1].rect.height for n in gruppo)
        with pymupdf.open() as foglio:
            pag = foglio.new_page(width=2 * larg, height=2 * alt)
            for k, n in enumerate(gruppo):
                x, y = k % 2 * larg, k // 2 * alt
                pag.show_pdf_page(pymupdf.Rect(x, y, x + larg, y + alt), doc, n - 1)
                pag.insert_text((x + 4, y + 14), f"p. {n}", fontsize=14, color=(1, 0, 0))
            uscita = args.lavoro / "pagine" / f"{nome_sicuro(args.file)}_p{gruppo[0]:03d}-{gruppo[-1]:03d}.png"
            uscita.parent.mkdir(parents=True, exist_ok=True)
            pag.get_pixmap(dpi=args.dpi).save(uscita)
        print(uscita)


def pagine(args):
    numeri = sorted(intervalli(args.pagine))
    if args.destinazione and len(numeri) != 1:
        sys.exit("--in vale per una sola pagina")
    with apri_pdf(in_pdf(args.lavoro, args.file)) as doc:
        if args.mosaico:
            return mosaico(args, doc, numeri)
        for n in numeri:
            if not 1 <= n <= len(doc):
                sys.exit(f"Pagina {n} inesistente: il file ne ha {len(doc)}")
            pag = doc[n - 1]
            area = pag.rect
            if args.ritaglio:
                x0, y0, x1, y1 = (float(v) / 100 for v in args.ritaglio.split(","))
                area = pymupdf.Rect(area.x0 + x0 * area.width, area.y0 + y0 * area.height,
                                    area.x0 + x1 * area.width, area.y0 + y1 * area.height)
            uscita = args.destinazione or args.lavoro / "pagine" / f"{nome_sicuro(args.file)}_p{n:03d}.png"
            uscita.parent.mkdir(parents=True, exist_ok=True)
            pag.get_pixmap(dpi=args.dpi, clip=area).save(uscita)
            print(uscita)


# --- verifica -----------------------------------------------------------------

def immagini_citate(testo_doc, suffisso):
    if suffisso == ".tex":
        return re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", testo_doc)
    return (re.findall(r"!\[[^\]]*\]\(<?([^)>]+)>?\)", testo_doc)
            + re.findall(r"!\[\[([^\]|]+)", testo_doc)
            + re.findall(r"<img[^>]+src=[\"']([^\"']+)", testo_doc))


def forma_md(testo_doc):
    """Difetti che rompono la resa in Obsidian: blocchi, formule, tabelle, collegamenti."""
    norma = lambda s: re.sub(r"\W+", "", s).lower()
    titoli, link, colonne, blocco, dollari = set(), [], None, 0, 0
    for n, riga in enumerate(testo_doc.splitlines(), 1):
        r = re.sub(r"^[\s>]+", "", riga)
        if r.startswith("```"):
            blocco = 0 if blocco else n
            continue
        if blocco:
            continue
        if r.startswith("#"):
            titoli.add(norma(r))
        senza_codice = re.sub(r"`[^`]*`", "", r).replace(r"\$", "")
        if senza_codice.count("$$") % 2:
            dollari = 0 if dollari else n
        elif not dollari and senza_codice.replace("$$", "").count("$") % 2:
            yield f"riga {n}, simbolo $ spaiato"
        link += [(n, m) for m in re.findall(r"\[\[#([^\]|\\]+)", r)]
        if r.startswith("|"):
            c = len(re.findall(r"(?<!\\)\|", r))
            if colonne and c != colonne:
                yield f"riga {n}, tabella con colonne incoerenti (forse un | dentro una formula)"
            colonne = colonne or c
        else:
            colonne = None
    if blocco:
        yield f"riga {blocco}, blocco di codice mai chiuso"
    if dollari:
        yield f"riga {dollari}, formula $$ mai chiusa"
    for n, m in link:
        if norma(m) not in titoli:
            yield f"riga {n}, collegamento a un titolo inesistente: {m}"


def verifica(args):
    problemi = []
    documento = args.documento.read_text(encoding="utf-8")
    pagine_di = {v["file"]: v.get("pagine") for v in leggi_inventario(args.lavoro)["file"]}
    coperte = {}
    sezioni = set(re.findall(r"^#+\s+(\d+(?:\.\d+)*)|<h[1-6][^>]*>\s*(\d+(?:\.\d+)*)", documento, re.M))
    sezioni = {a or b for a, b in sezioni}  # vuoto per .tex, dove la numerazione e' automatica
    with open(args.lavoro / "copertura.tsv", encoding="utf-8-sig", newline="") as f:
        righe = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    for r in righe:
        file = (r["file"] or "").replace("\\", "/")
        coperte.setdefault(file, set()).update(intervalli(r["pagine"] or ""))
        if r["stato"] not in ("fatto", "escluso", "vuota"):
            problemi.append(f"voce aperta: {r['id']} {r['voce']} ({file} p. {r['pagine']})")
        elif r["stato"] == "fatto":
            dove = [s.strip() for s in (r["sezione"] or "").split(",") if s.strip()]
            if not dove or sezioni and not set(dove) <= sezioni:
                problemi.append(f"sezione mancante o inesistente per la voce {r['id']} {r['voce']}: '{r['sezione']}'")
    for rel in leggi_fonti(args.lavoro):
        if rel not in pagine_di:
            problemi.append(f"fonte assente dall'inventario: {rel}")
        elif rel not in coperte:
            problemi.append(f"fonte mai registrata: {rel}")
        elif pagine_di[rel]:
            mancano = set(range(1, pagine_di[rel] + 1)) - coperte[rel]
            if mancano:
                problemi.append(f"pagine mai registrate: {rel} p. {compatta(mancano)}")
    for img in immagini_citate(documento, args.documento.suffix.lower()):
        if re.match(r"https?:|data:", img):
            continue
        p = args.documento.parent / unquote(img)
        if not any(q.is_file() for q in [p, *(Path(f"{p}{e}") for e in (".png", ".jpg", ".pdf"))]):
            problemi.append(f"immagine mancante: {img}")
    for n, riga in enumerate(documento.splitlines(), 1):
        if m := FRASI_VUOTE.search(riga):
            problemi.append(f"riga {n}, spiegazione rimandata: \"{m.group(0)}\"")
    if args.documento.suffix.lower() == ".md":
        problemi += forma_md(documento)
    esclusi = [r for r in righe if r["stato"] == "escluso"]
    print(f"{len(righe)} voci, {len(esclusi)} escluse, {len(problemi)} problemi")
    print("\n".join([*(f"  escluso: {r['voce']}" for r in esclusi), *(f"- {p}" for p in problemi)]))
    sys.exit(1 if problemi else 0)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    pymupdf.TOOLS.mupdf_display_errors(False)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(required=True)

    def comando(funzione, *posizionali):
        p = sub.add_parser(funzione.__name__)
        p.set_defaults(funzione=funzione)
        for nome, opzioni in posizionali:
            p.add_argument(nome, **opzioni)
        return p

    lavoro = ("lavoro", {"type": Path})
    comando(inventario, ("cartella", {"type": Path}), lavoro)
    comando(testo, lavoro, ("file", {"nargs": "*"}))
    comando(converti, lavoro, ("file", {}))
    comando(verifica, lavoro, ("documento", {"type": Path}))
    p = comando(pagine, lavoro, ("file", {}), ("pagine", {}))
    p.add_argument("--dpi", type=int, default=110)
    p.add_argument("--mosaico", action="store_true", help="4 pagine per immagine")
    p.add_argument("--ritaglio", help="percentuali della pagina: sinistra,alto,destra,basso")
    p.add_argument("--in", dest="destinazione", type=Path)
    args = ap.parse_args()
    args.funzione(args)


if __name__ == "__main__":
    main()
