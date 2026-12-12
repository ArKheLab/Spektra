"""TASK-008: ikinci turun tekrarlanabilir hata denemeleri."""
import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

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
