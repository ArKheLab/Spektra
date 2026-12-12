"""Yüklenen dosyayı (PNG/JPG/PDF) en fazla 1200 px genişlikte RGB sayfalara çevirir."""
import io
import threading

import numpy as np
import pymupdf
from PIL import Image, ImageOps

EN_FAZLA_GENISLIK = 1200
EN_FAZLA_SAYFA = 20
_pdf_kilidi = threading.Lock()  # PyMuPDF aynı anda birden çok iş parçacığında güvenli değil


class DosyaHatasi(ValueError):
    """Kullanıcıya olduğu gibi gösterilecek Türkçe hata."""


def kucult(resim: Image.Image) -> Image.Image:
    if resim.width <= EN_FAZLA_GENISLIK:
        return resim
    yukseklik = max(1, round(resim.height * EN_FAZLA_GENISLIK / resim.width))
    return resim.resize((EN_FAZLA_GENISLIK, yukseklik), Image.Resampling.LANCZOS)


def _gorsel_ac(veri: bytes) -> Image.Image:
    try:
        resim = Image.open(io.BytesIO(veri), formats=["PNG", "JPEG"])
        resim = ImageOps.exif_transpose(resim).convert("RGBA")
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as hata:
        raise DosyaHatasi("Dosya açılamadı. PNG, JPG veya PDF yükleyin.") from hata
    # Saydam yerler siyah çıkmasın diye beyaz zemine yerleştirilir
    zemin = Image.new("RGBA", resim.size, "white")
    return Image.alpha_composite(zemin, resim).convert("RGB")


def _pdf_ac(veri: bytes) -> list[Image.Image]:
    with _pdf_kilidi:
        try:
            with pymupdf.open(stream=veri, filetype="pdf") as belge:
                if belge.needs_pass:
                    raise DosyaHatasi("Bu PDF parola korumalı, açılamıyor.")
                if belge.page_count > EN_FAZLA_SAYFA:
                    raise DosyaHatasi(
                        f"PDF {belge.page_count} sayfa. En fazla {EN_FAZLA_SAYFA} sayfa yükleyebilirsiniz."
                    )
                sayfalar = []
                for sayfa in belge:
                    oran = EN_FAZLA_GENISLIK / sayfa.rect.width
                    p = sayfa.get_pixmap(matrix=pymupdf.Matrix(oran, oran), colorspace=pymupdf.csRGB, alpha=False)
                    sayfalar.append(Image.frombytes("RGB", (p.width, p.height), p.samples))
                return sayfalar
        except DosyaHatasi:
            raise
        except Exception as hata:  # bozuk PDF'lerde PyMuPDF farklı türde hatalar verebiliyor
            raise DosyaHatasi("PDF açılamadı, dosya bozuk olabilir.") from hata


def sayfalara_cevir(veri: bytes) -> list[np.ndarray]:
    if not veri:
        raise DosyaHatasi("Dosya boş.")
    resimler = _pdf_ac(veri) if b"%PDF-" in veri[:1024] else [_gorsel_ac(veri)]
    return [np.asarray(kucult(r)) for r in resimler]
