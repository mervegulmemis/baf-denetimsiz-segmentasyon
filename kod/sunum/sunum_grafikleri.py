"""Sunum grafikleri (denetimsiz sürüm) — beyaz kart üstünde, büyük yazılı, sade.

    python3 sunum/sunum_grafikleri.py   →  sunum/grafikler_sablon/*.png
Sayılar outputs/results.json ve outputs/tables/ dosyalarından, noktalar outputs/cache'ten okunur.
Küme renkleri (turuncu, mavi, yeşil) renk körlüğüne göre doğrulandı; kimlik ayrıca etiketle verilir.
"""
from __future__ import annotations

import json
import locale
import sys
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter
from sklearn.metrics import silhouette_samples

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from baf import config as C  # noqa: E402
from baf import kumeleme  # noqa: E402,F401  (basvuru_gecikmeli etiketi)

OUT, TAB, CACHE = ROOT / "outputs", ROOT / "outputs" / "tables", ROOT / "outputs" / "cache"
GDIR = ROOT / "sunum" / "grafikler_sablon"
GDIR.mkdir(parents=True, exist_ok=True)
R = json.loads((OUT / "results.json").read_text())
AD = ["Yüksek limitli", "Yeni adresli", "Yerleşik"]
RENK = ["#B85A1E", "#285F99", "#2F9E8F"]
LAC, IKINCIL, IZGARA, GRI = "#1F2A40", "#535C6E", "#E6E4DF", "#B9B7B0"
IKI = LinearSegmentedColormap.from_list("iki", ["#285F99", "#9CBBD8", "#F3F2EE", "#E2B08C", "#B85A1E"])
TEK = LinearSegmentedColormap.from_list("tek", ["#F4F7FB", "#C6D8EA", "#7FA8CE", "#285F99", "#1F2A40"])
try:
    locale.setlocale(locale.LC_NUMERIC, "tr_TR.UTF-8")
    mpl.rcParams["axes.formatter.use_locale"] = True
except locale.Error:
    pass
mpl.rcParams.update({
    "font.family": "Arial", "font.size": 20, "axes.titlesize": 20, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.titlecolor": LAC, "axes.labelsize": 19, "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.edgecolor": IZGARA, "axes.grid": True, "grid.color": IZGARA, "grid.linewidth": 1, "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "xtick.color": IKINCIL, "ytick.color": IKINCIL, "axes.labelcolor": IKINCIL, "text.color": LAC,
    "xtick.major.size": 0, "ytick.major.size": 0, "legend.frameon": False, "lines.linewidth": 3.5, "lines.markersize": 10,
    "savefig.dpi": 160, "savefig.bbox": "tight", "savefig.pad_inches": 0.12,
})


def tr(x, nd=1):
    return f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def yz(x, nd=0):
    return "%" + tr(100 * x, nd)


YUZDE = FuncFormatter(lambda v, _: yz(v))
YUZDE1 = FuncFormatter(lambda v, _: yz(v, 1))


def kaydet(fig, ad):
    fig.savefig(GDIR / f"{ad}.png")
    plt.close(fig)


def g_tuzak():
    """Hız sütunlarıyla ve hız sütunları olmadan: bir kümenin aydan aya payı."""
    fig, axs = plt.subplots(1, 2, figsize=(12.6, 6.0), sharey=True)
    for ax, dosya, baslik in ((axs[0], "02_tuzak_ay_once", "Hız sütunlarıyla"), (axs[1], "02_tuzak_ay_sonra", "Hız sütunları çıkınca")):
        p = pd.read_csv(TAB / f"{dosya}.csv", index_col=0)
        vurgu = (p.max() - p.min()).idxmax()
        for c in p:
            ax.plot(p.index, p[c], color=LAC if c == vurgu else GRI, marker="o", lw=4 if c == vurgu else 2.5,
                    zorder=3 if c == vurgu else 2)
        for m in (p[vurgu].idxmax(), p[vurgu].idxmin()):
            ust = p[vurgu][m] == p[vurgu].max()
            ax.annotate(yz(p[vurgu][m]), (m, p[vurgu][m]), textcoords="offset points",
                        xytext=((34, 4) if m == 0 else (0, 14)) if ust else ((0, 16) if m == 5 else (0, -34)),
                        ha="center", fontsize=21, fontweight="bold")
        ax.set_title(baslik)
        ax.set_xlabel("Ay")
        ax.set_xticks(range(6))
        ax.set_ylim(-0.02, 0.82)
        ax.set_xlim(-0.35, 5.45)
        ax.yaxis.set_major_formatter(YUZDE)
    axs[0].set_ylabel("Kümenin o aydaki payı")
    fig.tight_layout(w_pad=2.5)
    kaydet(fig, "g_tuzak")


def g_pca():
    k = R["k03_kumeleme"]
    ev, sn, Q = np.array(k["ozdeger"])[:10], np.array(k["bos_sinir"])[:10], k["Q"]
    yuk = pd.read_csv(TAB / "03_pca_yukler.csv", index_col=0)
    sira = ["proposed_credit_limit", "credit_risk_score", "current_address_months_count", "date_of_birth_distinct_emails_4w",
            "bank_branch_count_8w", "name_email_similarity", "zip_count_4w", "session_length_in_minutes", "income"]
    b = yuk.loc[sira]
    kisa = ["Önerilen limit", "Kredi risk skoru", "Mevcut adreste süre", "Aynı doğum tarihli e-posta", "Şubede başvuru",
            "E-posta–isim benzerliği", "Posta kodunda başvuru", "Oturum süresi", "Gelir"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(16.5, 6.0), gridspec_kw={"width_ratios": [1, 1.1]})
    x = np.arange(1, 11)
    a1.plot(x, ev, color=LAC, marker="o")
    a1.plot(x, sn, color=GRI, marker="o", lw=2.5)
    a1.axvspan(0.5, Q + 0.5, color="#FBEFE6", zorder=0)
    a1.text(1.2, ev[0] + 0.02, "veri", color=LAC, fontsize=19, ha="left", va="bottom")
    a1.text(7.1, 1.07, "karıştırılmış veri", color=IKINCIL, fontsize=19)
    a1.text(Q + 0.4, 1.92, f"{Q} bileşen", fontsize=21, fontweight="bold", ha="right")
    a1.set_ylim(0.2, 2.1)
    a1.set_xticks(x)
    a1.set_xlabel("Bileşen")
    a1.set_ylabel("Özdeğer")
    a1.set_title("Scree grafiği ve paralel analiz")
    a2.imshow(b.values, cmap=IKI, vmin=-0.85, vmax=0.85, aspect="auto")
    a2.set_xticks(range(Q), ["PC1\nkredi", "PC2\nadres", "PC3\nşube", "PC4\ntekrar izi", "PC5\noturum"][:Q], fontsize=17)
    a2.set_yticks(range(len(b)), kisa, fontsize=18)
    a2.grid(False)
    a2.spines["bottom"].set_visible(False)
    for i in range(len(b)):
        for j in range(Q):
            v = b.values[i, j]
            if abs(v) >= 0.3:
                a2.text(j, i, tr(v, 2).replace("-", "−"), ha="center", va="center", fontsize=17, color="white" if abs(v) > 0.5 else LAC)
    a2.set_title("Her bileşen neyi taşıyor? (yükler)")
    fig.tight_layout(w_pad=2)
    kaydet(fig, "g_pca")


def g_k():
    k = pd.DataFrame(R["k03_kumeleme"]["k_secimi"]).set_index("k")
    K = R["k03_kumeleme"]["K"]
    fig, axs = plt.subplots(1, 3, figsize=(17, 5.4))
    axs[0].plot(k.index, k.inertia, color=LAC, marker="o")
    axs[0].set_title("Dirsek: küme içi kareler")
    axs[1].plot(k.index, k.silhouette, color=LAC, marker="o")
    axs[1].plot(k.index, k.bos_silhouette, color=GRI, marker="o", lw=2.5)
    axs[1].set_title("Silhouette")
    axs[1].text(8, k.silhouette[8] + 0.008, "veri", ha="right", fontsize=18)
    axs[1].text(8, k.bos_silhouette[8] - 0.018, "karıştırılmış veri", ha="right", fontsize=18, color=IKINCIL)
    axs[1].set_ylim(0.10, 0.235)
    axs[2].plot(k.index, k.ARI_ort, color=LAC, marker="o")
    axs[2].set_title("Bootstrap kararlılığı (ARI)")
    axs[2].set_ylim(0.5, 1.06)
    for ax, kol, nd, dy in ((axs[0], "inertia", 1, 14), (axs[1], "silhouette", 2, 14), (axs[2], "ARI_ort", 2, 14)):
        ax.axvspan(K - 0.32, K + 0.32, color="#FBEFE6", zorder=0)
        ax.set_xlabel("Küme sayısı (k)")
        ax.set_xticks(k.index)
        for kk in ((3,) if kol == "inertia" else (2, 3, 4)):
            yer = {("inertia", 3): (26, 10), ("silhouette", 2): (30, 0), ("silhouette", 3): (30, 8), ("silhouette", 4): (12, 14),
                   ("ARI_ort", 2): (8, 14), ("ARI_ort", 3): (30, 2), ("ARI_ort", 4): (-34, -12)}[(kol, kk)]
            ax.annotate(tr(k[kol][kk], nd), (kk, k[kol][kk]), textcoords="offset points", xytext=yer,
                        ha="center", fontsize=19, fontweight="bold" if kk == K else "normal")
    axs[1].yaxis.set_major_formatter(FuncFormatter(lambda v, _: tr(v, 2)))
    axs[2].yaxis.set_major_formatter(FuncFormatter(lambda v, _: tr(v, 1)))
    fig.tight_layout(w_pad=2)
    kaydet(fig, "g_k")


def g_silhouette():
    z = np.load(CACHE / "algoritma_orneklem.npz")
    A = z["A"]
    tab = pd.DataFrame(R["k03_kumeleme"]["algoritmalar"]).set_index("algoritma")
    fig, axs = plt.subplots(1, 4, figsize=(18, 5.4), sharex=True)
    alt = {a: f"kararlılık (ARI) {tr(tab.kararlilik_ARI[a], 2)}" for a in tab.index if a != "DBSCAN"}
    alt["DBSCAN"] = f"{yz(tab.gurultu['DBSCAN'])} gürültü, tek büyük küme"
    for i, (ax, ad) in enumerate(zip(axs, tab.index)):
        l = z[f"l{i}"]
        m = l >= 0
        sv = silhouette_samples(A[m], l[m])
        y0 = 0
        renkler = RENK if ad == "K-Means" else [LAC, "#7D8699", GRI]
        for j, kk in enumerate(np.argsort(-np.bincount(l[m]))[:3]):
            v = np.sort(sv[l[m] == kk])
            ax.fill_betweenx(np.arange(y0, y0 + len(v)), 0, v, color=renkler[j], lw=0)
            y0 += len(v) + 160
        ax.axvline(tab.silhouette[ad], color=LAC, lw=2, ls="--")
        ax.set_title(f"{ad}\n{tr(tab.silhouette[ad], 2)}", fontsize=20)
        ax.set_yticks([])
        ax.grid(False)
        ax.axvline(0, color=IZGARA, lw=1.5)
        ax.set_xlabel(alt[ad], fontsize=17)
    axs[0].set_xlim(-0.35, 0.5)
    fig.tight_layout(w_pad=1.5)
    kaydet(fig, "g_silhouette")


def g_kumeler():
    z = np.load(CACHE / "kume_etiketleri.npz")
    P, et = z["P"], z["etiket"]
    ay = pd.read_pickle(CACHE / "base_raw.pkl")["month"].to_numpy()
    rng = np.random.default_rng(1)
    i = rng.choice(np.flatnonzero(ay <= 5), 6000, replace=False)
    yuk = pd.read_csv(TAB / "03_pca_yukler.csv", index_col=0)
    fig, ax = plt.subplots(figsize=(9.2, 6.1))
    ax.scatter(P[i, 0], P[i, 1], c=[RENK[k] for k in et[i]], s=13, alpha=0.42, lw=0)
    for k in range(3):
        m = P[(et == k) & (ay <= 5)].mean(axis=0)
        ax.scatter(m[0], m[1], s=260, color=RENK[k], edgecolor="white", lw=3, zorder=5)
    konum = {0: (3.1, 2.8), 1: (-0.9, -3.45), 2: (-2.9, 2.35)}
    for k in range(3):
        ax.text(*konum[k], AD[k], fontsize=22, fontweight="bold", ha="center", color=LAC,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=RENK[k], lw=2), zorder=6)
    for c, ad, dx, dy in (("proposed_credit_limit", "önerilen limit", 0.1, -0.42), ("current_address_months_count", "adreste süre", 0.12, 0.05)):
        v = yuk.loc[c, ["PC1", "PC2"]].to_numpy() * 3.2
        ax.annotate("", xy=v, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=LAC, lw=2.6, mutation_scale=22), zorder=7)
        ax.text(v[0] + dx, v[1] + dy, ad, fontsize=18, color=LAC, fontstyle="italic", zorder=7,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.8))
    ax.set_xlabel("PC1 (kredi)")
    ax.set_ylabel("PC2 (adres geçmişi)")
    ax.set_xlim(-4.6, 4.6)
    ax.set_ylim(-4.0, 3.4)
    fig.tight_layout()
    kaydet(fig, "g_kumeler")


def g_isi():
    z = pd.DataFrame(R["k04_profiller"]["zort"]).set_index("degisken")
    b = z.iloc[:7]
    ad = {"proposed_credit_limit": "Önerilen limit", "credit_risk_score": "Kredi risk skoru",
          "current_address_months_count": "Mevcut adreste süre", "prev_address_months_count_eksik": "Önceki adres boş",
          "housing_status=BA": "Konut durumu BA", "housing_status=BC": "Konut durumu BC", "housing_status=BE": "Konut durumu BE",
          "date_of_birth_distinct_emails_4w": "Aynı doğum tarihli e-posta", "income": "Gelir", "bank_months_count": "Önceki hesap yaşı",
          "bank_branch_count_8w": "Şubede başvuru", "phone_home_valid": "Ev telefonu geçerli"}
    e2 = R["k04_profiller"]["eta2"]
    fig, ax = plt.subplots(figsize=(10.2, 5.6))
    ax.imshow(b.values, cmap=IKI, vmin=-1.35, vmax=1.35, aspect="auto")
    ax.set_xticks(range(3), AD, fontsize=19)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(b)), [ad.get(c, C.tr(c)) for c in b.index], fontsize=19)
    ax.grid(False)
    ax.spines["bottom"].set_visible(False)
    for i in range(len(b)):
        for j in range(3):
            v = b.values[i, j]
            ax.text(j, i, ("+" if v > 0 else "") + tr(v, 2).replace("-", "−"), ha="center", va="center", fontsize=18,
                    color="white" if abs(v) > 0.8 else LAC)
        ax.text(2.62, i, tr(e2[b.index[i]], 2), ha="left", va="center", fontsize=18, color=IKINCIL)
    ax.text(2.62, -0.85, "η²", ha="left", va="center", fontsize=19, color=IKINCIL)
    fig.tight_layout()
    kaydet(fig, "g_isi")


def g_etiket():
    t = pd.DataFrame(R["k04_profiller"]["sahte_gelecek"]).set_index("kume")
    genel = R["k04_profiller"]["dis_dogrulama"]["genel_oran_te"]
    fig, axs = plt.subplots(1, 2, figsize=(12.8, 7.5), gridspec_kw={"width_ratios": [1, 1.12]})
    x = np.arange(3)
    axs[0].bar(x, t.oran, color=RENK, width=0.6)
    axs[0].errorbar(x, t.oran, yerr=[t.oran - t.alt, t.ust - t.oran], fmt="none", ecolor=LAC, elinewidth=2, capsize=6)
    for i, v in enumerate(t.oran):
        axs[0].text(i, t.ust.iloc[i] + 0.0007, yz(v, 2), ha="center", fontsize=24, fontweight="bold")
    axs[0].axhline(genel, color=LAC, lw=2, ls="--")
    axs[0].text(2.45, genel + 0.0004, f"genel {yz(genel, 1)}", ha="right", fontsize=18, color=IKINCIL)
    axs[0].set_ylim(0, 0.031)
    axs[0].yaxis.set_major_formatter(YUZDE1)
    axs[0].set_xticks(x, ["Yüksek\nlimitli", "Yeni\nadresli", "Yerleşik"], fontsize=19)
    axs[0].set_title("Sahte başvuru oranı")
    w = 0.38
    axs[1].bar(x - w / 2 - 0.01, t.pay, width=w, color=GRI)
    axs[1].bar(x + w / 2 + 0.01, t.sahte_payi, width=w, color=RENK)
    for i in range(3):
        axs[1].text(i - w / 2, t.pay.iloc[i] + 0.012, yz(t.pay.iloc[i]), ha="center", fontsize=19, color=IKINCIL)
        axs[1].text(i + w / 2, t.sahte_payi.iloc[i] + 0.012, yz(t.sahte_payi.iloc[i]), ha="center", fontsize=21, fontweight="bold")
    axs[1].set_ylim(0, 0.76)
    axs[1].yaxis.set_major_formatter(YUZDE)
    axs[1].set_xticks(x, ["Yüksek\nlimitli", "Yeni\nadresli", "Yerleşik"], fontsize=19)
    axs[1].set_title("Kümenin payı: gri başvuru, renkli sahte")
    fig.tight_layout(w_pad=2.5)
    kaydet(fig, "g_etiket")


def g_anomali():
    t = pd.DataFrame(R["k04_profiller"]["anomali"]).set_index("yontem").sort_values("yakalama_ilk5")
    ad = {"Gauss karışımı (−log olabilirlik)": "Gauss karışımı", "PCA yeniden kurma hatası": "PCA yeniden kurma hatası"}
    fig, ax = plt.subplots(figsize=(11, 5.6))
    y = np.arange(len(t))
    ax.barh(y, t.yakalama_ilk5, color=LAC, height=0.58)
    ax.errorbar(t.yakalama_ilk5, y, xerr=[t.yakalama_ilk5 - t.alt, t.ust - t.yakalama_ilk5], fmt="none", ecolor="#9AA1AF", elinewidth=2.5, capsize=5)
    for i, v in enumerate(t.yakalama_ilk5):
        ax.text(t.ust.iloc[i] + 0.003, i, yz(v, 1), va="center", fontsize=20, fontweight="bold")
    ax.axvline(0.05, color=RENK[0], lw=2.5, ls="--")
    ax.text(0.0515, len(t) - 0.42, "rastgele inceleme %5", fontsize=18, color=IKINCIL, va="bottom")
    ax.set_yticks(y, [ad.get(c, c) for c in t.index], fontsize=19)
    ax.set_xlim(0, 0.135)
    ax.set_ylim(-0.6, len(t) - 0.05)
    ax.xaxis.set_major_formatter(YUZDE)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("En yüksek skorlu %5 incelenince yakalanan sahte (ay 6–7)", fontsize=18)
    fig.tight_layout()
    kaydet(fig, "g_anomali")


def g_zaman():
    z = R["k05_zaman"]
    o = pd.DataFrame(z["oran"]).set_index("ay")
    m = np.array(z["ari_matris"])
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(17, 6.0), gridspec_kw={"width_ratios": [1.45, 1]})
    for j, a in enumerate(AD):
        a1.plot(o.index, o[a], color=RENK[j], marker="o")
        a1.text(7.15, o[a].iloc[-1], a, fontsize=19, va="center")
    a1.axvspan(5.5, 7.1, color="#F1EFEA", zorder=0)
    a1.text(6.3, 0.0312, "görülmemiş aylar", ha="center", fontsize=17, color=IKINCIL)
    a1.set_xlim(-0.2, 9.0)
    a1.set_xticks(range(8))
    a1.set_ylim(0, 0.0335)
    a1.yaxis.set_major_formatter(YUZDE1)
    a1.set_xlabel("Ay")
    a1.set_title("Kümelerde sahte başvuru oranı")
    a2.imshow(m, cmap=TEK, vmin=0, vmax=1)
    for i in range(8):
        for j in range(8):
            if i != j:
                a2.text(j, i, tr(m[i, j], 1), ha="center", va="center", fontsize=15, color="white" if m[i, j] > 0.55 else LAC)
    a2.set_xticks(range(8))
    a2.set_yticks(range(8))
    a2.set_xlabel("Ay")
    a2.grid(False)
    a2.spines["bottom"].set_visible(False)
    a2.set_title("Her ay sıfırdan kümelense: benzerlik (ARI)", fontsize=19)
    fig.tight_layout(w_pad=2)
    kaydet(fig, "g_zaman")


def g_yas():
    z = R["k06_adillik"]
    o = pd.DataFrame(z["onluk"]).set_index("yas")
    o = o[o.n >= 1000]
    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.bar(range(len(o)), o.FPR, color=[LAC if a >= 50 else "#9AA1AF" for a in o.index], width=0.68)
    for i, v in enumerate(o.FPR):
        ax.text(i, v + 0.008, yz(v), ha="center", fontsize=20, fontweight="bold")
    ax.set_xticks(range(len(o)), [str(a) for a in o.index])
    ax.set_xlabel("Yaş (onluk)")
    ax.yaxis.set_major_formatter(YUZDE)
    ax.set_ylim(0, 0.62)
    ax.set_title("Dürüst başvuranın Yüksek limitli kümeye düşme oranı")
    ax.text(0.02, 0.93, "gri: 50 yaş altı · lacivert: 50 ve üstü", transform=ax.transAxes, fontsize=17, color=IKINCIL)
    fig.tight_layout()
    kaydet(fig, "g_yas")


if __name__ == "__main__":
    for f in (g_tuzak, g_pca, g_k, g_silhouette, g_kumeler, g_isi, g_etiket, g_anomali, g_zaman, g_yas):
        f()
        print("çizildi:", f.__name__)
