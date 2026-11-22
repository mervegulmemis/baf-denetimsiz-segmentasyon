"""Proje ayarları: yollar, sütun grupları, protokol ve Türkçe etiketler.

Ortam değişkenleriyle değiştirilebilir:
    BAF_DATA   Base.csv dosyasının yolu
    BAF_OUT    çıktı klasörü (varsayılan: proje/outputs)
    BAF_FAST=1 hızlı deneme (alt örneklem, az tekrar)
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = Path(os.environ.get("BAF_DATA", Path.home() / "Desktop" / "bank-account-fraud" / "Base.csv"))
OUT = Path(os.environ.get("BAF_OUT", ROOT / "outputs"))
FIG = OUT / "figures"
TAB = OUT / "tables"
CACHE = OUT / "cache"
for _d in (FIG, TAB, CACHE):
    _d.mkdir(parents=True, exist_ok=True)

FAST = os.environ.get("BAF_FAST") == "1"
SEED = 42
N_JOBS = 4

# --- Protokol: kümeler geçmiş aylarla kurulur, gelecek aylarda sınanır -----------------
TARGET = "fraud_bool"            # kümelemede GİZLİ; 04–06'da yalnızca dış doğrulama için açılır
TIME = "month"
TRAIN_MONTHS = (0, 1, 2, 3, 4)
VAL_MONTH = 5                    # ay 0–4 → 5 kayması (PSI) özellik seçiminde kullanılır
TEST_MONTHS = (6, 7)             # kümeler kurulurken hiç görülmez
AGE_CUT = 50                     # yaş grubu: <50 "Genç", >=50 "Yaşlı" (Jesus vd., 2022)

# --- Sütun grupları ------------------------------------------------------------------
# Veri sözlüğüne göre negatif değer = eksik (prev_address, current_address, bank_months,
# session_length, device_distinct_emails için -1; intended_balcon_amount için tüm negatifler)
SENTINEL = [
    "prev_address_months_count",
    "current_address_months_count",
    "intended_balcon_amount",
    "bank_months_count",
    "session_length_in_minutes",
    "device_distinct_emails_8w",
]
NUMERIC = [
    "income",
    "name_email_similarity",
    "prev_address_months_count",
    "current_address_months_count",
    "customer_age",
    "days_since_request",
    "intended_balcon_amount",
    "zip_count_4w",
    "velocity_6h",
    "velocity_24h",
    "velocity_4w",
    "bank_branch_count_8w",
    "date_of_birth_distinct_emails_4w",
    "credit_risk_score",
    "bank_months_count",
    "proposed_credit_limit",
    "session_length_in_minutes",
    "device_distinct_emails_8w",
]
BINARY = [
    "email_is_free",
    "phone_home_valid",
    "phone_mobile_valid",
    "has_other_cards",
    "foreign_request",
    "keep_alive_session",
]
CATEGORICAL = ["payment_type", "employment_status", "housing_status", "source", "device_os"]
MISSING_IND = [f"{c}_eksik" for c in SENTINEL]
CONSTANT = ["device_fraud_count"]  # Base veri setinde tek değerli (hep 0) -> çıkarılır

FEATURES = NUMERIC + BINARY + CATEGORICAL + MISSING_IND

# Sağa çarpık, negatif olmayan sayaç/süre değişkenleri -> log1p (02 not defterinde çarpıklıkla gerekçelendirilir)
LOG_COLS = [
    "prev_address_months_count",
    "current_address_months_count",
    "days_since_request",
    "intended_balcon_amount",
    "zip_count_4w",
    "bank_branch_count_8w",
    "proposed_credit_limit",
    "session_length_in_minutes",
]

# --- Türkçe etiketler (grafik ve tablolar için) -------------------------------------
TR = {
    "fraud_bool": "Sahte başvuru",
    "income": "Gelir (desil)",
    "name_email_similarity": "E-posta–isim benzerliği",
    "prev_address_months_count": "Önceki adreste süre (ay)",
    "current_address_months_count": "Mevcut adreste süre (ay)",
    "customer_age": "Yaş (onluk)",
    "days_since_request": "Başvurudan beri geçen gün",
    "intended_balcon_amount": "Başlangıç transfer tutarı",
    "payment_type": "Ödeme planı türü",
    "zip_count_4w": "Aynı posta kodunda başvuru (4 hf)",
    "velocity_6h": "Başvuru hızı (6 sa)",
    "velocity_24h": "Başvuru hızı (24 sa)",
    "velocity_4w": "Başvuru hızı (4 hf)",
    "bank_branch_count_8w": "Şubedeki başvuru (8 hf)",
    "date_of_birth_distinct_emails_4w": "Aynı doğum tarihli e-posta (4 hf)",
    "employment_status": "İstihdam durumu",
    "credit_risk_score": "Kredi risk skoru",
    "email_is_free": "Ücretsiz e-posta",
    "housing_status": "Konut durumu",
    "phone_home_valid": "Ev telefonu geçerli",
    "phone_mobile_valid": "Cep telefonu geçerli",
    "bank_months_count": "Önceki hesap yaşı (ay)",
    "has_other_cards": "Başka kartı var",
    "proposed_credit_limit": "Önerilen kredi limiti",
    "foreign_request": "Yurt dışından başvuru",
    "source": "Kaynak (web/uygulama)",
    "session_length_in_minutes": "Oturum süresi (dk)",
    "device_os": "Cihaz işletim sistemi",
    "keep_alive_session": "Oturumu açık tut",
    "device_distinct_emails_8w": "Cihazdaki farklı e-posta (8 hf)",
    "device_fraud_count": "Cihazın sahtecilik sayısı",
    "month": "Ay",
}
for _c in SENTINEL:
    TR[f"{_c}_eksik"] = f"{TR[_c]} eksik"


def tr(col: str) -> str:
    """Sütun adının Türkçe etiketi (bilinmiyorsa kendisi)."""
    return TR.get(col, col)
