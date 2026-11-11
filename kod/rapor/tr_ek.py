"""baf.tr_ek'e yönlendirme (rapor betikleri proje kökünü yola ekleyerek kullanır)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from baf.tr_ek import duzelt, ek_yaz, son_kelime  # noqa: E402,F401
