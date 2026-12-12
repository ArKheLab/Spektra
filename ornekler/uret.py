"""Test örneklerini üretir. Bütün veriler temsilidir, gerçek ölçüm değildir.

Çalıştırma (proje klasöründe): .venv\\Scripts\\python ornekler\\uret.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages

KLASOR = Path(__file__).parent
KIRMIZI, YESIL = "#d62728", "#2ca02c"  # matplotlib'in varsayılan kırmızısı ve yeşili
BOYUT, DPI = (10, 6), 110  # 1100 x 660 piksel: 1200 sınırının altında, küçültülmez

ELEKTRIK = {
    "dosya": "kampus_elektrik.png",
    "tur": "cubuk",
    "baslik": "Örnek kampüs aylık elektrik tüketimi (kWh)",
    "birim": "kWh",
    "kategoriler": ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran"],
    "seriler": [
        {"ad": "Derslikler", "renk": KIRMIZI, "degerler": [420, 390, 360, 310, 280, 190]},
        {"ad": "Laboratuvarlar", "renk": YESIL, "degerler": [350, 410, 330, 340, 250, 230]},
    ],
}
SICAKLIK = {
    "dosya": "deney_sicaklik.png",
    "tur": "cizgi",
    "baslik": "Örnek deney: sıvıların soğuması (°C)",
    "birim": "°C",
    "kategoriler": ["0 dk", "5 dk", "10 dk", "15 dk", "20 dk", "25 dk"],
    "seriler": [
        {"ad": "A sıvısı", "renk": KIRMIZI, "degerler": [90, 74, 61, 51, 43, 37]},
        {"ad": "B sıvısı", "renk": YESIL, "degerler": [82, 70, 64, 58, 53, 49]},
    ],
}
ULASIM = {
    "dosya": "ulasim_pasta.png",
    "tur": "pasta",
    "baslik": "Örnek anket: okula ulaşım (%)",
    "birim": "%",
    "kategoriler": ["Otobüs", "Yürüyerek", "Bisiklet"],
    "renkler": [KIRMIZI, YESIL, "#1f77b4"],
    "degerler": [45, 35, 20],
}


def ciz(v):
    fig, ax = plt.subplots(figsize=BOYUT, dpi=DPI)
    if v["tur"] == "pasta":
        dilimler, *_ = ax.pie(
            v["degerler"], colors=v["renkler"], autopct="%d%%", pctdistance=1.12, startangle=90
        )
        ax.legend(dilimler, v["kategoriler"], loc="center left", bbox_to_anchor=(1.05, 0.5))
    else:
        x = np.arange(len(v["kategoriler"]))
        for i, s in enumerate(v["seriler"]):
            if v["tur"] == "cubuk":
                cubuk = ax.bar(x + (i - 0.5) * 0.4, s["degerler"], 0.4, color=s["renk"], label=s["ad"])
                ax.bar_label(cubuk, padding=2)
            else:
                ax.plot(x, s["degerler"], color=s["renk"], linewidth=4, label=s["ad"])
                # Etiketler çakışmasın: o noktada yüksek olan serininki üstte, diğerininki altta
                diger = v["seriler"][1 - i]["degerler"]
                for xi, d, o in zip(x, s["degerler"], diger):
                    ax.annotate(str(d), (xi, d), (0, 9 if d > o else -19), textcoords="offset points", ha="center")
        ax.set_xticks(x, v["kategoriler"])
        ax.set_ylabel(v["birim"])
        ax.margins(y=0.12)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend()
    ax.set_title(v["baslik"])
    fig.text(0.99, 0.01, "Temsili veri", ha="right", fontsize=9)
    return fig


def gradyanli():
    """Renk geçişli çubuklar: uygulamanın düzeltmeyi reddetmesi gereken örnek."""
    fig, ax = plt.subplots(figsize=BOYUT, dpi=DPI)
    gecis = np.linspace(0, 1, 256)[:, None]
    for x, (h, harita) in enumerate(zip([60, 85, 45, 70], ["Reds", "Greens", "Reds", "Greens"])):
        ax.imshow(gecis, extent=(x - 0.35, x + 0.35, 0, h), origin="lower", cmap=harita, aspect="auto")
    ax.set(xlim=(-0.6, 3.6), ylim=(0, 100), title="Örnek: renk geçişli grafik")
    ax.set_xticks(range(4), ["A", "B", "C", "D"])
    fig.text(0.99, 0.01, "Temsili veri", ha="right", fontsize=9)
    return fig


def main():
    plt.rcParams["font.size"] = 12
    grafikler = [ELEKTRIK, SICAKLIK, ULASIM]
    for v in grafikler:
        ciz(v).savefig(KLASOR / v["dosya"])
    gradyanli().savefig(KLASOR / "renk_gecisli.png")
    with PdfPages(KLASOR / "ders_notu.pdf") as pdf:
        for v in (ELEKTRIK, SICAKLIK):
            pdf.savefig(ciz(v))
    plt.close("all")
    (KLASOR / "dogru_degerler.json").write_text(
        json.dumps(
            {
                "not": "Temsili veridir, gerçek ölçüm değildir.",
                "grafikler": grafikler,
                "renk_gecisli": ["renk_gecisli.png"],
                "pdf": {"dosya": "ders_notu.pdf", "sayfalar": [ELEKTRIK["dosya"], SICAKLIK["dosya"]]},
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
