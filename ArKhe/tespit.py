"""Renk geçişi kontrolü, ana renk grupları (K-Means) ve karışan çiftlerin ölçümü."""
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import find_objects, label, maximum_filter, minimum_filter, uniform_filter
from skimage.color import deltaE_ciede2000, rgb2lab
from sklearn.cluster import KMeans

from .simulasyon import TURLER, renk_farki, simule_et

GECIS_SINIRI = 0.05      # renkli alanların bu orandan fazlası renk geçişliyse görsel düzeltilmez
COK_TONLU_ORANI = 0.1    # renkli alanların bu orandan fazlası ana renklere uymuyorsa görsel çok tonludur
COK_TONLU_ALAN = 1500    # bu ölçüm için gereken en az renkli piksel
IC_TON_ALANI = 300       # küçük 3B yüzeyde keskin dış kenarların uzağında kalan en küçük alan
IC_TON_ORANI = 0.75      # sıkıştırılmış düz alanı reddetmemek için içte güçlü ton çeşitliliği aranır
ALAN_DEGISIMI = 24       # bir alanda renk (0-255) bundan az değişiyorsa düz renk sayılır
EN_FAZLA_RENK = 10       # bundan fazla ana renk varsa görsel sade sayılmaz
AYNI_RENK = 6            # ΔE bundan küçükse aynı renk grubu
KARISMA_ESIGI = 12       # renk körü gözüyle ΔE bundan küçükse "karışıyor"
NORMAL_FARK = 8          # normal gözle en az bu kadar farklı olan çiftler incelenir
NOTR_NORMAL_FARK = 20    # aynı ölçü, çiftin biri beyaz/siyah/gri ise (soluk lekeler sorun sayılmasın)
KAYIP_ORANI = 0.75       # renk körü gözüyle fark, normal farkın bu oranının altına inmişse sorun sayılır
DUZ_ORANI = 0.3          # pikselleri bu oranda pürüzsüz olan leke gerçek renktir, JPG paraziti değildir
NOTR_SINIRI = 16         # kanallar arası fark bundan küçükse beyaz/siyah/gri sayılır


@dataclass
class Grup:
    renk: np.ndarray  # RGB, uint8
    notr: bool
    piksel: int
    zemin: bool = False  # görselin kenarlarını kaplayan renk (beyaz/siyah/gri olmasa da)
    yumusak: bool = False  # yumusak_cizgiler ile bulundu: dolgun rengi görselde az, soluk tonları çok


def en_buyuk(a) -> np.ndarray:
    """Son eksendeki üç kanalın en büyüğü. a.max(-1) ile aynı sonuç, büyük görselde çok daha hızlı."""
    return np.maximum(np.maximum(a[..., 0], a[..., 1]), a[..., 2])


def en_kucuk(a) -> np.ndarray:
    return np.minimum(np.minimum(a[..., 0], a[..., 1]), a[..., 2])


def notr_mu(rgb) -> np.ndarray:
    rgb = np.asarray(rgb, np.int16)
    return en_buyuk(rgb) - en_kucuk(rgb) < NOTR_SINIRI


def _aralik(a, n):
    return en_buyuk(maximum_filter(a, (n, n, 1)) - minimum_filter(a, (n, n, 1)))


def gecis_orani(rgb: np.ndarray) -> float:
    """Renkli alanların ne kadarı, keskin kenar içermediği halde yavaş yavaş renk değiştiriyor?

    Beyaz/gri zemindeki geçişler sayılmaz: o piksellere zaten hiç dokunulmuyor.
    """
    a = rgb.astype(np.float32)
    keskin = _aralik(a, 3) > 30
    yumusak = uniform_filter(a, (5, 5, 1))
    gecis = np.zeros(keskin.shape, bool)
    for pencere, esik in ((9, 6), (25, 2.5)):
        temiz = ~maximum_filter(keskin, pencere + 18)  # JPG kenar parazitini dışarıda bırakır
        gecis |= temiz & (_aralik(yumusak, pencere) > esik)
    renkli = ~notr_mu(rgb)
    # Her bitişik renkli alanda toplam değişime bakılır: hafif doku veya JPG paraziti geçiş sayılmaz
    alanlar, _ = label(renkli & ~maximum_filter(keskin, 5))
    toplam = 0
    for no, dilim in enumerate(find_objects(alanlar), 1):
        alan = alanlar[dilim] == no
        if alan.sum() < 50:
            continue
        alt, ust = np.percentile(yumusak[dilim][alan], (2, 98), axis=0)
        if (ust - alt).max() > ALAN_DEGISIMI:
            toplam += (gecis[dilim] & alan).sum()
    return float(toplam / max(renkli.sum(), 1))


def gecis_var_mi(rgb: np.ndarray) -> bool:
    return gecis_orani(rgb) > GECIS_SINIRI


def cok_tonlu_mu(rgb: np.ndarray, gruplar) -> bool:
    """Renkli alanlar birkaç ana renkle açıklanamıyor mu? 3B yüzey ve ısı haritalarında sık kenarlar
    gecis_orani ölçümünü engeller; orada ton çokluğuna bakılır. Küçük alanda (ince çizgi) karar verilmez."""
    renkli = ~notr_mu(rgb)
    renkli_sayisi = int(renkli.sum())
    if renkli_sayisi < IC_TON_ALANI:
        return False
    alan = renkli & _destekli(rgb, 6)
    aciklanan = np.zeros(alan.shape, bool)
    for g in gruplar:
        aciklanan |= en_buyuk(np.abs(rgb.astype(np.int16) - g.renk.astype(np.int16))) <= 12
    alan_sayisi = alan.sum()
    if alan_sayisi >= COK_TONLU_ALAN and (alan & ~aciklanan).sum() > COK_TONLU_ORANI * alan_sayisi:
        return True
    # Küçük yüzeylerde değişim o kadar hızlıdır ki birbirine benzeyen komşular az kalır.
    # Dış kenardan uzak bölgeleri ayrı ölçerek ince çizgileri ve JPG kenarlarını dışarıda bırak.
    ic = minimum_filter(renkli, size=7, mode="constant")
    bolgeler, _ = label(ic)
    sayi = np.bincount(bolgeler.ravel())[1:]
    bilinmeyen = np.bincount(bolgeler[~aciklanan], minlength=sayi.size + 1)[1:]
    # Düz grafiğin çevresindeki küçük sıkıştırma lekeleri tek başına geçiş değildir.
    anlamli_alan = max(IC_TON_ALANI, GECIS_SINIRI * renkli_sayisi)
    return bool(((sayi >= anlamli_alan) & (bilinmeyen > IC_TON_ORANI * sayi)).any())


def _destekli(rgb, en_az):
    """En az bu kadar komşusu kendisine benzeyen pikseller. 3: alanlar, 2: 1 piksellik çizgiler de."""
    a = np.pad(rgb.astype(np.int16), ((1, 1), (1, 1), (0, 0)), constant_values=-999)
    h, w = rgb.shape[:2]
    orta = a[1:-1, 1:-1]
    say = np.zeros((h, w), np.int8)
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            if (dy, dx) != (1, 1):
                say += en_buyuk(np.abs(a[dy:dy + h, dx:dx + w] - orta)) <= 10
    return say >= en_az


def _karisim_mi(c, digerleri) -> bool:
    """c, iki başka rengin kenar karışımı olarak açıklanabiliyor mu?"""
    for i, a in enumerate(digerleri):
        for b in digerleri[i + 1:]:
            d = a - b
            t = float((c - b) @ d / max(d @ d, 1))
            if 0.05 < t < 0.95 and np.linalg.norm(c - (b + t * d)) < 14:
                return True
    return False


def _ince_rengi(renk, zemin, pikseller):
    """İnce çizgide bulunan renk zeminle karışıktır; aynı doğrultudaki en dolgun tonu alır."""
    yon = renk - zemin
    boy = np.linalg.norm(yon)
    if boy < 1:
        return renk
    fark = pikseller - zemin
    izdusum = fark @ (yon / boy)
    ayni = (np.linalg.norm(fark, axis=1) - izdusum < 2) & (izdusum >= boy)
    return zemin + yon / boy * np.percentile(izdusum[ayni], 90) if ayni.any() else renk


def renk_gruplari(rgb: np.ndarray, maske=None, bilinen: list[Grup] = ()) -> list[Grup]:
    """Görseldeki ana renkleri K-Means ile bulur. Başlangıç merkezleri en sık renklerdir.

    maske verilirse yalnızca o piksellerde, bilinen gruplardan farklı ince çizgi renkleri aranır.
    """
    destek = _destekli(rgb, 3) if maske is None else _destekli(rgb, 2) & maske
    pikseller = rgb[destek]
    if not len(pikseller):
        return []
    duz = (_aralik(rgb.astype(np.int16), 3) <= 10)[destek]
    q = pikseller.astype(np.int32) >> 3
    _, ters, sayi = np.unique(q[:, 0] << 10 | q[:, 1] << 5 | q[:, 2], return_inverse=True, return_counts=True)
    ort = np.stack([np.bincount(ters, pikseller[:, k]) / sayi for k in range(3)], 1)
    duz_sayi = np.bincount(ters, duz)
    lab = rgb2lab(ort / 255)

    merkezler = []  # kutu indeksleri
    toplam, duz_toplam = [], []
    for i in np.argsort(-sayi, kind="stable"):
        if merkezler:
            uzaklik = deltaE_ciede2000(lab[merkezler], lab[[i]])
            j = int(uzaklik.argmin())
            if uzaklik[j] < AYNI_RENK:
                toplam[j] += sayi[i]
                duz_toplam[j] += duz_sayi[i]
                continue
        if sayi[i] >= 15:
            merkezler.append(i)
            toplam.append(sayi[i])
            duz_toplam.append(duz_sayi[i])

    sabit = [np.array([255.0] * 3), np.array([0.0] * 3)] + [g.renk.astype(float) for g in bilinen]
    sabit_lab = rgb2lab(np.array(sabit) / 255)
    secilen, secilen_toplam, inceler = [], [], set()
    ince_mi = [duz_toplam[j] < 0.05 * toplam[j] for j in range(len(merkezler))]
    en_sik = bilinen[0].renk if bilinen else ort[merkezler[int(np.argmax(toplam))]] if merkezler else sabit[0]

    def sira(j):
        # Önce geniş alanlar (çoktan aza), sonra ince çizgiler (zeminden en farklı, yani en dolgun ton önce)
        return (ince_mi[j], -np.linalg.norm(ort[merkezler[j]] - en_sik) if ince_mi[j] else -toplam[j])

    for j in sorted(range(len(merkezler)), key=sira):
        c, ince = ort[merkezler[j]], ince_mi[j]
        gercek = duz_toplam[j] >= DUZ_ORANI * toplam[j]
        if toplam[j] < (15 if gercek else 40) or (ince and _karisim_mi(c, sabit + [ort[k] for k in secilen])):
            continue
        # JPG sıkıştırması ince yerlerde aynı rengin sahte tonlarını üretir
        if secilen and not gercek:
            uzaklik = deltaE_ciede2000(lab[secilen], lab[[merkezler[j]]])
            yakin = int(uzaklik.argmin())
            if uzaklik[yakin] < 2 * AYNI_RENK and (ince or toplam[j] < 0.05 * secilen_toplam[yakin]):
                continue
        if bilinen and deltaE_ciede2000(sabit_lab, lab[[merkezler[j]]]).min() < (1 if gercek else 2) * AYNI_RENK:
            continue
        secilen.append(merkezler[j])
        secilen_toplam.append(toplam[j])
        if ince:
            inceler.add(merkezler[j])
    if not secilen:
        return []

    km = KMeans(len(secilen), init=lab[secilen], n_init=1).fit(lab, sample_weight=sayi)
    notr = [i for i in secilen if notr_mu(ort[i])]
    zemin = next((g.renk.astype(float) for g in bilinen if g.notr), ort[notr[0]] if notr else sabit[0])
    gruplar = []
    for k, i in enumerate(secilen):
        # Merkeze yakın piksellerin ortalaması: kenar karışımları rengi kaydırmasın
        uye = (km.labels_ == k) & (deltaE_ciede2000(lab, lab[[i]]) < AYNI_RENK)
        if uye.any():
            renk = np.average(ort[uye], axis=0, weights=sayi[uye])
            if i in inceler and not notr_mu(renk):
                renk = _ince_rengi(renk, zemin, pikseller)
            renk = np.round(renk).astype(np.uint8)
            gruplar.append(Grup(renk, bool(notr_mu(renk)), int(sayi[uye].sum())))
    return gruplar


def yazi_pikselleri(rgb: np.ndarray) -> np.ndarray:
    """Siyah/gri yazıların, ekran yumuşatması (ClearType) yüzünden renkli görünen pikselleri.

    Böyle bir harfin solu turuncumsu, sağı mavimsidir: satır boyunca toplandığında renkler birbirini
    götürür ve gri kalır. Gerçek renkli bir çizgide veya alanda götürmez.
    """
    h, w = rgb.shape[:2]
    q = rgb.reshape(-1, 3).astype(np.int32) >> 2
    _, ilk, sayi = np.unique(q[:, 0] << 12 | q[:, 1] << 6 | q[:, 2], return_index=True, return_counts=True)
    zemin = rgb.reshape(-1, 3)[ilk[sayi.argmax()]].astype(float)
    fark = rgb - zemin
    dolu = en_buyuk(np.abs(fark)) > 3
    parca, n = label(dolu, [[0, 0, 0], [1, 1, 1], [0, 0, 0]])  # her satırdaki kesintisiz parçalar
    if not n:
        return np.zeros((h, w), bool)
    no = parca.ravel()
    uzunluk = np.bincount(no, minlength=n + 1)
    toplam = np.stack([np.bincount(no, fark[..., k].ravel(), n + 1) for k in range(3)], 1)
    renkli = ~notr_mu(rgb)
    alanli = np.bincount(no, (renkli & _destekli(rgb, 3)).ravel(), n + 1) > 0  # düz renkli alana değiyor
    gri = np.ptp(toplam, axis=1) < 0.25 * np.abs(toplam).max(1)
    yazi = gri & ~alanli & (uzunluk <= 80)
    yazi[0] = False
    return yazi[parca] & renkli


def yumusak_cizgiler(rgb: np.ndarray, maske: np.ndarray, zemin, bilinen: list[Grup],
                    en_az_doygunluk: int = 60) -> list[Grup]:
    """Kenarı yumuşatılmış çok ince çizgiler: hemen her pikseli zeminle farklı oranda karışmıştır.

    Karışım oranı değişse de zeminden uzaklaşma yönü aynı kalır; pikseller bu yöne göre gruplanır.
    """
    zemin = np.asarray(zemin, float)
    fark = rgb.astype(float) - zemin
    boy = np.linalg.norm(fark, axis=2)
    aday = maske & (np.ptp(rgb.astype(np.int16), axis=2) > en_az_doygunluk) & (boy > 60)
    yon = fark / np.maximum(boy, 1)[..., None]
    en_az = max(40, 0.05 * aday.sum())
    gruplar = []
    while aday.sum() >= en_az:
        kutu, ters, sayi = np.unique(np.round(yon[aday] * 8).astype(int), axis=0, return_inverse=True, return_counts=True)
        merkez = yon[aday][ters.ravel() == sayi.argmax()].mean(0)
        for _ in range(3):  # merkezi üyelerinin ortalamasına oturt
            merkez = merkez / np.linalg.norm(merkez)
            uye = aday & (yon @ merkez > 0.97)
            if not uye.any():
                break
            merkez = yon[uye].mean(0)
        if not uye.any():
            break
        aday &= ~uye
        if uye.sum() < en_az:
            continue
        # Gerçek bir çizginin en az bir uzun parçası olur; dağınık lekeler elenir
        parcalar, _ = label(uye, np.ones((3, 3)))
        if max(max(s.stop - s.start for s in dilim) for dilim in find_objects(parcalar)) < 20:
            continue
        dolgun = uye & (boy >= np.percentile(boy[uye], 80))
        renk = np.round(np.median(rgb[dolgun], axis=0)).astype(np.uint8)
        if notr_mu(renk) or any(renk_farki(renk, g.renk) < 2 * AYNI_RENK for g in [*bilinen, *gruplar]):
            continue
        gruplar.append(Grup(renk, False, int(uye.sum()), yumusak=True))
    return gruplar


def en_kotu_fark(a, b) -> np.ndarray:
    """Kırmızı veya yeşil körlüğünde iki renk arasındaki en küçük fark (ΔE)."""
    a, b = (np.asarray(x, np.uint8).reshape(1, -1, 3) for x in (a, b))
    return np.min([renk_farki(simule_et(a, t), simule_et(b, t))[0] for t in TURLER], axis=0)


def karisan_ciftler(gruplar: list[Grup]) -> list[tuple[int, int]]:
    """Normal gözle farklı, renk körü gözüyle çok yakın olan grup çiftleri."""
    ciftler = []
    for i, a in enumerate(gruplar):
        for j in range(i + 1, len(gruplar)):
            b = gruplar[j]
            if a.notr and b.notr:
                continue
            normal, kotu = renk_farki(a.renk, b.renk), en_kotu_fark(a.renk, b.renk)[0]
            en_az = NOTR_NORMAL_FARK if a.notr or b.notr else NORMAL_FARK
            if normal >= en_az and kotu < KARISMA_ESIGI and kotu < KAYIP_ORANI * normal:
                ciftler.append((i, j))
    return ciftler
