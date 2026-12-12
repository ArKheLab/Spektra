"""TASK-008: ikinci turun tekrarlanabilir hata denemeleri."""
import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

from ArKhe.duzeltme import kontrast
from ArKhe.sunucu import app
from test_codex import coz, fark, kodla, yukle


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
