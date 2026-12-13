"""Birden çok grafikli deneme sayfalarını üretir. Bütün veriler temsilidir, gerçek ölçüm değildir.

Çalıştırma (proje klasöründe): .venv\\Scripts\\python ornekler\\coklu\\uret.py
Değerler grafikler arasında bilerek farklıdır: yanlış grafikten okunan değer hemen belli olur.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

KLASOR = Path(__file__).parent
KIRMIZI, YESIL, MAVI = "#d62728", "#2ca02c", "#1f77b4"


def grafik(tur, baslik, birim, kategoriler, seriler, yazili=True):
    """yazili=False: sayılar grafiğin üzerinde yazmaz, eksenden okunur."""
    return {"tur": tur, "baslik": baslik, "birim": birim, "kategoriler": kategoriler, "seriler": seriler, "yazili": yazili}


def seri(ad, renk, *degerler):
    return {"ad": ad, "renk": renk, "degerler": list(degerler)}


SAYFALAR = [
    {"dosya": "yan_yana_2.png", "izgara": (1, 2), "boyut": (12, 5), "grafikler": [
        grafik("cubuk", "Kütüphane ziyareti (kişi)", "kişi", ["Pzt", "Sal", "Çar", "Per"],
               [seri("Sabah", KIRMIZI, 120, 135, 150, 110), seri("Akşam", YESIL, 95, 160, 125, 140)]),
        grafik("cizgi", "Su tüketimi (m³)", "m³", ["Ocak", "Şubat", "Mart", "Nisan"],
               [seri("Yurt", KIRMIZI, 62, 58, 71, 80), seri("Yemekhane", YESIL, 33, 41, 38, 29)]),
    ]},
    {"dosya": "dort_grafik.png", "izgara": (2, 2), "boyut": (12, 9), "grafikler": [
        grafik("cubuk", "Geri dönüşüm (kg)", "kg", ["Eylül", "Ekim", "Kasım"],
               [seri("Kâğıt", KIRMIZI, 52, 67, 74), seri("Plastik", YESIL, 31, 45, 39)]),
        grafik("cizgi", "Bitki boyu (cm)", "cm", ["1. hafta", "2. hafta", "3. hafta", "4. hafta"],
               [seri("Güneşte", KIRMIZI, 4, 9, 15, 22), seri("Gölgede", YESIL, 3, 5, 8, 12)]),
        grafik("pasta", "Kulüp üyeleri (%)", "%", ["Müzik", "Spor", "Bilim"], [seri("", "", 48, 34, 18)]),
        grafik("cubuk", "Laboratuvar saatleri (saat)", "saat", ["Fizik", "Kimya", "Biyoloji"],
               [seri("Güz", KIRMIZI, 20, 30, 10), seri("Bahar", YESIL, 40, 20, 30)], yazili=False),
    ]},
    {"dosya": "ortak_lejant.png", "izgara": (1, 2), "boyut": (12, 6), "ortak_lejant": True,
     "ust_baslik": "Sınıflara göre not ortalaması (100 üzerinden)", "grafikler": [
        grafik("cubuk", "Matematik", "puan", ["1. sınıf", "2. sınıf", "3. sınıf"],
               [seri("Kız", KIRMIZI, 71, 64, 78), seri("Erkek", YESIL, 66, 69, 73)]),
        grafik("cubuk", "Tarih", "puan", ["1. sınıf", "2. sınıf", "3. sınıf"],
               [seri("Kız", KIRMIZI, 82, 59, 88), seri("Erkek", YESIL, 76, 85, 61)]),
     ]},
]


def ciz(ax, v, lejant):
    if v["tur"] == "pasta":
        ax.pie(v["seriler"][0]["degerler"], labels=v["kategoriler"], colors=[KIRMIZI, YESIL, MAVI], autopct="%d%%", startangle=90)
    else:
        x = np.arange(len(v["kategoriler"]))
        for i, s in enumerate(v["seriler"]):
            if v["tur"] == "cubuk":
                cubuk = ax.bar(x + (i - 0.5) * 0.4, s["degerler"], 0.4, color=s["renk"], label=s["ad"])
                if v["yazili"]:
                    ax.bar_label(cubuk, padding=2)
            else:
                ax.plot(x, s["degerler"], color=s["renk"], linewidth=3, label=s["ad"])
                diger = v["seriler"][1 - i]["degerler"]
                for xi, d, o in zip(x, s["degerler"], diger):
                    ax.annotate(str(d), (xi, d), (0, 7 if d > o else -16), textcoords="offset points", ha="center")
        ax.set_xticks(x, v["kategoriler"])
        ax.set_ylabel(v["birim"])
        ax.margins(y=0.25)
        ax.spines[["top", "right"]].set_visible(False)
        if not v["yazili"]:
            ax.set_yticks(range(0, 51, 10))
            ax.grid(axis="y", color="#cccccc")
            ax.set_axisbelow(True)
        if lejant:
            ax.legend(ncols=2, loc="upper right" if v["tur"] == "cubuk" else "upper left", fontsize=9)
    ax.set_title(v["baslik"])


def main():
    plt.rcParams["font.size"] = 11
    for s in SAYFALAR:
        fig, eksenler = plt.subplots(*s["izgara"], figsize=s["boyut"], dpi=100)
        ortak = s.get("ortak_lejant", False)
        for ax, v in zip(eksenler.flat, s["grafikler"]):
            ciz(ax, v, lejant=not ortak)
        fig.tight_layout(rect=(0, 0.1 if ortak else 0.03, 1, 0.92 if ortak else 1), pad=1.5)
        if ortak:
            fig.suptitle(s["ust_baslik"])
            fig.legend(*eksenler.flat[0].get_legend_handles_labels(), loc="lower center", ncols=2, bbox_to_anchor=(0.5, 0.02))
        fig.text(0.99, 0.01, "Temsili veri", ha="right", fontsize=9)
        fig.savefig(KLASOR / s["dosya"])
        plt.close(fig)
    (KLASOR / "dogru_degerler.json").write_text(
        json.dumps({"not": "Temsili veridir, gerçek ölçüm değildir.", "sayfalar": SAYFALAR}, ensure_ascii=False, indent=2),
        encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
