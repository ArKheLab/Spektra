"""Aşama 1 kontrolleri. Çalıştırma: .venv\\Scripts\\python -m pytest"""
import base64
import io
import json
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageColor

from ArKhe.goruntu import sayfalara_cevir
from ArKhe.simulasyon import TURLER, renk_farki, simule_et
from ArKhe.sunucu import app

ORNEKLER = Path(__file__).parents[2] / "ornekler"
DOGRU = json.loads((ORNEKLER / "dogru_degerler.json").read_text(encoding="utf-8"))
istemci = TestClient(app)


def png(resim):
    tampon = io.BytesIO()
    resim.save(tampon, "PNG")
    return tampon.getvalue()


def yukle(veri, ad="dosya.png"):
    return istemci.post("/api/yukle", files={"dosya": (ad, veri)})


def coz(adres):
    return np.asarray(Image.open(io.BytesIO(base64.b64decode(adres.split(",")[1]))))


@pytest.mark.parametrize("tur", TURLER)
def test_gri_tonlar_korunuyor(tur):
    gri = np.repeat(np.arange(256, dtype=np.uint8)[None, :, None], 3, axis=2)
    assert renk_farki(gri, simule_et(gri, tur)).max() < 0.5


@pytest.mark.parametrize("grafik", DOGRU["grafikler"], ids=lambda g: g["dosya"])
def test_ornekte_kirmizi_yesil_benzesiyor(grafik):
    rgb = sayfalara_cevir((ORNEKLER / grafik["dosya"]).read_bytes())[0]
    renkler = grafik.get("renkler") or [s["renk"] for s in grafik["seriler"]]
    kirmizi, yesil = (np.array(ImageColor.getrgb(r), np.uint8) for r in renkler[:2])
    sim = simule_et(rgb)
    # Renkler gerçekten görselin içinden ölçülür
    maskeler = [(rgb == r).all(axis=2) for r in (kirmizi, yesil)]
    assert all(m.sum() > 500 for m in maskeler)
    sim_kirmizi, sim_yesil = (sim[m][0] for m in maskeler)
    assert renk_farki(kirmizi, yesil) > 50
    assert renk_farki(sim_kirmizi, sim_yesil) < 10


def test_genis_gorsel_1200e_kuculuyor():
    assert sayfalara_cevir(png(Image.new("RGB", (2400, 1000))))[0].shape == (500, 1200, 3)


def test_kucuk_gorsel_aynen_kaliyor():
    assert sayfalara_cevir(png(Image.new("RGB", (300, 200))))[0].shape == (200, 300, 3)


def test_saydam_zemin_beyaz_oluyor():
    assert (sayfalara_cevir(png(Image.new("RGBA", (10, 10), (0, 0, 0, 0))))[0] == 255).all()


def test_sunucu_gorsel():
    veri = (ORNEKLER / "kampus_elektrik.png").read_bytes()
    cevap = yukle(veri)
    assert cevap.status_code == 200
    [sayfa] = cevap.json()["sayfalar"]
    assert (coz(sayfa["orijinal"]) == sayfalara_cevir(veri)[0]).all()
    assert sayfa["durum"] == "duzeltildi"
    assert not np.array_equal(coz(sayfa["orijinal"]), coz(sayfa["duzeltilmis"]))


def test_sunucu_jpg():
    tampon = io.BytesIO()
    Image.new("RGB", (50, 40), "red").save(tampon, "JPEG")
    assert yukle(tampon.getvalue(), "a.jpg").status_code == 200


def test_sunucu_pdf_iki_sayfa():
    cevap = yukle((ORNEKLER / "ders_notu.pdf").read_bytes(), "ders_notu.pdf")
    sayfalar = cevap.json()["sayfalar"]
    assert [s["no"] for s in sayfalar] == [1, 2]
    assert all(coz(s["orijinal"]).shape[1] <= 1200 for s in sayfalar)
    assert not np.array_equal(coz(sayfalar[0]["orijinal"]), coz(sayfalar[1]["orijinal"]))


@pytest.mark.parametrize("veri", [b"", b"merhaba", b"%PDF-1.7 bozuk", b"\x89PNG\r\n\x1a\nbozuk"])
def test_bozuk_dosya_cokertmiyor(veri):
    cevap = yukle(veri)
    assert cevap.status_code == 400
    assert isinstance(cevap.json()["detail"], str)


def test_ana_sayfa_aciliyor():
    assert "EşitDijital" in istemci.get("/").text
