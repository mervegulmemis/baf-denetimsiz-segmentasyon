"""Bank Account Fraud (NeurIPS 2022) Base.csv dosyasını Kaggle'dan indirir.

Kaynak: https://www.kaggle.com/datasets/sgpjesus/bank-account-fraud-dataset-neurips-2022
Lisans: CC BY-NC-SA 4.0. Kaggle hesabı gerekmez (kagglehub herkese açık veriyi anonim indirir).
Hedef: ~/Desktop/bank-account-fraud/Base.csv (BAF_DATA ile değiştirilebilir). ~82 MB zip, ~213 MB CSV.

    python3 veri_indir.py
"""
import os
import shutil
from pathlib import Path

import kagglehub

hedef = Path(os.environ.get("BAF_DATA", Path.home() / "Desktop" / "bank-account-fraud" / "Base.csv"))
hedef.parent.mkdir(parents=True, exist_ok=True)
if hedef.exists():
    print("Zaten var:", hedef)
else:
    os.environ.setdefault("KAGGLEHUB_CACHE", str(hedef.parent / "cache"))
    yol = kagglehub.dataset_download("sgpjesus/bank-account-fraud-dataset-neurips-2022", path="Base.csv")
    shutil.move(yol, hedef)
    shutil.rmtree(hedef.parent / "cache", ignore_errors=True)
    print("İndirildi:", hedef)
