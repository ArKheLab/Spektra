"""Karışan renkleri, görseldeki diğer renklerle karışmayan Okabe-Ito renklerine çevirir."""
import colorsys
from itertools import combinations

import numpy as np
from scipy.ndimage import find_objects, label, maximum_filter
from skimage.color import lab2rgb, rgb2lab

from .simulasyon import renk_farki
from .tespit import (
    AYNI_RENK, EN_FAZLA_RENK, KARISMA_ESIGI, Grup, cok_tonlu_mu, en_buyuk, en_kotu_fark, gecis_var_mi, karisan_ciftler, notr_mu,
    renk_gruplari, yazi_pikselleri, yumusak_cizgiler,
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
KOYU_TONLAR = (32, 39, 46, 53, 60)  # L* hedefleri; aynı rengin parlaklığı ayarlanmış halleri
ACIK_TONLAR = (75, 82)
EN_FAZLA_DOKUNULMAYAN = 0.03  # renkli piksellerin bundan fazlası düzeltilemediyse uyarı verilir
YETERLI_FARK = 40  # en yakın iki renk bu kadar ayrıysa orijinale yakın renkler tercih edilir
TON_FARKI = 3  # L* bundan az değiştiyse "daha koyu/açık" denmez, gözle seçilmez
PARLAKLIK_FARKI = 20  # seriler arasında istenen en az parlaklık farkı (CIELAB L*)
EN_AZ_KONTRAST = 2  # bundan soluk renk (sarı dışında) hiç seçilmez
YETERLI_KONTRAST = 3  # zeminle, grafik öğeleri için WCAG 2.1 alt sınırı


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


def kontrast(rgb, zemin) -> float:
    """WCAG kontrast oranı: 1 (görünmez) ile 21 (beyaz üstünde siyah) arası."""
    c = np.array([rgb, zemin], float) / 255
    dogrusal = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    koyu, acik = sorted(dogrusal @ [0.2126, 0.7152, 0.0722] + 0.05)
    return float(acik / koyu)


def siyah_beyaz(rgb: np.ndarray) -> np.ndarray:
    """Görselin yalnızca parlaklığını (L*) bırakan gri tonlu hali."""
    lab = rgb2lab(rgb)
    lab[..., 1:] = 0
    return np.round(lab2rgb(lab) * 255).astype(np.uint8)


def _tonla(rgb, hedef_L):
    """Rengin tonunu koruyup parlaklığını hedef L* değerine getirir (siyaha veya beyaza doğru)."""
    rgb = np.asarray(rgb, float)
    uc = 0.0 if parlaklik(rgb)[0] > hedef_L else 255.0
    adaylar = np.round(rgb + np.linspace(0, 1, 201)[:, None] * (uc - rgb)).astype(np.uint8)
    return adaylar[np.abs(parlaklik(adaylar) - hedef_L).argmin()]


def _palet_kur():
    """Okabe-Ito renkleri ve tonları. Sarı en sonda ve tonsuz: yalnızca son çare."""
    renkler, adlar, tonlar = [], [], []
    for ton, (ad, rgb) in enumerate(OKABE_ITO.items()):
        renkler.append(np.array(rgb, np.uint8))
        adlar.append(ad)
        if ad == "sarı":
            continue
        L = parlaklik(rgb)[0]
        if ad != "açık mavi":  # koyusu "mavi" ile aynı
            for hedef in (t for t in KOYU_TONLAR if t < L - 4):
                renkler.append(_tonla(rgb, hedef))
                adlar.append("koyu " + ad)
        if ad != "mavi":  # açığı "açık mavi" ile aynı
            for hedef in (t for t in ACIK_TONLAR if t > L + 4):
                renkler.append(_tonla(rgb, hedef))
                adlar.append("çok açık mavi" if ad == "açık mavi" else "açık " + ad)
        tonlar += [ton] * (len(adlar) - len(tonlar))
    return np.array(renkler), adlar, tonlar + [len(OKABE_ITO) - 1]


PALET, ADLAR, PALET_TON = _palet_kur()
PALET_L = parlaklik(PALET)
PALET_FARK = _fark_tablosu(PALET, PALET)
ANA_RENKLER = [ADLAR.index(ad) for ad in OKABE_ITO]
SARI = ADLAR.index("sarı")
ARAMA_GENISLIGI = 300  # her adımda akılda tutulan en iyi seçim sayısı


def _zemin(gruplar):
    """Görselin zemin rengi: kenarları kaplayan renk; yoksa en geniş beyaz/siyah/gri alan."""
    for g in gruplar:
        if g.zemin:
            return g.renk
    return max((g for g in gruplar if g.notr), key=lambda g: g.piksel, default=Grup(np.array([255] * 3), True, 0)).renk


def _cerceve_ici(rgb):
    """Dört yandaki düz, nötr çerçevenin içindeki renkli paneli bulur."""
    if not notr_mu(rgb[0, 0]):
        return rgb
    a = rgb.astype(np.int16)
    icerik = en_buyuk(np.abs(a - a[0, 0])) > 12
    satirlar = np.flatnonzero(icerik.any(1))
    sutunlar = np.flatnonzero(icerik.any(0))
    if not satirlar.size or not sutunlar.size:
        return rgb
    ust, alt = satirlar[[0, -1]]
    sol, sag = sutunlar[[0, -1]]
    if 0 < ust < alt < rgb.shape[0] - 1 and 0 < sol < sag < rgb.shape[1] - 1:
        koseler = a[[ust, ust, alt, alt], [sol, sag, sol, sag]]
        if not notr_mu(koseler[0]) and np.abs(koseler - koseler[0]).max() <= 12:
            return rgb[ust:alt + 1, sol:sag + 1]
    return rgb


def _zemini_isaretle(rgb, gruplar):
    """Renkli panelin kenarlarını kaplayan rengi zemin olarak işaretler."""
    rgb = _cerceve_ici(rgb)
    h, w = rgb.shape[:2]
    pay = max(2, min(h, w) // 25)
    serit = np.ones((h, w), bool)
    serit[pay:h - pay, pay:w - pay] = False
    kenar = rgb[serit].astype(np.int16)
    for g in gruplar:
        if not g.notr and (np.abs(kenar - g.renk.astype(np.int16)).max(1) <= 12).mean() > 0.5:
            g.zemin = True
            return


def _seri_mi(g, zemin) -> bool:
    """Zeminden zor ayrılan soluk lekeler (JPG paraziti gibi) seri sayılmaz."""
    return not g.notr and renk_farki(g.renk, zemin) >= KARISMA_ESIGI


def _hedef_sec(gruplar, degisecek, tercih):
    """Yalnızca degisecek gruplara farklı palet renkleri atar. (en küçük fark, {grup: palet no}) döndürür."""
    kalan = [g for i, g in enumerate(gruplar) if i not in degisecek]
    dis = _fark_tablosu(PALET, np.array([g.renk for g in kalan])).min(1) if kalan else np.full(len(PALET), 100.0)
    zemin = _zemin(gruplar)
    renkli_L = np.array([parlaklik(g.renk)[0] for g in kalan if _seri_mi(g, zemin)])
    dis_L = np.abs(PALET_L[:, None] - renkli_L).min(1) if len(renkli_L) else np.full(len(PALET), 100.0)
    oran = np.array([kontrast(r, zemin) for r in PALET])
    kontrastli = oran >= YETERLI_KONTRAST
    uygun = [k for k in range(len(PALET)) if oran[k] >= EN_AZ_KONTRAST or k == SARI]
    benzerlik = [renk_farki(np.tile(gruplar[i].renk, (len(PALET), 1))[None], PALET[None])[0] for i in degisecek]
    onceki = [{h for r, h in tercih or [] if renk_farki(gruplar[i].renk, r) < 3} for i in degisecek]

    def puan(durum, tonlu):
        fark, parlak, kontrast_var, ayni, uzaklik, _ = durum
        ayri_ton = len({PALET_TON[k] for k in durum[-1]})
        # Önce ayırt edilebilirlik (ΔE eşiği), sonra her seriye ayrı ton, sonra parlaklık farkı, sonra zeminle
        # kontrast (yalnızca tonlar ayarlanabiliyorsa), sonra daha büyük ΔE, belgedeki önceki seçimle aynılık, orijinale yakınlık
        return (fark >= KARISMA_ESIGI, ayri_ton, parlak >= PARLAKLIK_FARKI, tonlu and kontrast_var,
                min(fark, YETERLI_FARK), ayni, -uzaklik)

    def ara(adaylar, tonlu=False):
        """(en küçük fark, en küçük parlaklık farkı, seçim)"""
        durumlar = [(100.0, 100.0, True, 0, 0.0, ())]
        for n in range(len(degisecek)):
            durumlar = sorted((
                (min([fark, dis[k]] + [PALET_FARK[k, o] for o in secim]),
                 min([parlak, dis_L[k]] + [abs(PALET_L[k] - PALET_L[o]) for o in secim]),
                 bool(kontrast_var and kontrastli[k]), ayni + (k in onceki[n]), uzaklik + benzerlik[n][k], (*secim, k))
                for fark, parlak, kontrast_var, ayni, uzaklik, secim in durumlar
                for k in adaylar if k not in secim
            ), key=lambda s: puan(s, tonlu), reverse=True)[:ARAMA_GENISLIGI]
        return (float(durumlar[0][0]), float(durumlar[0][1]), durumlar[0][-1]) if durumlar else (-1.0, 0.0, None)

    # Ayarlanmış tonlar yalnızca parlaklık kuralını sağlıyorsa kullanılır. Sağlanamıyorsa canlı ana
    # renklere dönülür; onlar da ayrışmıyorsa sırayla sarı ve bütün tonlar denenir.
    tonlu = ara([k for k in uygun if k != SARI], tonlu=True)
    secenekler = [tonlu] if tonlu[0] >= KARISMA_ESIGI and tonlu[1] >= PARLAKLIK_FARKI else []
    for adaylar in ([k for k in ANA_RENKLER if k != SARI], ANA_RENKLER):
        if not secenekler or secenekler[-1][0] < KARISMA_ESIGI:
            secenekler.append(ara(adaylar))
    if secenekler[-1][0] < KARISMA_ESIGI:
        secenekler.append(tonlu)
    fark, _, secim = max(secenekler, key=lambda s: s[0])
    return fark, dict(zip(degisecek, secim))


def _ton_notu(eski, yeni_no) -> str:
    """Renk aynı ailede kaldıysa (mavi -> koyu mavi) neyin değiştiğini söyler; aile değiştiyse boş."""
    if renk_adi(eski).split()[-1] != ADLAR[yeni_no].split()[-1]:
        return ""
    fark = float(PALET_L[yeni_no] - parlaklik(eski)[0])
    if abs(fark) < TON_FARKI:
        return "tonu değişti"
    return "tonu değişti, daha " + ("açık" if fark > 0 else "koyu")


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
    yakin = np.stack([en_buyuk(np.abs(a - np.round(m).astype(np.int16))) <= 12 for m in merkez])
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
    zemin = _zemin(gruplar).astype(np.float32)
    fark = rgb.astype(np.float32) - zemin
    boy = np.maximum(np.linalg.norm(fark, axis=2), 1)
    for i, g in enumerate(gruplar):
        if g.yumusak:  # dolgun rengi hiç görünmeyen soluk çizgi ve yazılar da bu renkten sayılır
            yon = merkez[i] - zemin
            yakin[i] |= bos & (boy > 30) & (fark @ (yon / np.linalg.norm(yon)) > 0.95 * boy)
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
        maske = en_buyuk(np.abs(orijinal.astype(np.int16) - g.renk.astype(np.int16))) <= 12
        renkler.append(np.median(duzeltilmis[maske], axis=0).astype(np.uint8) if maske.any() else g.renk)
    return renkler


def _kucuk_isaretler_karisiyor_mu(rgb, yeni, gruplar, renkler):
    """Ana gruplarda kaçan, JPG'de bile doygun çekirdeği olan küçük işaretleri doğrular."""
    doygunluk = np.ptp(rgb, axis=2)
    parcalar, _ = label(doygunluk >= 60, np.ones((3, 3)))
    adaylar, olcumler = list(gruplar), list(renkler)
    for no, alan in enumerate(find_objects(parcalar), 1):
        yukseklik, genislik = (d.stop - d.start for d in alan)
        if not (3 <= min(yukseklik, genislik) and max(yukseklik, genislik) <= 30):
            continue
        maske = parcalar[alan] == no
        adet = int(maske.sum())
        if adet < 12:
            continue
        # Sıkıştırma taşmasının etkisini azaltmak için çekirdeği karşılaştır.
        maske &= doygunluk[alan] >= np.percentile(doygunluk[alan][maske], 70)
        eski = np.median(rgb[alan][maske], axis=0).astype(np.uint8)
        if any(renk_farki(eski, g.renk) < AYNI_RENK for g in adaylar):
            continue
        adaylar.append(Grup(eski, False, adet))
        olcumler.append(np.median(yeni[alan][maske], axis=0).astype(np.uint8))
        if len(adaylar) - len(gruplar) > EN_FAZLA_RENK:
            return True
    return len(adaylar) > len(gruplar) and any(
        j >= len(gruplar) and en_kotu_fark(olcumler[i], olcumler[j])[0] < KARISMA_ESIGI
        for i, j in karisan_ciftler(adaylar)
    )


def _rapor(gruplar, renkler, hedefler, ciftler) -> dict:
    """Düzeltilmiş görselden ölçülen renklerle erişilebilirlik raporu."""
    adlar = [ADLAR[hedefler[i]] if i in hedefler else renk_adi(r) for i, r in enumerate(renkler)]
    kisa = [{"ad": a, "hex": _hex(r)} for a, r in zip(adlar, renkler)]
    L = parlaklik(renkler)
    zemin = _zemin(gruplar)
    seriler = [i for i, g in enumerate(gruplar) if i in hedefler or _seri_mi(g, zemin)]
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
        "zemin": renk_adi(zemin),
        "kontrast_esik": YETERLI_KONTRAST,
        "kontrast": [
            {**kisa[i], "oran": round(kontrast(renkler[i], zemin), 1), "degisti": i in hedefler,
             "yeterli": kontrast(renkler[i], zemin) >= YETERLI_KONTRAST} for i in seriler
        ],
    }


def duzelt(rgb: np.ndarray, tercih: list | None = None) -> dict:
    """Görseli inceler ve gerekiyorsa düzeltir.

    tercih: aynı belgedeki önceki seçimler [(kaynak renk, palet no)]; yeni seçimler sonuna eklenir.
    """
    sonuc = {"gorsel": rgb, "ciftler": [], "degisimler": [], "renkler": [], "rapor": None}

    def bitir(durum, mesaj):
        return {**sonuc, "durum": durum, "mesaj": mesaj}

    if gecis_var_mi(rgb):
        return bitir("duzeltilemez", "Bu görselde renk geçişi var, güvenle düzeltemiyoruz. Orijinali değiştirmedik.")
    # Siyah yazıların renkli görünen kenarları inceleme boyunca gri sayılır, sonuçta aynen geri konur
    asil, yazi = rgb, yazi_pikselleri(rgb)
    rgb = rgb.copy()
    rgb[yazi] = rgb[yazi].mean(1, keepdims=True).astype(np.uint8)
    gruplar: list[Grup] = renk_gruplari(rgb)
    _zemini_isaretle(rgb, gruplar)
    renkli_sayi = int((~notr_mu(rgb)).sum())
    _, bilinmeyen = _boya(rgb, gruplar, {})
    if bilinmeyen.any():  # geniş alanlardan sonra ince çizgiler aranır
        # Bilinen renkli alanların kenarı hariç: JPG sıkıştırması orada sahte ara renkler üretir
        bilinen = np.zeros(rgb.shape[:2], bool)
        for g in gruplar:
            if not g.notr:
                bilinen |= en_buyuk(np.abs(rgb.astype(np.int16) - g.renk.astype(np.int16))) <= 12
        kenar = maximum_filter(bilinen, 7)
        gruplar += renk_gruplari(rgb, bilinmeyen & ~kenar, gruplar)
        _, bilinmeyen = _boya(rgb, gruplar, {})
        yeni = yumusak_cizgiler(rgb, bilinmeyen & ~kenar, _zemin(gruplar), gruplar)
        if yeni:
            gruplar += yeni
            _, bilinmeyen = _boya(rgb, gruplar, {})
    if cok_tonlu_mu(rgb, gruplar):
        return bitir("duzeltilemez", "Bu görselde renk geçişi var, güvenle düzeltemiyoruz. Orijinali değiştirmedik.")
    if sum(not g.notr and not g.zemin for g in gruplar) > EN_FAZLA_RENK:
        return bitir("duzeltilemez", "Bu görselde çok fazla renk var, güvenle düzeltemiyoruz. Orijinali değiştirmedik.")
    ciftler = karisan_ciftler(gruplar)
    # Gri de bir veriyi gösterebilir (pastadaki "Diğer" gibi); beyaz ve siyah zemin ve yazıdır
    renkli_no = [i for i, g in enumerate(gruplar) if not g.notr or renk_adi(g.renk) == "gri"]
    sonuc["renkler"] = [{"ad": renk_adi(gruplar[i].renk), "hex": _hex(gruplar[i].renk), "yeni": None} for i in renkli_no]
    if not ciftler:
        # JPEG sıkıştırması çok ince çizgilerin rengini nötr tonlara yaklaştırabilir.
        if bilinmeyen.sum() > EN_FAZLA_DOKUNULMAYAN * renkli_sayi or (
            not any(not g.notr for g in gruplar)
            and yumusak_cizgiler(rgb, ~yazi, _zemin(gruplar), gruplar, en_az_doygunluk=35)
        ):
            return bitir("uyari", "Görseldeki bazı renkleri tanıyamadık, karışan renk olabilir. Dikkatli okuyun.")
        return bitir("sorun_yok", "Karışan renk bulunamadı, değişiklik gerekmedi.")

    degisecek = sorted({i for c in ciftler for i in c if not gruplar[i].notr and not gruplar[i].zemin})
    if not degisecek:
        return bitir("uyari", "Bazı renkler hâlâ birbirine yakın. Zemin ve gri tonları değiştirmedik.")
    _, hedefler = _hedef_sec(gruplar, degisecek, tercih)  # karışmayan renklere asla dokunulmaz

    def cift_bilgisi(renkler):
        return [{
            "a": {"ad": renk_adi(gruplar[i].renk), "hex": _hex(gruplar[i].renk)},
            "b": {"ad": renk_adi(gruplar[j].renk), "hex": _hex(gruplar[j].renk)},
            "once": round(float(en_kotu_fark(gruplar[i].renk, gruplar[j].renk)[0]), 1),
            "sonra": round(float(en_kotu_fark(renkler[i], renkler[j])[0]), 1),
        } for i, j in ciftler]

    yeni_gorsel, dokunulmayan = _boya(rgb, gruplar, hedefler)
    renkler = _olculen_renkler(rgb, yeni_gorsel, gruplar)
    yeni_gorsel[yazi] = asil[yazi]
    sonuc["gorsel"] = yeni_gorsel
    sonuc["ciftler"] = cift_bilgisi(renkler)
    sonuc["degisimler"] = [{
        "eski": {"ad": renk_adi(gruplar[i].renk), "hex": _hex(gruplar[i].renk)},
        "yeni": {"ad": ADLAR[k], "hex": _hex(PALET[k])},
        "not": _ton_notu(gruplar[i].renk, k),
    } for i, k in hedefler.items()]
    for i, k in hedefler.items():
        sonuc["renkler"][renkli_no.index(i)]["yeni"] = {"ad": ADLAR[k], "hex": _hex(PALET[k])}
    sonuc["rapor"] = _rapor(gruplar, renkler, hedefler, sonuc["ciftler"])

    # Doğrulama: değişen her renk, düzeltilmiş görselde diğer BÜTÜN renklerden ayırt edilmeli
    r = np.array(renkler)
    tablo = _fark_tablosu(r, r)
    en_yakin = min(tablo[i, j] for i in hedefler for j in range(len(r)) if j != i)
    if dokunulmayan.sum() > EN_FAZLA_DOKUNULMAYAN * renkli_sayi:
        return bitir("uyari", "Görselin bazı renkli yerlerini düzeltemedik. Dikkatli okuyun.")
    if en_yakin < KARISMA_ESIGI or any(tablo[i, j] < KARISMA_ESIGI for i, j in ciftler):
        return bitir("uyari", "Renkleri değiştirdik ama bazıları hâlâ birbirine yakın. Dikkatli okuyun.")
    if _kucuk_isaretler_karisiyor_mu(rgb, yeni_gorsel, gruplar, renkler):
        return bitir("uyari", "Görseldeki bazı küçük işaretlerin renklerini doğrulayamadık. Dikkatli okuyun.")
    if tercih is not None:
        tercih.extend((gruplar[i].renk, k) for i, k in hedefler.items())
    return bitir("duzeltildi", "Karışan renkler düzeltildi ve diğer renklerle karışmadığı ölçüldü.")
