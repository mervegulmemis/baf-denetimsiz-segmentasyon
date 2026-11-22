"""# %% hücreli .py dosyalarından Jupyter not defterleri üretir ve isteğe bağlı çalıştırır.

    python3 notebook_olustur.py              # yalnızca .ipynb üret (çıktısız)
    python3 notebook_olustur.py --run        # üret + sırayla çalıştır (tam veri ~10 dk)
    python3 notebook_olustur.py --run 04 05  # yalnızca seçilen adımları çalıştır

Not defterleri notebooks/ klasörüne yazılır; çalışma dizini proje köküdür (baf paketi bulunur).
"""
import re
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent
NB_DIR = ROOT / "notebooks"
NB_DIR.mkdir(exist_ok=True)
ADIMLAR = sorted(p for p in ROOT.glob("0[1-9]_*.py"))


def donustur(py: Path) -> nbformat.NotebookNode:
    kaynak = py.read_text(encoding="utf-8")
    parcalar = re.split(r"^# %%(.*)$", kaynak, flags=re.M)
    nb = nbformat.v4.new_notebook()
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    hucreler = []
    for i in range(1, len(parcalar), 2):
        baslik, govde = parcalar[i].strip(), parcalar[i + 1].strip("\n")
        if not govde.strip():
            continue
        if baslik.startswith("[markdown]"):
            satirlar = [re.sub(r"^# ?", "", s) for s in govde.splitlines()]
            hucreler.append(nbformat.v4.new_markdown_cell("\n".join(satirlar).strip()))
        else:
            hucreler.append(nbformat.v4.new_code_cell(govde.strip()))
    nb.cells = hucreler
    return nb


def main():
    calistir = "--run" in sys.argv
    secili = [a for a in sys.argv[1:] if a != "--run"]
    for py in ADIMLAR:
        if secili and py.stem[:2] not in secili:
            continue  # seçilmeyen not defterinin çıktıları korunur
        nb = donustur(py)
        hedef = NB_DIR / (py.stem + ".ipynb")
        if calistir:
            t = time.time()
            print(f"çalıştırılıyor: {py.name} ...", flush=True)
            NotebookClient(nb, timeout=None, kernel_name="python3",
                           resources={"metadata": {"path": str(ROOT)}}).execute()
            print(f"  bitti ({(time.time() - t) / 60:.1f} dk)", flush=True)
        nbformat.write(nb, hedef)
        print("yazıldı:", hedef.relative_to(ROOT))


if __name__ == "__main__":
    main()
