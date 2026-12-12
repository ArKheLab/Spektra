"""TASK-008: ikinci turun tekrarlanabilir hata denemeleri."""
import json

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

from ArKhe import yapay_zeka
from ArKhe.duzeltme import kontrast
from ArKhe.sunucu import app
from test_codex import bloklar, coz, fark, grafik, kaydet_fig, kodla, yukle
from matplotlib import pyplot as plt
from test_yapay_zeka import SahteGemini, YORUM


@pytest.mark.parametrize("duzeltilebilir_cift_var", [False, True])
def test_korunan_zemin_ve_gri_seri_karisinca_uyari(duzeltilebilir_cift_var):
    zemin = (0, 72, 48)
    gri = (70, 70, 70)
    resim = Image.new("RGB", (240, 170), zemin)
    ciz = ImageDraw.Draw(resim)
    ciz.rectangle((60, 30, 120, 125), fill=gri)
    if duzeltilebilir_cift_var:
        ciz.rectangle((134, 34, 161, 125), fill=(214, 39, 40))
        ciz.rectangle((171, 34, 198, 125), fill=(44, 160, 44))

    with TestClient(app, raise_server_exceptions=False) as istemci:
        cevap = yukle(istemci, kodla(resim))
    assert cevap.status_code == 200
    [sayfa] = cevap.json()["sayfalar"]
    assert sayfa["durum"] == "uyari"
    sonuc = coz(sayfa["duzeltilmis"])
    assert tuple(sonuc[0, 0]) == zemin
    assert tuple(sonuc[70, 80]) == gri
    assert fark(sonuc[0, 0], sonuc[70, 80]) < 12


@pytest.mark.parametrize("dis_cerceve", ["white", "#b9b9b9"])
def test_cerceveli_renkli_gorselde_kontrast_figurin_zemininden_olculur(dis_cerceve):
    resim = Image.new("RGB", (360, 210), dis_cerceve)
    ciz = ImageDraw.Draw(resim)
    zemin = (59, 34, 82)
    ciz.rectangle((12, 12, 347, 197), fill=zemin)
    for x, renk in [(30, "#d62728"), (140, "#2ca02c"), (240, "#0050d2")]:
        ciz.rectangle((x, 35, x+85, 165), fill=renk)
    with TestClient(app) as istemci:
        [sayfa] = yukle(istemci, kodla(resim)).json()["sayfalar"]

    kaynak, sonuc = (coz(sayfa[k]) for k in ("orijinal", "duzeltilmis"))
    mask = (kaynak == zemin).all(axis=2)
    np.testing.assert_array_equal(kaynak[mask], sonuc[mask])
    rapor = sayfa["rapor"]
    assert rapor["zemin"] == "koyu mor"
    oranlar = {r["hex"]: r["oran"] for r in rapor["kontrast"]}
    for x in (60, 170, 270):
        renk = sonuc[60, x]
        assert oranlar["#%02x%02x%02x" % tuple(renk)] == round(kontrast(renk, zemin), 1)


@pytest.mark.parametrize("yari_cap, kalite", [(4, 95), (7, 95), (12, 40)])
def test_jpgde_kucuk_isaretler_karisirken_basari_verilmez(yari_cap, kalite):
    resim = bloklar()
    ciz = ImageDraw.Draw(resim)
    n = yari_cap
    ciz.ellipse((30-n, 15-n, 30+n, 15+n), fill=(0, 90, 220))
    ciz.polygon([(60-n, 15+n), (60, 15-n), (60+n, 15+n)], fill=(90, 60, 220))
    with TestClient(app) as istemci:
        [sayfa] = yukle(istemci, kodla(resim, "JPEG", quality=kalite), "isaret.jpg").json()["sayfalar"]

    kaynak, sonuc = (coz(sayfa[k]) for k in ("orijinal", "duzeltilmis"))
    assert fark(kaynak[15, 30], kaynak[15, 60]) < 12
    assert sayfa["durum"] == "uyari" or (
        sayfa["durum"] == "duzeltildi" and fark(sonuc[15, 30], sonuc[15, 60]) >= 12
    )


@pytest.mark.parametrize("harita, kenar", [("coolwarm",148),("cividis",148),("cividis",255),("turbo",148),("turbo",255)])
def test_kucuk_3b_yuzeyler_degistirilmez(harita, kenar):
    fig = plt.figure(figsize=(2.5, 2.5), dpi=kenar / 2.5)
    try:
        ax = fig.add_subplot(projection="3d")
        x, y = np.meshgrid(np.linspace(-2.5, 2.5, 82), np.linspace(-2.5, 2.5, 82))
        ax.plot_surface(x, y, np.sin(x) * np.cos(y), cmap=harita, linewidth=0)
        dosya = kodla(Image.fromarray(kaydet_fig(fig)))
    finally:
        plt.close(fig)
    with TestClient(app) as istemci:
        [sayfa] = yukle(istemci, dosya).json()["sayfalar"]
    assert sayfa["durum"] == "duzeltilemez"
    assert sayfa["orijinal"] == sayfa["duzeltilmis"]

@pytest.mark.parametrize("tur", ["cubuk", "cizgi", "pasta", "dagilim", "kesikli", "ince"])
@pytest.mark.parametrize("kalite", [30, 95])
def test_iki_serili_duz_jpg_renk_gecisli_sayilmaz(tur, kalite):
    veri = kodla(grafik(tur, 2), "JPEG", quality=kalite)
    with TestClient(app) as istemci:
        [sayfa] = yukle(istemci, veri, "duz.jpg").json()["sayfalar"]
    assert sayfa["durum"] != "duzeltilemez"


@pytest.mark.parametrize("kalite", [30,95])
def test_ince_jpg_cizgiler_karisirken_sorun_yok_denmez(kalite):
    resim = grafik("ince", 2)
    pix = np.asarray(resim, dtype=float)
    renkler = [(214, 39, 40), (44, 160, 44)]
    uzakliklar = [np.linalg.norm(pix - renk, axis=2) for renk in renkler]
    cizgiler = [r <= np.quantile(r[r < 70], .35) for r in uzakliklar]
    with TestClient(app) as istemci:
        [sayfa] = yukle(istemci, kodla(resim, "JPEG", quality=kalite), "ince.jpg").json()["sayfalar"]
    once, sonra = [coz(sayfa[k]) for k in ("orijinal", "duzeltilmis")]
    once_renkler = [np.median(once[m], axis=0).astype(np.uint8) for m in cizgiler]
    sonra_renkler = [np.median(sonra[m], axis=0).astype(np.uint8) for m in cizgiler]
    assert fark(*once_renkler) < 12
    assert sayfa["durum"] == "uyari" or (sayfa["durum"] == "duzeltildi" and fark(*sonra_renkler) >= 12)


def test_grafik_olmayan_yorumda_degerler_ve_seriler_gosterilmez(tmp_path, monkeypatch):
    sahte = SahteGemini()
    oge = {"yer":"Üstte","ne":"Giriş kutusu","renk_no":0,"kontrol_gerekli":False}
    sahte.metin = json.dumps({**YORUM, "grafik_mi":False, "grafik_sayisi":0, "ogeler":[oge]})
    monkeypatch.setattr(yapay_zeka.httpx, "post", sahte.post)
    monkeypatch.setattr(yapay_zeka, "ONBELLEK", tmp_path)
    monkeypatch.setenv("GEMINI_API_KEY", "taklit-anahtar")
    with TestClient(app) as istemci:
        cevap = istemci.post("/api/acikla", files={"dosya": ("sema.png", kodla(bloklar()))},
                            data={"renkler": json.dumps([{"ad":"mavi","hex":"#0050d2"}])})
    assert cevap.status_code == 200
    sonuc = cevap.json()
    assert sonuc["durum"] == "hazir"
    assert sonuc["ogeler"] == [oge]
    assert sonuc["seriler"] == sonuc["degerler"] == []
