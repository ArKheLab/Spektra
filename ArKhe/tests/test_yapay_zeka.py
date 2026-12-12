"""Yapay zekâ bölümü. Hiçbir test internete çıkmaz: Gemini cevabı taklit edilir."""
import json
from pathlib import Path

import httpx
import numpy as np
import pytest
from fastapi.testclient import TestClient

from ArKhe import yapay_zeka
from ArKhe.sunucu import app

ORNEK = Path(__file__).parents[2] / "ornekler" / "kampus_elektrik.png"
RGB = np.full((20, 30, 3), 200, np.uint8)
RENKLER = [{"ad": "kırmızı", "hex": "#d62728"}, {"ad": "yeşil", "hex": "#2ca02c"}]
YORUM = {
    "grafik_mi": True, "grafik_sayisi": 1, "baslik": "Elektrik", "aciklama": "Tüketim düşüyor.", "aciklama_kontrol_gerekli": False,
    "ogeler": [{"yer": "Solda", "ne": "Ocak ayının çubukları", "renk_no": 0, "kontrol_gerekli": False}],
    "seriler": [{"ad": "Derslikler", "renk_no": 0, "kontrol_gerekli": False},
                {"ad": "Laboratuvarlar", "renk_no": 1, "kontrol_gerekli": False}],
    "degerler": [{"seri": "Derslikler", "kategori": "Ocak", "deger": "420", "kaynak": "yazili", "kontrol_gerekli": False}],
}


class SahteGemini:
    def __init__(self):
        self.kod, self.metin, self.hata, self.istekler = 200, json.dumps(YORUM), None, []

    def post(self, url, **k):
        self.istekler.append(url)
        self.istem = k["json"]["contents"][0]["parts"][1]["text"]
        if self.hata:
            raise self.hata
        return httpx.Response(self.kod, json={"candidates": [{"content": {"parts": [{"text": self.metin}]}}]})


@pytest.fixture(autouse=True)
def gemini(tmp_path, monkeypatch):
    sahte = SahteGemini()
    monkeypatch.setattr(yapay_zeka, "ONBELLEK", tmp_path / "onbellek")
    monkeypatch.setenv("GEMINI_API_KEY", "gizli-anahtar")
    monkeypatch.setattr(yapay_zeka.httpx, "post", sahte.post)
    return sahte


def test_cevap_ve_onbellek(gemini):
    ilk = yapay_zeka.yorumla(RGB, RENKLER)
    assert ilk["durum"] == "hazir" and not ilk["onbellekten"] and ilk["seriler"] == YORUM["seriler"]
    assert yapay_zeka.yorumla(RGB, RENKLER)["onbellekten"] and len(gemini.istekler) == 1
    yapay_zeka.yorumla(RGB + 1, RENKLER)  # başka görsel yeniden sorulur
    assert len(gemini.istekler) == 2


@pytest.mark.parametrize("kod", [400, 403, 429, 500])
def test_sunucu_hatasi_cokertmiyor(gemini, kod):
    gemini.kod = kod
    s = yapay_zeka.yorumla(RGB, RENKLER)
    assert s["durum"] == "kullanilamiyor" and "gizli" not in str(s)
    gemini.kod = 200  # hata önbelleğe yazılmamış olmalı
    assert yapay_zeka.yorumla(RGB, RENKLER)["durum"] == "hazir"


def test_baglanti_yoksa_cokmuyor(gemini):
    gemini.hata = httpx.ConnectError("yok")
    assert yapay_zeka.yorumla(RGB, RENKLER)["durum"] == "kullanilamiyor"


def test_anahtar_yoksa_cokmuyor(gemini, monkeypatch, tmp_path):
    monkeypatch.delenv("GEMINI_API_KEY")
    monkeypatch.setattr(yapay_zeka, "ENV", tmp_path / "yok")
    assert yapay_zeka.yorumla(RGB, RENKLER)["durum"] == "kullanilamiyor"
    assert not gemini.istekler


@pytest.mark.parametrize("metin", ["", "merhaba", "{}", "[1]"])
def test_bozuk_cevap_cokertmiyor(gemini, metin):
    gemini.metin = metin
    assert yapay_zeka.yorumla(RGB, RENKLER)["durum"] == "kullanilamiyor"


def test_olmayan_renk_kontrol_ister(gemini):
    seriler = [{"ad": a, "renk_no": n, "kontrol_gerekli": False} for a, n in (("A", 7), ("B", 1), ("C", 1))]
    gemini.metin = json.dumps({**YORUM, "seriler": seriler})
    s = yapay_zeka.yorumla(RGB, RENKLER)["seriler"]
    assert [x["renk_no"] for x in s] == [-1, 1, 1] and [x["kontrol_gerekli"] for x in s] == [True, False, False]


def test_sunucudan_aciklama(gemini):
    istemci = TestClient(app)
    dosya = {"dosya": ("a.png", ORNEK.read_bytes())}
    [sayfa] = istemci.post("/api/yukle", files=dosya).json()["sayfalar"]
    assert not gemini.istekler  # yükleme tek başına dışarıya hiçbir şey göndermez
    assert len(sayfa["renkler"]) == 2 and all(r["yeni"] for r in sayfa["renkler"])
    c = istemci.post("/api/acikla", files=dosya, data={"renkler": json.dumps(sayfa["renkler"])})
    assert c.status_code == 200 and c.json()["durum"] == "hazir"
    assert istemci.post("/api/acikla", files=dosya, data={"renkler": "bozuk"}).status_code == 400


def test_kategori_seriyle_ayniysa_bosaltilir(gemini):
    deger = {"seri": "Mor", "kategori": "Mor", "deger": "45", "kaynak": "yazili", "kontrol_gerekli": False}
    gemini.metin = json.dumps({**YORUM, "degerler": [deger]})
    assert yapay_zeka.yorumla(RGB, RENKLER)["degerler"] == [{**deger, "kategori": ""}]


def test_gri_seri_renk_listesinde():
    from ArKhe.duzeltme import duzelt

    sayfa = np.full((200, 400, 3), 255, np.uint8)
    for k, renk in enumerate(((214, 39, 40), (44, 160, 44), (204, 204, 204))):
        sayfa[40:180, 20 + k * 120:120 + k * 120] = renk
    renkler = duzelt(sayfa)["renkler"]
    assert {r["ad"]: bool(r["yeni"]) for r in renkler} == {"kırmızı": True, "yeşil": True, "gri": False}


def test_cok_grafikte_deger_gosterilmez(gemini):
    gemini.metin = json.dumps({**YORUM, "grafik_sayisi": 10})
    s = yapay_zeka.yorumla(RGB, RENKLER)
    assert s["durum"] == "hazir" and s["seriler"] == [] and s["degerler"] == []


def test_ad_tekrari_deger_sayilmaz(gemini):
    deger = {"seri": "AS1", "kategori": "P1", "deger": "P1", "kontrol_gerekli": True}
    gemini.metin = json.dumps({**YORUM, "degerler": [deger]})
    assert yapay_zeka.yorumla(RGB, RENKLER)["degerler"] == []


def test_grafik_olmayan_gorsel_de_anlatilir(gemini):
    ogeler = [{"yer": "Sol üstte", "ne": "Ham elma", "renk_no": 5, "kontrol_gerekli": False},
              {"yer": "Altta", "ne": " ", "renk_no": 0, "kontrol_gerekli": False}]
    gemini.metin = json.dumps({**YORUM, "grafik_mi": False, "grafik_sayisi": 0, "seriler": [], "degerler": [], "ogeler": ogeler})
    s = yapay_zeka.yorumla(RGB, [])  # düzeltilemeyen görselde ölçülen renk listesi boştur
    assert s["durum"] == "hazir" and s["aciklama"]
    assert s["ogeler"] == [{**ogeler[0], "renk_no": -1}]


def test_cok_grafikte_yerler_kalir(gemini):
    gemini.metin = json.dumps({**YORUM, "grafik_sayisi": 3})
    assert yapay_zeka.yorumla(RGB, RENKLER)["ogeler"] == YORUM["ogeler"]


def test_istemde_ekrandaki_renkler_yazar(gemini):
    yapay_zeka.yorumla(RGB, [{"ad": "kiremit", "hex": "#d55e00"}])
    assert "0: kiremit #d55e00" in gemini.istem


def test_sayfa_duzeltilmis_gorseli_gonderir():
    html = TestClient(app).get("/eski").text
    assert "fetch(s.duzeltilmis)" in html and "fetch(s.orijinal)" not in html


@pytest.mark.parametrize("kaynak, gemini_isareti, beklenen", [
    ({"kaynak": "yazili"}, False, False), ({"kaynak": "yazili"}, True, True),
    ({"kaynak": "eksenden"}, False, True), ({"kaynak": ""}, False, True), ({}, False, True),
    ({"kaynak": None}, False, True), ({"kaynak": "tahmin"}, False, True), ({"kaynak": "Yazili "}, False, True),
    ({"kaynak": 5}, False, True),
])
def test_yalnizca_yazili_deger_isaretsiz_kalir(gemini, kaynak, gemini_isareti, beklenen):
    deger = {"seri": "A", "kategori": "1", "deger": "2", "kontrol_gerekli": gemini_isareti, **kaynak}
    gemini.metin = json.dumps({**YORUM, "degerler": [deger]})
    for _ in range(2):  # ikincisi önbellekten gelir, işaret orada da kalır
        s = yapay_zeka.yorumla(RGB, RENKLER)
        assert s["durum"] == "hazir" and [d["kontrol_gerekli"] for d in s["degerler"]] == [beklenen]
    assert s["onbellekten"]
