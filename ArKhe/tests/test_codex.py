"""TASK-006: sentetik grafiklerle dosya, ölçüm ve piksel kontrolleri."""
import base64
import io
import os
from itertools import combinations

import httpx
import matplotlib
import numpy as np
import pymupdf
import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import to_rgb
from skimage.color import rgb2lab

from ArKhe.simulasyon import renk_farki, simule_et
from ArKhe.sunucu import app

KIRMIZI = (214, 39, 40)
YESIL = (44, 160, 44)
MAVI = (0, 80, 210)
RENKLER = ["#d62728", "#2ca02c", "#0050d2", "#cc79a7", "#e69f00",
           "#56b4e9", "#5f2900", "#8329a7", "#f0e442", "#087966"]


@pytest.fixture
def istemci():
    adres = os.environ.get("ARKHE_TEST_URL")
    if adres:
        with httpx.Client(base_url=adres, timeout=60, trust_env=False) as client:
            yield client
    else:
        with TestClient(app) as client:
            yield client


def kodla(resim, bicim="PNG", **ayarlar):
    tampon = io.BytesIO()
    resim.save(tampon, bicim, **ayarlar)
    return tampon.getvalue()


def coz(adres):
    return np.asarray(Image.open(io.BytesIO(base64.b64decode(adres.split(",", 1)[1]))))


def yukle(istemci, veri, ad="grafik.png"):
    return istemci.post("/api/yukle", files={"dosya": (ad, veri)})


def grafik(tur="cubuk", seri=2, zemin="white", dpi=90):
    fig, ax = plt.subplots(figsize=(4.2, 2.6), dpi=dpi, facecolor=zemin)
    try:
        ax.set_facecolor(zemin)
        for i, renk in enumerate(RENKLER[:seri]):
            if tur == "pasta":
                ax.pie(range(1, seri + 1), colors=RENKLER[:seri], autopct="%1.0f%%")
                break
            if tur == "cubuk":
                ax.bar(i, 3 + i % 4, color=renk)
            elif tur == "dagilim":
                ax.scatter([1, 2, 3], [i + 1, i + 2, i + 1], c=renk, s=26)
            else:
                ax.plot([0, 1, 2, 3], [i + 1, i + 2, i + 2, i + 1], color=renk,
                        linewidth=72 / dpi if tur == "ince" else 2.5,
                        linestyle="--" if tur == "kesikli" else "-")
        ax.set_title("Aylık ölçüm 42", color="white" if zemin == "#242424" else "black")
        ax.text(.03, .86, "Seri 7", color=RENKLER[0], transform=ax.transAxes)
        tampon = io.BytesIO()
        fig.savefig(tampon, format="png")
        return Image.open(tampon).convert("RGB")
    finally:
        plt.close(fig)


def bloklar(zemin="white", yazi=False):
    resim = Image.new("RGB", (360, 210), zemin)
    ciz = ImageDraw.Draw(resim)
    for x, renk in zip((15, 130, 245), (KIRMIZI, YESIL, MAVI)):
        ciz.rectangle((x, 30, x + 95, 165), fill=renk)
        ciz.rectangle((x, 185, x + 24, 201), fill=renk)
    ciz.rectangle((260, 175, 285, 180), fill=(132,) * 3)
    if yazi:
        # Siyah sayı, renkli LCD yumuşatmasının kenar örnekleri.
        ciz.line((50, 50, 78, 50, 58, 87), fill="black", width=4)
        ciz.line((51, 47, 79, 47, 61, 83), fill=(139, 34, 38), width=1)
    return resim


def fotografa_benzer():
    from skimage import data

    return Image.fromarray(data.astronaut()).resize((320, 320))


def gecis(tur):
    if tur == "fotograf":
        return fotografa_benzer()
    if tur == "3b":
        fig = plt.figure(figsize=(3, 3), dpi=90)
        try:
            ax = fig.add_subplot(projection="3d")
            x, y = np.meshgrid(np.linspace(-2, 2, 90), np.linspace(-2, 2, 90))
            ax.plot_surface(x, y, np.cos(x * x + y * y), cmap="viridis", linewidth=0)
            return Image.fromarray(kaydet_fig(fig))
        finally:
            plt.close(fig)
    kanal = np.tile(np.arange(256, dtype=np.uint8), (160, 1))
    return Image.fromarray(np.stack([kanal, 255 - kanal, kanal // 2], -1))


def kaydet_fig(fig):
    tampon = io.BytesIO()
    fig.savefig(tampon, format="png")
    return np.asarray(Image.open(tampon).convert("RGB"))


def pdf(sayi, parolali=False):
    with pymupdf.open() as belge:
        veri = kodla(bloklar())
        for no in range(sayi):
            w, h = ((420, 300) if no % 2 == 0 else (300, 420))
            sayfa = belge.new_page(width=w, height=h)
            if sayi <= 2:
                sayfa.insert_image(pymupdf.Rect(20, 20, w - 20, h - 20), stream=veri)
        ayarlar = {"encryption": pymupdf.PDF_ENCRYPT_AES_256, "user_pw": "ornek"} if parolali else {}
        return belge.tobytes(**ayarlar)


def fark(renk1, renk2):
    cift = np.array([[renk1, renk2]], dtype=np.uint8)
    return min(float(renk_farki(sonuc[:, :1], sonuc[:, 1:]).item())
               for sonuc in (simule_et(cift, "deuteranopia"), simule_et(cift, "protanopia")))


@pytest.mark.parametrize("durum, kod, ipucu", [
    ("bos", 400, "boş"), ("bozuk_png", 400, "açılamadı"),
    ("bozuk_pdf", 400, "PDF açılamadı"), ("parolali", 400, "parola"),
    ("21_sayfa", 400, "20 sayfa"), ("buyuk", 413, "20 MB"),
])
def test_gecersiz_dosyalar(istemci, durum, kod, ipucu):
    veri = {
        "bos": lambda: b"", "bozuk_png": lambda: b"PNG degil",
        "bozuk_pdf": lambda: b"%PDF-1.7\nbozuk", "parolali": lambda: pdf(1, True),
        "21_sayfa": lambda: pdf(21), "buyuk": lambda: bytes(20 * 1024 * 1024 + 1),
    }[durum]()
    cevap = yukle(istemci, veri)
    assert cevap.status_code == kod
    assert ipucu in cevap.json()["detail"]
    assert istemci.get("/").status_code == 200


@pytest.mark.parametrize("tur, seri, zemin", [
    ("cubuk", 2, "white"), ("cizgi", 3, "white"), ("pasta", 4, "white"),
    ("dagilim", 5, "white"), ("kesikli", 6, "white"), ("ince", 7, "white"),
    ("cubuk", 8, "#242424"), ("cubuk", 9, "#e5d8bd"), ("cubuk", 10, "white"),
])
def test_grafik_bicimleri(istemci, tur, seri, zemin):
    resim = grafik(tur, seri, zemin)
    cevap = yukle(istemci, kodla(resim))
    assert cevap.status_code == 200
    [sayfa] = cevap.json()["sayfalar"]
    a, b = [coz(sayfa[k]) for k in ("orijinal", "duzeltilmis")]
    np.testing.assert_array_equal(a, resim)
    assert a.shape == b.shape
    if sayfa["durum"] == "duzeltildi":
        renkler = [np.rint(np.array(to_rgb(r)) * 255).astype(int) for r in RENKLER[:seri]]
        cikan = [b[(a == r).all(2)] for r in renkler]
        for x, y in combinations([p for p in cikan if len(p)], 2):
            assert fark(np.median(x, axis=0), np.median(y, axis=0)) >= 12


@pytest.mark.parametrize("kalite", [30, 65, 95])
def test_jpg(istemci, kalite):
    cevap = yukle(istemci, kodla(grafik(), "JPEG", quality=kalite), "grafik.jpg")
    assert cevap.status_code == 200
    [sayfa] = cevap.json()["sayfalar"]
    assert sayfa["durum"] in {"duzeltildi", "uyari", "duzeltilemez"}
    assert coz(sayfa["orijinal"]).shape == coz(sayfa["duzeltilmis"]).shape


@pytest.mark.parametrize("boyut", [(1, 1), (4, 3500), (2200, 120)])
def test_boyutlar(istemci, boyut):
    [sayfa] = yukle(istemci, kodla(Image.new("RGB", boyut, "white"))).json()["sayfalar"]
    w, h = boyut
    assert coz(sayfa["orijinal"]).shape == (max(1, round(h * min(1, 1200 / w))), min(w, 1200), 3)


def test_saydam_png(istemci):
    resim = Image.new("RGBA", (90, 120), (255, 0, 0, 0))
    [sayfa] = yukle(istemci, kodla(resim)).json()["sayfalar"]
    assert (coz(sayfa["orijinal"]) == 255).all()


def test_cmyk_jpg(istemci):
    [sayfa] = yukle(istemci, kodla(bloklar().convert("CMYK"), "JPEG"), "grafik.jpg").json()["sayfalar"]
    assert coz(sayfa["orijinal"]).shape == (210, 360, 3)


def test_yatay_dikey_pdf(istemci):
    cevap = yukle(istemci, pdf(2), "iki_yon.pdf")
    assert cevap.status_code == 200
    yatay, dikey = cevap.json()["sayfalar"]
    assert [yatay["no"], dikey["no"]] == [1, 2]
    assert coz(yatay["orijinal"]).shape[0] < 1200
    assert coz(dikey["orijinal"]).shape[0] > 1200


@pytest.mark.parametrize("tur", [
    "gradyan", "fotograf", "3b",
])
def test_gecisli_gorsel_degismez(istemci, tur):
    [sayfa] = yukle(istemci, kodla(gecis(tur))).json()["sayfalar"]
    assert sayfa["durum"] == "duzeltilemez"
    assert sayfa["duzeltilmis"] == sayfa["orijinal"]


def test_renk_duzeltme_ve_rapor(istemci):
    [sayfa] = yukle(istemci, kodla(bloklar())).json()["sayfalar"]
    a, b, gri = [coz(sayfa[x]) for x in ("orijinal", "duzeltilmis", "siyah_beyaz")]
    assert sayfa["durum"] == "duzeltildi"
    assert fark(KIRMIZI, YESIL) < 12 <= fark(b[60, 50], b[60, 170])
    notr = np.ptp(a, axis=2) == 0
    np.testing.assert_array_equal(a[notr], b[notr])
    np.testing.assert_array_equal(a[(a == MAVI).all(2)], b[(a == MAVI).all(2)])
    for r in (KIRMIZI, YESIL):
        assert len(np.unique(b[(a == r).all(2)], axis=0)) == 1
    assert np.max(np.ptp(gri, axis=2)) <= 1
    rapor = sayfa["rapor"]
    [cift] = rapor["ciftler"]
    assert cift["once"] == round(fark(KIRMIZI, YESIL), 1)
    assert cift["sonra"] == round(fark(b[60, 50], b[60, 170]), 1)
    assert rapor["parlaklik"]["esik"] == 20 and rapor["kontrast_esik"] == 3


def test_siyah_yazinin_renkli_kenari(istemci):
    [sayfa] = yukle(istemci, kodla(bloklar(yazi=True))).json()["sayfalar"]
    a, b = [coz(sayfa[k]) for k in ("orijinal", "duzeltilmis")]
    siyah = (a == 0).all(2)
    assert siyah.any()
    np.testing.assert_array_equal(a[siyah], b[siyah])
    # Kenar, blok rengi ile siyahın karışımıdır (yaklaşık 2/3 kırmızı). Blok yeni renge geçince kenar da
    # aynı oranda yeni renkle karışmalı; eski kırmızıda kalsaydı rakamın çevresinde kırmızı iz olurdu.
    kenar = (a == (139, 34, 38)).all(2)
    assert kenar.any()
    yeni_blok = b[60, 20].astype(float)
    assert np.abs(b[kenar] - 0.66 * yeni_blok).max() <= 20


def test_kucuk_isaretler_duzeltildi_durumunda_ayrismali(istemci):
    resim = bloklar()
    ciz = ImageDraw.Draw(resim)
    ciz.rectangle((30, 6, 37, 13), fill=(0, 90, 220))
    ciz.rectangle((60, 6, 67, 13), fill=(90, 60, 220))
    [sayfa] = yukle(istemci, kodla(resim)).json()["sayfalar"]
    b = coz(sayfa["duzeltilmis"])
    assert sayfa["durum"] != "duzeltildi" or fark(b[9, 33], b[9, 63]) >= 12


def test_renkli_zeminde_gercek_kontrast(istemci):
    [sayfa] = yukle(istemci, kodla(bloklar("#3b2252"))).json()["sayfalar"]
    b = coz(sayfa["duzeltilmis"])
    zemin, seri = [b[y, x] for y, x in ((1, 1), (60, 170))]
    l_zemin, l_seri = rgb2lab(np.array([[zemin, seri]], dtype=np.uint8))[0, :, 0]
    koyu, acik = sorted(((l + 16) / 116) ** 3 + .05 for l in (l_zemin, l_seri))
    seri_hex = "#%02x%02x%02x" % tuple(seri)
    [olcum] = [r for r in sayfa["rapor"]["kontrast"] if r["hex"] == seri_hex]
    assert olcum["oran"] == round(acik / koyu, 1)


def test_dagilim_grafiginde_durum_raporla_tutarli(istemci):
    resim = grafik("dagilim", 2)
    [sayfa] = yukle(istemci, kodla(resim)).json()["sayfalar"]
    if sayfa["durum"] == "uyari":
        assert "Dikkatli okuyun" in sayfa["mesaj"]
    else:
        assert sayfa["durum"] == "duzeltildi"
        assert all(c["ayristi"] for c in sayfa["rapor"]["ciftler"])

@pytest.mark.parametrize("sinir", ["20 MB", "20 sayfa"])
def test_yukleme_siniri_dahil(istemci, sinir):
    if sinir == "20 MB":
        veri = kodla(Image.new("RGB", (2, 2), "white")).ljust(20 * 1024 * 1024, b"\0")
        ad, beklenen_sayfa = "sinir.png", 1
    else:
        with pymupdf.open() as belge:
            for _ in range(20):
                belge.new_page(width=400, height=20)
            veri = belge.tobytes()
        ad, beklenen_sayfa = "sinir.pdf", 20
    cevap = yukle(istemci, veri, ad)
    assert cevap.status_code == 200
    assert len(cevap.json()["sayfalar"]) == beklenen_sayfa


@pytest.mark.parametrize("boy", [5, 8, 14])
@pytest.mark.parametrize("cift", [((0, 90, 220), (90, 60, 220)), ((200, 60, 30), (90, 120, 20)), (KIRMIZI, YESIL)])
def test_kucuk_isaret_boylari(istemci, boy, cift):
    resim = Image.new("RGB", (360, 210), "white")
    ciz = ImageDraw.Draw(resim)
    ciz.rectangle((245, 30, 340, 165), fill=(230, 159, 0))
    for n in range(4):
        for x, renk in zip((20, 120), cift):
            ciz.rectangle((x + n * 20, 20 + n * 30, x + n * 20 + boy - 1, 20 + n * 30 + boy - 1), fill=renk)
    [sayfa] = yukle(istemci, kodla(resim)).json()["sayfalar"]
    b = coz(sayfa["duzeltilmis"])
    assert sayfa["durum"] == "duzeltildi"
    assert fark(b[22, 22], b[22, 122]) >= 12


@pytest.mark.parametrize("harita, boy", [("RdYlGn", 8), ("jet", 5)])
def test_baska_3b_yuzeyler_degismez(istemci, harita, boy):
    fig = plt.figure(figsize=(boy, boy * .7), dpi=100)
    try:
        x, y = np.meshgrid(np.linspace(-2, 2, 60), np.linspace(-2, 2, 60))
        fig.add_subplot(projection="3d").plot_surface(x, y, np.cos(x * x + y * y), cmap=harita)
        resim = Image.fromarray(kaydet_fig(fig))
    finally:
        plt.close(fig)
    [sayfa] = yukle(istemci, kodla(resim)).json()["sayfalar"]
    assert sayfa["durum"] == "duzeltilemez" and sayfa["duzeltilmis"] == sayfa["orijinal"]


@pytest.mark.parametrize("zemin", ["#3b2252", "#e5d8bd", "#dff0d8", "#1f3a5f"])
def test_renkli_zemin_boyanmaz(istemci, zemin):
    [sayfa] = yukle(istemci, kodla(bloklar(zemin))).json()["sayfalar"]
    a, b = [coz(sayfa[k]) for k in ("orijinal", "duzeltilmis")]
    arka = (a == a[1, 1]).all(2)
    np.testing.assert_array_equal(a[arka], b[arka])
    assert sayfa["durum"] == "duzeltildi"
    assert fark(b[60, 50], b[60, 170]) >= 12
    assert min(fark(b[60, 50], a[1, 1]), fark(b[60, 170], a[1, 1])) >= 12
