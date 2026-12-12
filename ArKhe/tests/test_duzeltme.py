"""Aşama 2 ve 3 kontrolleri: tespit, renk geçişi uyarısı, düzeltme, doğrulama."""
import io
from itertools import combinations
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, ImageDraw

from ArKhe.duzeltme import PARLAKLIK_FARKI, duzelt, parlaklik, siyah_beyaz
from ArKhe.goruntu import sayfalara_cevir
from ArKhe.simulasyon import renk_farki
from ArKhe.tespit import KARISMA_ESIGI, en_kotu_fark, notr_mu

ORNEKLER = Path(__file__).parents[2] / "ornekler"
KIRMIZI, YESIL, MAVI, TURUNCU = (214, 39, 40), (44, 160, 44), (0, 114, 178), (230, 159, 0)
GRI = (128, 128, 128)


def ornek(ad):
    return sayfalara_cevir((ORNEKLER / ad).read_bytes())


ALTI_RENK = ((224, 44, 45), (46, 176, 86), (254, 127, 10), (250, 209, 53), (40, 93, 227), (143, 53, 218))


def cubuklar(*renkler, cizgi=GRI):
    """Her renkten bir çubuk ve bir lejant karesi; siyah yazı ve gri çizgi."""
    resim = Image.new("RGB", (800, 400), "white")
    c = ImageDraw.Draw(resim)
    c.line((0, 380, 800, 380), fill=cizgi, width=3)
    for i, r in enumerate(renkler):
        c.rectangle((20 + i * 90, 100 + i * 20, 90 + i * 90, 370), fill=r)
        c.rectangle((700, 20 + i * 25, 720, 35 + i * 25), fill=r)
        c.text((730, 20 + i * 25), f"Seri {i}", fill="black")
    return np.asarray(resim)


def yeni_renkler(once, sonra, renkler):
    """Her kaynak rengin düzeltilmiş görselde aldığı renk; her yerde aynı olmalı."""
    cikti = []
    for r in renkler:
        farkli = np.unique(sonra[(once == r).all(2)], axis=0)
        assert len(farkli) == 1, f"{r} birden çok renge gitti"
        cikti.append(farkli[0])
    return cikti


@pytest.mark.parametrize("ad", ["kampus_elektrik.png", "deney_sicaklik.png", "ulasim_pasta.png"])
def test_ornekler_duzeliyor(ad):
    once = ornek(ad)[0]
    s = duzelt(once)
    assert s["durum"] == "duzeltildi"
    k, y = yeni_renkler(once, s["gorsel"], [KIRMIZI, YESIL])
    assert en_kotu_fark(KIRMIZI, YESIL)[0] < KARISMA_ESIGI < en_kotu_fark(k, y)[0]


@pytest.mark.parametrize("renkler", [
    (KIRMIZI, YESIL),
    (KIRMIZI, YESIL, MAVI),
    (KIRMIZI, YESIL, MAVI, TURUNCU),
    (KIRMIZI, YESIL, (86, 180, 233)),
    (KIRMIZI, YESIL, (213, 94, 0)),
    (KIRMIZI, YESIL, (0, 0, 255), (128, 0, 128)),
    ((40, 93, 227), (143, 53, 218)),  # mavi-mor da karışır
])
def test_yeni_renkler_diger_renklerle_karismiyor(renkler):
    once = cubuklar(*renkler)
    s = duzelt(once)
    assert s["durum"] == "duzeltildi"
    hepsi = yeni_renkler(once, s["gorsel"], renkler) + [np.array(x, np.uint8) for x in (GRI, (255,) * 3, (0,) * 3)]
    for a, b in combinations(hepsi, 2):
        assert renk_farki(a, b) >= KARISMA_ESIGI
        assert en_kotu_fark(a, b)[0] >= KARISMA_ESIGI


@pytest.mark.parametrize("ad", ["kampus_elektrik.png", "deney_sicaklik.png", "ulasim_pasta.png"])
def test_beyaz_siyah_gri_degismiyor(ad):
    once = ornek(ad)[0]
    notr = notr_mu(once)
    assert (duzelt(once)["gorsel"][notr] == once[notr]).all()


def test_parlaklik_farki_en_az_20():
    once = ornek("kampus_elektrik.png")[0]
    s = duzelt(once)
    yeni = yeni_renkler(once, s["gorsel"], [KIRMIZI, YESIL])
    a, b = parlaklik(yeni)
    assert abs(a - b) >= 20
    assert en_kotu_fark(*yeni)[0] >= KARISMA_ESIGI
    assert s["rapor"]["parlaklik"]["yeterli"]
    assert all(k["yeterli"] for k in s["rapor"]["kontrast"])
    assert s["rapor"]["parlaklik"]["en_dusuk"]["fark"] == round(float(abs(a - b)), 1)
    # Siyah-beyaz önizlemede de aynı fark kalır ve görsel gerçekten gridir
    gri = siyah_beyaz(s["gorsel"])
    assert (np.ptp(gri, axis=2) <= 1).all()
    ga, gb = parlaklik([gri[(once == r).all(2)][0] for r in (KIRMIZI, YESIL)])
    assert abs(ga - gb) >= PARLAKLIK_FARKI


def test_parlaklik_saglanamazsa_sinirli_deniyor_ama_duzeltiliyor():
    s = duzelt(cubuklar(*ALTI_RENK, cizgi="black"))
    assert s["durum"] == "duzeltildi"
    assert not s["rapor"]["parlaklik"]["yeterli"]
    assert all(c["ayristi"] for c in s["rapor"]["ciftler"])


def test_sari_yalnizca_son_care():
    for renkler in ((KIRMIZI, YESIL), (KIRMIZI, YESIL, MAVI), ALTI_RENK):
        s = duzelt(cubuklar(*renkler, cizgi="black"))
        assert "sarı" not in {d["yeni"]["ad"] for d in s["degisimler"]}


def test_renk_gecisli_gorsel_duzeltilemez():
    once = ornek("renk_gecisli.png")[0]
    s = duzelt(once)
    assert s["durum"] == "duzeltilemez"
    assert "renk geçişi var" in s["mesaj"]
    assert (s["gorsel"] == once).all()


def test_alti_renk_birbirinden_ayriliyor():
    once = cubuklar(*ALTI_RENK, cizgi="black")
    s = duzelt(once)
    assert s["durum"] == "duzeltildi"
    for a, b in combinations(yeni_renkler(once, s["gorsel"], ALTI_RENK), 2):
        assert en_kotu_fark(a, b)[0] >= KARISMA_ESIGI


def test_karismayan_renklere_dokunulmuyor():
    renkler = (KIRMIZI, YESIL, MAVI, (90, 200, 250))
    once = cubuklar(*renkler)
    s = duzelt(once)
    assert s["durum"] == "duzeltildi"
    yeni = yeni_renkler(once, s["gorsel"], renkler)
    assert (yeni[2] == MAVI).all() and (yeni[3] == renkler[3]).all()
    assert not (yeni[0] == KIRMIZI).all() and not (yeni[1] == YESIL).all()


def test_ayrilmayan_renge_duzeltildi_denmiyor(monkeypatch):
    """Seçim başarısız olsa bile son ölçüm bunu yakalamalı: iki seri aynı renge giderse uyarı."""
    monkeypatch.setattr("ArKhe.duzeltme._hedef_sec", lambda g, degisecek, t: (0.0, {i: 0 for i in degisecek}))
    assert duzelt(cubuklar(KIRMIZI, YESIL))["durum"] == "uyari"


def test_yeni_renkler_soluk_degil_ve_adlari_farkli():
    for renkler in ((KIRMIZI, YESIL), (KIRMIZI, YESIL, MAVI), ALTI_RENK):
        s = duzelt(cubuklar(*renkler, cizgi="black"))
        assert min(k["oran"] for k in s["rapor"]["kontrast"] if k["degisti"]) >= 2
        adlar = [d["yeni"]["ad"] for d in s["degisimler"]]
        assert len(set(adlar)) == len(adlar)

def _cleartype_yazi(sayfa, xy, metin, boy):
    """Windows ekran yumuşatması gibi: her renk kanalı yatayda üçte bir piksel kayık."""
    from PIL import Image, ImageDraw, ImageFont

    h, w = boy * 2, boy * len(metin)
    buyuk = Image.new("L", (w * 3, h * 3), 255)
    ImageDraw.Draw(buyuk).text((6, 3), metin, fill=0, font=ImageFont.load_default(boy * 3))
    m = np.array(buyuk.resize((w * 3, h), Image.BOX)).astype(float)
    m = (np.roll(m, 1, 1) + m + np.roll(m, -1, 1)) / 3
    x, y = xy
    sayfa[y:y + h, x:x + w] = m.reshape(h, w, 3).astype(np.uint8)


@pytest.mark.parametrize("boy", [12, 16, 24, 40])
def test_yazilarin_renkli_kenarlarina_dokunulmuyor(boy):
    once = np.full((500, 800, 3), 255, np.uint8)
    for k, renk in enumerate((KIRMIZI, YESIL, (69, 114, 167), (113, 88, 143))):
        once[300:480, 40 + k * 150:160 + k * 150] = renk
    for k in range(3):
        _cleartype_yazi(once, (10, 5 + k * 90), "Singapore milli", boy)
    s = duzelt(once)
    assert s["durum"] == "duzeltildi"
    assert len(s["degisimler"]) == 4
    assert (s["gorsel"][:290] == once[:290]).all()


def test_yumusak_ince_cizgiler_bej_cerceve():
    """Gerçek ders notu ekran görüntüsü gibi: bej çerçeve, küçültülmüş ince kırmızı/yeşil/mavi eğriler."""
    from PIL import Image, ImageDraw

    b = Image.new("RGB", (1800, 1200), (227, 218, 203))
    c = ImageDraw.Draw(b)
    c.rectangle((200, 60, 1700, 1050), fill="white")
    for k, renk in enumerate(((205, 18, 18), (16, 110, 18), (22, 22, 205))):
        c.line([(300 + x, 150 + k * 130 + x * x / 2600) for x in range(0, 1200, 10)], fill=renk, width=5)
    c.line((1000, 250, 1200, 250), fill=(16, 110, 18), width=2)  # hiçbir pikseli dolgun olmayan ok
    once = np.array(b.resize((600, 400), Image.LANCZOS))
    s = duzelt(once)
    assert s["durum"] == "duzeltildi"
    assert {d["eski"]["ad"] for d in s["degisimler"]} == {"kırmızı", "koyu yeşil"}
    y = s["gorsel"].astype(int)  # hiçbir yerde yeşil veya kırmızı kalıntı yok
    assert ((y[..., 1] - y[..., 0] > 40) & (abs(y[..., 0] - y[..., 2]) < 15)).sum() == 0
    assert ((y[..., 0] - y[..., 1] > 60) & (abs(y[..., 1] - y[..., 2]) < 20)).sum() == 0
    cerceve = np.s_[:15, :]
    assert (s["gorsel"][cerceve] == once[cerceve]).all()


def test_soluk_zemin_gecisi_ve_hafif_doku_duzeltmeyi_engellemiyor():
    duz = cubuklar(KIRMIZI, YESIL).astype(float)
    zemin = (duz == 255).all(2)
    duz[zemin] -= np.linspace(0, 22, duz.shape[1])[np.nonzero(zemin)[1], None]
    doku = 3 * np.sin(np.arange(duz.shape[0]) / 12)[:, None, None]
    once = np.clip(duz + doku, 0, 255).astype(np.uint8)
    s = duzelt(once)
    assert s["durum"] == "duzeltildi"
    assert len(s["degisimler"]) == 2


def test_sorunsuz_gorsele_dokunulmuyor():
    once = cubuklar(MAVI, TURUNCU)
    s = duzelt(once)
    assert s["durum"] == "sorun_yok"
    assert (s["gorsel"] == once).all()


@pytest.mark.parametrize("kalite", [30, 40, 50, 60, 75, 90])
def test_jpg_de_duzeliyor(kalite):
    tampon = io.BytesIO()
    Image.fromarray(ornek("kampus_elektrik.png")[0]).save(tampon, "JPEG", quality=kalite)
    s = duzelt(sayfalara_cevir(tampon.getvalue())[0])
    assert s["durum"] == "duzeltildi"
    assert len(s["degisimler"]) == 2
    assert len(s["rapor"]["kontrast"]) == 2  # sahte üçüncü renk yok


def test_bir_piksellik_cizgi_tamamen_degisiyor():
    buyuk = Image.new("RGB", (3200, 1600), "white")
    c = ImageDraw.Draw(buyuk)
    c.line((100, 100, 3000, 900), fill="red", width=5)
    c.line((100, 1500, 3000, 700), fill="green", width=5)
    c.line((100, 1200, 3000, 1200), fill="red", width=6)
    c.line((100, 300, 3000, 300), fill="green", width=6)
    once = np.asarray(buyuk.resize((800, 400), Image.Resampling.BOX))
    s = duzelt(once)
    assert s["durum"] == "duzeltildi"
    fark = np.abs(s["gorsel"].astype(int) - once).max(2)
    belirgin = np.ptp(once.astype(int), axis=2) > 90
    assert (fark[belirgin] > 15).mean() > 0.97


def test_kalin_cubuklarin_yanindaki_ince_cizgiler_de_bulunuyor():
    resim = Image.fromarray(cubuklar(MAVI, TURUNCU))
    c = ImageDraw.Draw(resim)
    c.line((10, 40, 600, 40), fill=KIRMIZI, width=1)
    c.line((10, 60, 600, 60), fill=YESIL, width=1)
    once = np.asarray(resim)
    s = duzelt(once)
    assert s["durum"] == "duzeltildi"
    k, y = yeni_renkler(once, s["gorsel"], [KIRMIZI, YESIL])
    assert en_kotu_fark(k, y)[0] >= KARISMA_ESIGI


def test_pdf_sayfalarinda_ayni_renk_ayni_hedefe_gidiyor():
    tercih = []
    sonuclar = [duzelt(s, tercih) for s in ornek("ders_notu.pdf")]
    esler = [{d["eski"]["ad"]: d["yeni"]["hex"] for d in s["degisimler"]} for s in sonuclar]
    assert esler[0] == esler[1] and len(esler[0]) == 2


def test_cok_renkli_gorselde_cokmuyor():
    renkler = [tuple(int(x) for x in r) for r in np.random.default_rng(1).integers(0, 255, (7, 3))]
    assert duzelt(cubuklar(*renkler))["durum"] in {"duzeltildi", "uyari", "duzeltilemez", "sorun_yok"}


def test_bos_sayfa_ve_kucuk_gorsel():
    for boyut in ((1, 1, 3), (200, 300, 3)):
        assert duzelt(np.full(boyut, 255, np.uint8))["durum"] == "sorun_yok"


def test_ton_notu():
    from ArKhe.duzeltme import ADLAR, _ton_notu

    mavi = ADLAR.index("mavi")  # L* 46
    assert _ton_notu((40, 93, 227), mavi) == "tonu değişti"
    assert _ton_notu((130, 170, 240), mavi) == "tonu değişti, daha koyu"
    assert _ton_notu((0, 0, 150), mavi) == "tonu değişti, daha açık"
    assert _ton_notu(KIRMIZI, mavi) == ""
