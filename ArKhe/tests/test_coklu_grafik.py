"""Bir sayfada birden çok grafik. Hiçbir test internete çıkmaz: Gemini cevabı taklit edilir."""
import json
from pathlib import Path

import pytest

from ArKhe import yapay_zeka
from ArKhe.tests.test_yapay_zeka import RENKLER, RGB, YORUM, SahteGemini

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
