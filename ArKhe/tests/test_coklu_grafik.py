"""Bir sayfada birden çok grafik. Hiçbir test internete çıkmaz: Gemini cevabı taklit edilir."""
import base64
import hashlib
import io
import json

import httpx
import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from ArKhe import yapay_zeka
from ArKhe.sunucu import app
from ArKhe.tests.test_yapay_zeka import RENKLER, RGB, YORUM


class SahteGemini:
    """Gönderilen görselleri ve istemi saklar."""

    def __init__(self):
        self.kod, self.metin, self.istekler = 200, json.dumps(YORUM), []

    def post(self, url, **k):
        *gorseller, istem = k["json"]["contents"][0]["parts"]
        coz = [np.array(Image.open(io.BytesIO(base64.b64decode(g["inline_data"]["data"])))) for g in gorseller]
        self.istekler.append((coz, istem["text"]))
        return httpx.Response(self.kod, json={"candidates": [{"content": {"parts": [{"text": self.metin}]}}]})


SOL, SAG = [100, 50, 900, 480], [100, 520, 900, 950]  # [ymin, xmin, ymax, xmax]


@pytest.fixture(autouse=True)
def gemini(tmp_path, monkeypatch):
    sahte = SahteGemini()
    monkeypatch.setattr(yapay_zeka, "ONBELLEK", tmp_path / "onbellek")
    monkeypatch.setenv("GEMINI_API_KEY", "gizli-anahtar")
    monkeypatch.setattr(yapay_zeka.httpx, "post", sahte.post)
    return sahte


def sayfa_cevabi(*kutular, **ek):
    grafikler = [{"baslik": f"G{i}", "kutu": k} for i, k in enumerate(kutular)]
    return json.dumps({**YORUM, "grafik_sayisi": 2, "grafikler": grafikler, **ek})


def basliklar(cevap):
    return [g["baslik"] for g in cevap["grafikler"]]


def test_gecerli_kutular_payli_doner_ve_buyumez(gemini):
    gemini.metin = sayfa_cevabi(SOL, SAG)
    ilk = yapay_zeka.yorumla(RGB, RENKLER)
    assert [g["kutu"] for g in ilk["grafikler"]] == [[0.04, 0.09, 0.49, 0.91], [0.51, 0.09, 0.96, 0.91]]
    assert ilk["seriler"] == [] and ilk["degerler"] == []
    for _ in range(2):
        tekrar = yapay_zeka.yorumla(RGB, RENKLER)
        assert tekrar["onbellekten"] and tekrar["grafikler"] == ilk["grafikler"]
    assert len(gemini.istekler) == 1


@pytest.mark.parametrize("bozuk", [
    None, "kutu", [], [1, 2, 3], [100, 50, 900, "480"], [100, 50, 900, None], [100, 50, 900, True],
    [900, 480, 100, 50], [100, 480, 900, 50], [100, 50, 130, 480], [100, 50, 900, 60], [1200, 50, 1400, 480],
    [100, 50, 900, float("nan")], [100, 50, float("inf"), 480], [110, 55, 890, 470],
])
def test_bozuk_kutu_yalnizca_kendisi_atilir(gemini, bozuk):
    gemini.metin = sayfa_cevabi(SOL, bozuk, SAG)
    s = yapay_zeka.yorumla(RGB, RENKLER)
    assert s["durum"] == "hazir" and basliklar(s) == ["G0", "G2"]


def test_sinir_disi_kutu_kirpilir(gemini):
    gemini.metin = sayfa_cevabi([-50, -20, 500, 1300])
    assert yapay_zeka.yorumla(RGB, RENKLER)["grafikler"][0]["kutu"] == [0, 0, 1, 0.51]


@pytest.mark.parametrize("liste", [None, "yok", 5, {}, [None, 3, "x"], []])
def test_bozuk_liste_cevabi_bozmaz_ve_yeniden_sorulmaz(gemini, liste):
    gemini.metin = sayfa_cevabi(grafikler=liste)
    ilk = yapay_zeka.yorumla(RGB, RENKLER)
    assert ilk["durum"] == "hazir" and ilk["grafikler"] == [] and ilk["grafik_sayisi"] == 2
    assert yapay_zeka.yorumla(RGB, RENKLER)["onbellekten"] and len(gemini.istekler) == 1


def test_en_fazla_sekiz_grafik(gemini):
    gemini.metin = sayfa_cevabi(*([s * 200, u * 250, s * 200 + 180, u * 250 + 230] for s in range(4) for u in range(4)))
    assert basliklar(yapay_zeka.yorumla(RGB, RENKLER)) == [f"G{i}" for i in range(8)]


def test_tek_grafikte_kutu_listesi_bos(gemini):
    gemini.metin = sayfa_cevabi(SOL, grafik_sayisi=1)
    s = yapay_zeka.yorumla(RGB, RENKLER)
    assert s["grafikler"] == [] and s["degerler"]


@pytest.mark.parametrize("sayi, yeniden_sorulur", [(0, False), (1, False), (3, True)])
def test_eski_onbellek(gemini, sayi, yeniden_sorulur):
    yapay_zeka.yorumla(RGB, RENKLER)
    [dosya] = yapay_zeka.ONBELLEK.iterdir()
    eski = {**YORUM, "grafik_sayisi": sayi}  # "grafikler" alanı eklenmeden önce yazılan kayıt
    dosya.write_text(json.dumps(eski), encoding="utf-8")
    gemini.metin = sayfa_cevabi(SOL, SAG)
    s = yapay_zeka.yorumla(RGB, RENKLER)
    assert s["onbellekten"] is not yeniden_sorulur and len(gemini.istekler) == 1 + yeniden_sorulur
    assert yapay_zeka.yorumla(RGB, RENKLER)["onbellekten"]


# --- Tek grafiği okuma ("kutu") ---

SAYFA = np.full((200, 400, 3), 255, np.uint8)  # solda kırmızı, sağda mavi alan
SAYFA[:, :200], SAYFA[:, 200:] = (200, 0, 0), (0, 0, 200)
SOLU, SAGI = [0, 0, 0.5, 1], [0.5, 0, 1, 1]


def test_once_kesit_sonra_sayfa_gider(gemini):
    yapay_zeka.yorumla(SAYFA, RENKLER, SAGI)
    [(gorseller, istem)] = gemini.istekler
    kesit, sayfa = gorseller
    assert np.array_equal(sayfa, SAYFA)
    assert kesit.shape == (800, 800, 3) and (kesit == (0, 0, 200)).all()  # yalnızca sağ taraf, oranı bozulmadan büyük
    assert "Yalnızca birinci görseldeki grafiği oku. İkinci görseli yalnızca ortak lejantı" in istem
    assert "0: kırmızı #d62728\n1: yeşil #2ca02c" in istem


def test_kutularin_onbellegi_karismaz(gemini):
    for baslik, kutu in (("sayfa", None), ("sol", SOLU), ("sağ", SAGI)):
        gemini.metin = json.dumps({**YORUM, "baslik": baslik})
        assert not yapay_zeka.yorumla(SAYFA, RENKLER, kutu)["onbellekten"]
    for baslik, kutu in (("sayfa", None), ("sol", SOLU), ("sağ", SAGI)):
        s = yapay_zeka.yorumla(SAYFA, RENKLER, kutu)
        assert s["onbellekten"] and s["baslik"] == baslik
    yapay_zeka.yorumla(255 - SAYFA, RENKLER, SOLU)  # aynı kutu, başka sayfa
    assert len(gemini.istekler) == 4


def test_kutu_istemi_degisince_yeniden_sorulur(gemini, monkeypatch):
    yapay_zeka.yorumla(SAYFA, RENKLER, SOLU)
    monkeypatch.setattr(yapay_zeka, "KUTU_ISTEMI", "başka")
    assert not yapay_zeka.yorumla(SAYFA, RENKLER, SOLU)["onbellekten"]


def test_kutusuz_anahtar_degismedi():
    """Hazır demo açıklamaları bu anahtarla kayıtlı; formül değişirse hepsi boşa gider."""
    liste = "0: kırmızı #d62728\n1: yeşil #2ca02c"
    yapay_zeka.yorumla(RGB, RENKLER)
    beklenen = hashlib.sha256(f"10|(20, 30, 3)|{liste}|".encode() + RGB.tobytes()).hexdigest()
    assert [d.stem for d in yapay_zeka.ONBELLEK.iterdir()] == [beklenen]


def test_kesitte_eksenden_okunan_isaretlenir(gemini):
    deger = {"seri": "A", "kategori": "1", "deger": "2", "kaynak": "eksenden", "kontrol_gerekli": False}
    gemini.metin = json.dumps({**YORUM, "degerler": [deger]})
    for _ in range(2):
        assert yapay_zeka.yorumla(SAYFA, RENKLER, SOLU)["degerler"][0]["kontrol_gerekli"]


def test_kesitte_cok_grafik_varsa_deger_yok(gemini):
    gemini.metin = sayfa_cevabi(SOL, SAG)
    for _ in range(2):
        s = yapay_zeka.yorumla(SAYFA, RENKLER, SOLU)
        assert s["grafik_sayisi"] == 2 and s["degerler"] == s["seriler"] == s["grafikler"] == []
    assert len(gemini.istekler) == 1


def istek(**veri):
    tampon = io.BytesIO()
    Image.fromarray(SAYFA).save(tampon, "PNG")
    return TestClient(app).post("/api/acikla", files={"dosya": ("a.png", tampon.getvalue())}, data={"renkler": json.dumps(RENKLER), **veri})


@pytest.mark.parametrize("kutu", [
    "bozuk", "5", "null", "{}", "[]", "[0,0,1]", "[0,0,1,1,1]", '["0",0,1,1]', "[0,0,true,1]", "[0,0,1,1.2]", "[-0.1,0,1,1]",
    "[0.6,0,0.2,1]", "[0,0.6,1,0.2]", "[0,0,0.01,1]", "[0,0,NaN,1]", "[0,0,Infinity,1]", "[0,0,1" + "0" * 400 + ",1]",
])
def test_gecersiz_kutu_turkce_400(gemini, kutu):
    c = istek(kutu=kutu)
    assert c.status_code == 400 and "Seçilen alan geçersiz" in c.json()["detail"] and not gemini.istekler


def test_sunucudan_kutulu_ve_kutusuz(gemini):
    assert istek().json()["durum"] == "hazir" and len(gemini.istekler[0][0]) == 1
    assert istek(kutu=json.dumps(SAGI)).json()["durum"] == "hazir" and len(gemini.istekler[1][0]) == 2


def test_kesitte_429_onbellege_yazilmaz(gemini):
    gemini.kod = 429
    s = istek(kutu=json.dumps(SAGI)).json()
    assert s["durum"] == "kullanilamiyor" and "Kullanım sınırı" in s["neden"]
    gemini.kod = 200
    assert istek(kutu=json.dumps(SAGI)).json()["durum"] == "hazir"
