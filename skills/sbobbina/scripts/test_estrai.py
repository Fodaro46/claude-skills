"""Prova minima di estrai.py: python test_estrai.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pymupdf
from pptx import Presentation

SCRIPT = Path(__file__).with_name("estrai.py")


def lancia(*args):
    r = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


with tempfile.TemporaryDirectory() as tmp:
    corso, lavoro = Path(tmp) / "Materia è", Path(tmp) / "Materia è" / "_sbobbina"
    corso.mkdir()
    with pymupdf.open() as doc:
        doc.new_page().insert_text((50, 50), "Definizione di varianza: media dei quadrati degli scarti dalla media.")
        doc.new_page()  # pagina senza testo, come una scansione
        mano = doc.new_page()  # testo digitato piu' tratti a penna, come le note da tablet
        mano.insert_text((50, 50), "Titolo digitato e piede di pagina abbastanza lunghi da superare la soglia")
        mano.add_ink_annot([[(100, 100), (120, 130), (140, 100)]])
        doc.save(corso / "a b.pdf")
    (corso / "copia.pdf").write_bytes((corso / "a b.pdf").read_bytes())
    (corso / "rotto.pdf").write_bytes(b"non sono un pdf")
    pres = Presentation()
    pres.slides.add_slide(pres.slide_layouts[0]).shapes.title.text = "Titolo slide"
    pres.save(corso / "s.pptx")
    (corso / "n.ipynb").write_text(json.dumps({"cells": [{"cell_type": "code", "source": ["x=1"], "outputs": []}]}))

    assert lancia("inventario", corso, lavoro)[0] == 0
    inv = {v["file"]: v for v in json.loads((lavoro / "inventario.json").read_text(encoding="utf-8"))["file"]}
    assert inv["a b.pdf"]["da_guardare"] == "2-3"
    assert inv["copia.pdf"]["doppione_di"] == "a b.pdf"
    assert "ILLEGGIBILE" in inv["rotto.pdf"]["nota"]
    assert inv["s.pptx"]["pagine"] == 1

    (lavoro / "fonti.txt").write_text("a b.pdf\ns.pptx\nn.ipynb\n", encoding="utf-8")
    codice, uscita = lancia("testo", lavoro)
    assert codice == 0, uscita
    estratto = "".join(p.read_text(encoding="utf-8") for p in (lavoro / "testo").iterdir())
    assert "varianza" in estratto and "POCO TESTO" in estratto and "SCRITTO A MANO" in estratto and "Titolo slide" in estratto and "x=1" in estratto
    assert lancia("testo", lavoro, "rotto.pdf")[0] == 1

    figura = corso / "immagini" / "f.png"
    assert lancia("pagine", lavoro, "a b.pdf", "1", "--ritaglio", "0,0,50,50", "--in", figura)[0] == 0
    assert figura.is_file()

    assert lancia("pagine", lavoro, "a b.pdf", "1-3", "--mosaico")[0] == 0
    testata = "id\ttipo\tvoce\tfile\tpagine\tsezione\tstato\n"
    doc_md = corso / "Sbobbina.md"
    doc_md.write_text("![f](immagini/f.png) ![g](immagini/manca.png)\nSi dimostra facilmente.\n[[#9. Boh]] $x\n| a | b |\n|---|---|\n| $|x|$ | c |\n```py\nx", encoding="utf-8")
    (lavoro / "copertura.tsv").write_text(testata + "1\tdef\tVarianza\ta b.pdf\t1\t1\tda fare\n", encoding="utf-8")
    codice, uscita = lancia("verifica", lavoro, doc_md)
    assert codice == 1
    for atteso in ("voce aperta", "a b.pdf p. 2-3", "mai registrata: s.pptx", "manca.png", "rimandata", "titolo inesistente", "$ spaiato", "colonne incoerenti", "mai chiuso"):
        assert atteso in uscita, (atteso, uscita)

    doc_md.write_text("[[#1. Varianza]]\n## 1. Varianza\n![f](immagini/f.png) $x$\n$$\ny\n$$", encoding="utf-8")
    (lavoro / "copertura.tsv").write_text(
        testata + "1\tdef\tVarianza\ta b.pdf\t1-3\t1\tfatto\n2\tx\tTitolo\ts.pptx\t1\t\tvuota\n3\tcod\tx\tn.ipynb\t\t1\tfatto\n",
        encoding="utf-8")
    codice, uscita = lancia("verifica", lavoro, doc_md)
    assert codice == 0, uscita
    p = lavoro / "copertura.tsv"
    p.write_text(p.read_text(encoding="utf-8").replace("1-3\t1\tfatto", "1-3\t7.2\tfatto"), encoding="utf-8")
    assert "inesistente per la voce 1" in lancia("verifica", lavoro, doc_md)[1]

print("ok")
