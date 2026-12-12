"""Karışan renkleri, görseldeki diğer renklerle karışmayan Okabe-Ito renklerine çevirir."""
import colorsys
from itertools import combinations, permutations

import numpy as np
from scipy.ndimage import maximum_filter
from skimage.color import lab2rgb, rgb2lab

from .simulasyon import renk_farki
from .tespit import (
    EN_FAZLA_RENK, KARISMA_ESIGI, Grup, en_kotu_fark, gecis_var_mi, karisan_ciftler, notr_mu, renk_gruplari,
)

OKABE_ITO = {
    "turuncu": (230, 159, 0),
    "açık mavi": (86, 180, 233),
    "mavimsi yeşil": (0, 158, 115),
    "mavi": (0, 114, 178),
    "kiremit": (213, 94, 0),
    "pembe": (204, 121, 167),
    "sarı": (240, 228, 66),  # beyaz zeminde soluk kalır, yalnızca başka çare yoksa kullanılır
}
ADLAR = list(OKABE_ITO)
PALET = np.array([OKABE_ITO[a] for a in ADLAR], np.uint8)
EN_FAZLA_DOKUNULMAYAN = 0.03  # renkli piksellerin bundan fazlası düzeltilemediyse uyarı verilir
YETERLI_FARK = 40  # en yakın iki renk bu kadar ayrıysa orijinale yakın renkler tercih edilir
PARLAKLIK_FARKI = 20  # seriler arasında istenen en az parlaklık farkı (CIELAB L*)
YETERLI_KONTRAST = 3  # beyaz zeminde grafik öğeleri için WCAG 2.1 alt sınırı


def renk_adi(rgb) -> str:
    h, s, v = colorsys.rgb_to_hsv(*(int(x) / 255 for x in rgb))
    if notr_mu(rgb):
        return "siyah" if v < 0.2 else "beyaz" if v > 0.95 else "gri"
    h *= 360
    if h < 15 or h >= 345:
        ad = "kırmızı" if s > 0.45 else "pembe"
    else:
        ad = next(a for sinir, a in (
            (45, "turuncu" if v > 0.65 else "kahverengi"), (70, "sarı" if v > 0.65 else "zeytin yeşili"),
            (165, "yeşil"), (200, "turkuaz"), (255, "mavi"), (290, "mor"), (345, "pembe")) if h < sinir)
    return ("koyu " if v < 0.45 else "") + ad


def _hex(rgb) -> str:
    return "#%02x%02x%02x" % tuple(int(x) for x in rgb)


def _fark_tablosu(a, b):
    """a ile b renkleri arasında normal, kırmızı körü ve yeşil körü gözüyle en küçük fark."""
    x, y = np.repeat(a, len(b), 0), np.tile(b, (len(a), 1))
    return np.minimum(renk_farki(x[None], y[None])[0], en_kotu_fark(x, y)).reshape(len(a), len(b))


def parlaklik(renkler) -> np.ndarray:
    """Renklerin CIELAB L* parlaklığı (0 siyah, 100 beyaz)."""
    return rgb2lab(np.asarray(renkler, np.uint8).reshape(1, -1, 3))[0, :, 0]


def beyazla_kontrast(rgb) -> float:
    """WCAG kontrast oranı: 1 (görünmez) ile 21 (siyah) arası."""
    c = np.asarray(rgb, float) / 255
    dogrusal = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return float(1.05 / (dogrusal @ [0.2126, 0.7152, 0.0722] + 0.05))


def siyah_beyaz(rgb: np.ndarray) -> np.ndarray:
    """Görselin yalnızca parlaklığını (L*) bırakan gri tonlu hali."""
    lab = rgb2lab(rgb)
    lab[..., 1:] = 0
    return np.round(lab2rgb(lab) * 255).astype(np.uint8)


def _hedef_sec(gruplar, degisecek, tercih):
    """degisecek gruplara farklı palet renkleri atar. (en küçük fark, {grup: palet no}) döndürür."""
    eski = np.array([gruplar[i].renk for i in degisecek])
    kalan = [g.renk for i, g in enumerate(gruplar) if i not in degisecek]
    ic = _fark_tablosu(PALET, PALET)
    dis = _fark_tablosu(PALET, np.array(kalan)).min(1) if kalan else np.full(len(PALET), 100.0)
    benzerlik = renk_farki(np.repeat(eski, len(PALET), 0)[None], np.tile(PALET, (len(eski), 1))[None])
    benzerlik = benzerlik.reshape(len(eski), len(PALET))
    L = parlaklik(PALET)
    sabit_L = [x for g in gruplar if not g.notr and not any(g is gruplar[i] for i in degisecek)
               for x in parlaklik(g.renk)]
    en_iyi = (-1.0, None)
    for renk_sayisi in (len(PALET) - 1, len(PALET)):  # önce sarısız dene
        puan_iyi = None
        for p in permutations(range(renk_sayisi), len(degisecek)):
            fark = min([dis[k] for k in p] + [ic[a, b] for a, b in combinations(p, 2)])
            parlak = min(
                [abs(L[a] - L[b]) for a, b in combinations(p, 2)] + [abs(L[k] - x) for k in p for x in sabit_L],
                default=100,
            )
            # Önce ayırt edilebilirlik (ΔE eşiği), sonra parlaklık farkı, sonra daha büyük ΔE,
            # belgedeki önceki seçimle aynılık ve orijinale yakınlık
            ayni = sum(
                any(h == k and renk_farki(e, r) < 3 for r, h in tercih) for e, k in zip(eski, p)
            ) if tercih else 0
            puan = (fark >= KARISMA_ESIGI, parlak >= PARLAKLIK_FARKI, min(fark, YETERLI_FARK), ayni, -sum(benzerlik[i, k] for i, k in enumerate(p)))
            if puan_iyi is None or puan > puan_iyi:
                puan_iyi, tur_iyi = puan, (float(fark), dict(zip(degisecek, p)))
        if puan_iyi is not None and tur_iyi[0] > en_iyi[0]:
            en_iyi = tur_iyi
        if en_iyi[0] >= KARISMA_ESIGI:
            break
    return en_iyi


def _boya(rgb, gruplar, hedefler):
    """Her pikseli en iyi açıklayan iki ana rengin karışımına ayırıp o oranda yeni renge taşır.

    (yeni görsel, açıklanamadığı için dokunulmayan renkli piksellerin maskesi) döndürür.
    """
    merkez = [g.renk.astype(np.float32) for g in gruplar]
    kayma = [
        PALET[hedefler[i]].astype(np.float32) - merkez[i] if i in hedefler else np.zeros(3, np.float32)
        for i in range(len(gruplar))
    ]
    for sabit in (255, 0):  # beyaz ve siyah her zaman olası komşu
        merkez.append(np.full(3, sabit, np.float32))
        kayma.append(np.zeros(3, np.float32))

    a = rgb.astype(np.int16)
    yakin = np.stack([np.abs(a - np.round(m).astype(np.int16)).max(2) <= 12 for m in merkez])
    renkli = ~notr_mu(rgb)
    sonuc = rgb.copy()

    # Ana rengin kendisi: doğrudan yeni renge taşınır
    bos = renkli.copy()
    for i in range(len(gruplar)):
        maske = yakin[i] & bos
        bos &= ~maske
        if i in hedefler:
            sonuc[maske] = np.clip(np.round(a[maske] + kayma[i]), 0, 255).astype(np.uint8)

    # Kenarlar: iki ana rengin karışımı. 2 piksel çevrede bulunan renkler önceliklidir.
    ys, xs = np.nonzero(bos)
    if not len(ys):
        return sonuc, bos  # bütün renkli pikseller ana renklerden biri
    cevre = np.stack([maximum_filter(y, 5)[ys, xs] for y in yakin])
    cevre[-2:] = True
    p = a[ys, xs].astype(np.float32)
    en_az = np.full(len(p), np.inf, np.float32)
    ek = np.zeros_like(p)
    for i, j in combinations(range(len(merkez)), 2):
        d = merkez[i] - merkez[j]
        boy = float(d @ d)
        if boy < 1:
            continue
        t = np.clip((p - merkez[j]) @ d / boy, 0, 1)[:, None]
        kalan = np.linalg.norm(p - (merkez[j] + t * d), axis=1)
        kalan = np.where(cevre[i] & cevre[j], kalan, kalan + 35)
        sec = kalan < en_az
        en_az[sec] = kalan[sec]
        ek[sec] = (t * kayma[i] + (1 - t) * kayma[j])[sec]
    aciklanamayan = en_az > 60  # hiçbir karışıma uymayan piksele dokunulmaz
    ek[aciklanamayan] = 0
    sonuc[ys, xs] = np.clip(np.round(p + ek), 0, 255).astype(np.uint8)
    bos[ys, xs] = aciklanamayan
    return sonuc, bos


def _olculen_renkler(orijinal, duzeltilmis, gruplar):
    """Her grubun düzeltilmiş görselde gerçekten aldığı renk (ortanca)."""
    renkler = []
    for g in gruplar:
        maske = np.abs(orijinal.astype(np.int16) - g.renk.astype(np.int16)).max(2) <= 12
        renkler.append(np.median(duzeltilmis[maske], axis=0).astype(np.uint8) if maske.any() else g.renk)
    return renkler


def _rapor(gruplar, renkler, hedefler, ciftler) -> dict:
    """Düzeltilmiş görselden ölçülen renklerle erişilebilirlik raporu."""
    adlar = [ADLAR[hedefler[i]] if i in hedefler else renk_adi(r) for i, r in enumerate(renkler)]
    kisa = [{"ad": a, "hex": _hex(r)} for a, r in zip(adlar, renkler)]
    L = parlaklik(renkler)
    seriler = [i for i, g in enumerate(gruplar) if not g.notr]
    farklar = sorted(
        (float(abs(L[i] - L[j])), i, j) for i, j in combinations(seriler, 2) if i in hedefler or j in hedefler
    )
    return {
        "esik": KARISMA_ESIGI,
        "ciftler": [{**c, "ayristi": c["sonra"] >= KARISMA_ESIGI} for c in ciftler],
        "parlaklik": {
            "esik": PARLAKLIK_FARKI,
            "cift_sayisi": len(farklar),
            "yeterli_sayisi": sum(f >= PARLAKLIK_FARKI for f, _, _ in farklar),
            "en_dusuk": {"a": kisa[farklar[0][1]], "b": kisa[farklar[0][2]], "fark": round(farklar[0][0], 1)}
            if farklar else None,
            "yeterli": all(f >= PARLAKLIK_FARKI for f, _, _ in farklar),
        },
        "kontrast_esik": YETERLI_KONTRAST,
        "kontrast": [
            {**kisa[i], "oran": round(beyazla_kontrast(renkler[i]), 1),
             "yeterli": beyazla_kontrast(renkler[i]) >= YETERLI_KONTRAST} for i in seriler
        ],
    }


def duzelt(rgb: np.ndarray, tercih: list | None = None) -> dict:
    """Görseli inceler ve gerekiyorsa düzeltir.

    tercih: aynı belgedeki önceki seçimler [(kaynak renk, palet no)]; yeni seçimler sonuna eklenir.
    """
    sonuc = {"gorsel": rgb, "ciftler": [], "degisimler": [], "rapor": None}

    def bitir(durum, mesaj):
        return {**sonuc, "durum": durum, "mesaj": mesaj}

    if gecis_var_mi(rgb):
        return bitir("duzeltilemez", "Bu görselde renk geçişi var, güvenle düzeltemiyoruz. Orijinali değiştirmedik.")
    gruplar: list[Grup] = renk_gruplari(rgb)
    renkli_sayi = int((~notr_mu(rgb)).sum())
    _, bilinmeyen = _boya(rgb, gruplar, {})
    if bilinmeyen.any():  # geniş alanlardan sonra ince çizgiler aranır
        gruplar += renk_gruplari(rgb, bilinmeyen, gruplar)
        _, bilinmeyen = _boya(rgb, gruplar, {})
    if sum(not g.notr for g in gruplar) > EN_FAZLA_RENK:
        return bitir("duzeltilemez", "Bu görselde çok fazla renk var, güvenle düzeltemiyoruz. Orijinali değiştirmedik.")
    ciftler = karisan_ciftler(gruplar)
    if not ciftler and bilinmeyen.sum() > EN_FAZLA_DOKUNULMAYAN * renkli_sayi:
        return bitir("uyari", "Görseldeki bazı renkleri tanıyamadık, karışan renk olabilir. Dikkatli okuyun.")
    if not ciftler:
        return bitir("sorun_yok", "Karışan renk bulunamadı, değişiklik gerekmedi.")

    degisecek = sorted({i for c in ciftler for i in c if not gruplar[i].notr})
    hepsi = [i for i, g in enumerate(gruplar) if not g.notr]
    fark, hedefler = -1.0, None
    for aday in (degisecek, hepsi):  # yalnızca karışanlar yetmezse bütün renkler birlikte seçilir
        if len(aday) <= len(PALET):
            yeni_fark, yeni = _hedef_sec(gruplar, aday, tercih)
            if yeni_fark > fark:
                fark, hedefler = yeni_fark, yeni
        if fark >= KARISMA_ESIGI:
            break

    def cift_bilgisi(renkler=None):
        return [{
            "a": {"ad": renk_adi(gruplar[i].renk), "hex": _hex(gruplar[i].renk)},
            "b": {"ad": renk_adi(gruplar[j].renk), "hex": _hex(gruplar[j].renk)},
            "once": round(float(en_kotu_fark(gruplar[i].renk, gruplar[j].renk)[0]), 1),
            "sonra": round(float(en_kotu_fark(renkler[i], renkler[j])[0]), 1) if renkler else None,
        } for i, j in ciftler]

    if hedefler is None:
        sonuc["ciftler"] = cift_bilgisi()
        return bitir("duzeltilemez", "Karışan renk sayısı çok fazla, hepsine ayrı renk bulamadık. Orijinali değiştirmedik.")

    yeni_gorsel, dokunulmayan = _boya(rgb, gruplar, hedefler)
    renkler = _olculen_renkler(rgb, yeni_gorsel, gruplar)
    sonuc["gorsel"] = yeni_gorsel
    sonuc["ciftler"] = cift_bilgisi(renkler)
    sonuc["degisimler"] = [{
        "eski": {"ad": renk_adi(gruplar[i].renk), "hex": _hex(gruplar[i].renk)},
        "yeni": {"ad": ADLAR[k], "hex": _hex(PALET[k])},
    } for i, k in hedefler.items()]
    sonuc["rapor"] = _rapor(gruplar, renkler, hedefler, sonuc["ciftler"])

    # Doğrulama: değişen her renk, düzeltilmiş görselde diğer BÜTÜN renklerden ayırt edilmeli
    r = np.array(renkler)
    tablo = _fark_tablosu(r, r)
    en_yakin = min(tablo[i, j] for i in hedefler for j in range(len(r)) if j != i)
    if dokunulmayan.sum() > EN_FAZLA_DOKUNULMAYAN * renkli_sayi:
        return bitir("uyari", "Görselin bazı renkli yerlerini düzeltemedik. Dikkatli okuyun.")
    if en_yakin < KARISMA_ESIGI:
        return bitir("uyari", "Renkleri değiştirdik ama bazıları hâlâ birbirine yakın. Dikkatli okuyun.")
    if tercih is not None:
        tercih.extend((gruplar[i].renk, k) for i, k in hedefler.items())
    return bitir("duzeltildi", "Karışan renkler düzeltildi ve diğer renklerle karışmadığı ölçüldü.")
