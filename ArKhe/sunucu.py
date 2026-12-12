"""EşitDijital sunucusu.

Çalıştırma (proje klasöründe): .venv\\Scripts\\python -m uvicorn ArKhe.sunucu:app
"""
import base64
import io
import json
import math
import mimetypes
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image

from .duzeltme import duzelt, siyah_beyaz
from .goruntu import DosyaHatasi, sayfalara_cevir
from .yapay_zeka import yorumla

KOK = Path(__file__).parent
EN_FAZLA_BOYUT = 20 * 1024 * 1024
EN_KUCUK_SECIM = 0.03  # seçilen alanın her kenarı, sayfanın kenarına göre

app = FastAPI(title="EşitDijital")
app.mount("/ornekler", StaticFiles(directory=KOK.parent / "ornekler"), name="ornekler")
# Arayüz frontend/ klasöründen derlenir. Bazı Windows ayarlarında .js yanlış türle sunulur, tarayıcı çalıştırmaz.
mimetypes.add_type("text/javascript", ".js")
app.mount("/assets", StaticFiles(directory=KOK / "arayuz" / "assets"), name="assets")


def png_adresi(rgb) -> str:
    tampon = io.BytesIO()
    Image.fromarray(rgb).save(tampon, "PNG")
    return "data:image/png;base64," + base64.b64encode(tampon.getvalue()).decode()


@app.get("/")
def ana_sayfa():
    return FileResponse(KOK / "arayuz" / "index.html", headers={"Cache-Control": "no-cache"})


@app.get("/eski")
def eski_arayuz():
    return FileResponse(KOK / "index.html")


def _sayfalari_oku(dosya: UploadFile):
    veri = dosya.file.read(EN_FAZLA_BOYUT + 1)
    if len(veri) > EN_FAZLA_BOYUT:
        raise HTTPException(413, "Dosya çok büyük. En fazla 20 MB yükleyebilirsiniz.")
    try:
        return sayfalara_cevir(veri)
    except DosyaHatasi as hata:
        raise HTTPException(400, str(hata)) from hata


@app.post("/api/yukle")
def yukle(dosya: UploadFile = File(...)):
    sayfalar = _sayfalari_oku(dosya)
    tercih = []  # aynı renk, PDF'in bütün sayfalarında mümkün olduğunca aynı yeni rengi alır
    cevap = []
    for no, sayfa in enumerate(sayfalar, 1):
        sonuc = duzelt(sayfa, tercih)
        gorsel = sonuc.pop("gorsel")
        cevap.append({
            "no": no,
            "orijinal": png_adresi(sayfa),
            "duzeltilmis": png_adresi(gorsel),
            "siyah_beyaz": png_adresi(siyah_beyaz(gorsel)) if sonuc["degisimler"] else None,
            **sonuc,
        })
    return {"sayfalar": cevap}


def _kutu_oku(metin: str) -> list[float]:
    try:
        x0, y0, x1, y1 = kutu = json.loads(metin)
        uygun = all(type(x) in (int, float) and math.isfinite(x) and 0 <= x <= 1 for x in kutu)
        uygun = uygun and x1 - x0 >= EN_KUCUK_SECIM and y1 - y0 >= EN_KUCUK_SECIM
    except (ValueError, TypeError, OverflowError):
        uygun = False
    if not uygun:
        raise HTTPException(400, "Seçilen alan geçersiz. Grafiği çevreleyen daha büyük bir kutu çizin.")
    return kutu


@app.post("/api/acikla")
def acikla(dosya: UploadFile = File(...), renkler: str = Form("[]"), kutu: str | None = Form(None)):
    """Tek bir sayfayı veya sayfadaki tek bir grafiği yapay zekâya okutur. Yalnızca kullanıcı isteyince çağrılır.

    kutu: isteğe bağlı, okunacak grafiğin yeri: [x0, y0, x1, y1], 0-1 arası.
    """
    try:
        liste = [{"ad": str(r["ad"])[:40], "hex": str(r["hex"])[:7]} for r in json.loads(renkler)][:20]
    except (ValueError, KeyError, TypeError) as hata:
        raise HTTPException(400, "Renk listesi okunamadı.") from hata
    alan = None if kutu is None else _kutu_oku(kutu)
    return yorumla(_sayfalari_oku(dosya)[0], liste, alan)
