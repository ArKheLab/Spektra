"""EşitDijital sunucusu.

Çalıştırma (proje klasöründe): .venv\\Scripts\\python -m uvicorn ArKhe.sunucu:app
"""
import base64
import io
import json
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


@app.post("/api/acikla")
def acikla(dosya: UploadFile = File(...), renkler: str = Form("[]")):
    """Tek bir sayfayı yapay zekâya okutur. Yalnızca kullanıcı isteyince çağrılır."""
    try:
        liste = [{"ad": str(r["ad"])[:40], "hex": str(r["hex"])[:7]} for r in json.loads(renkler)][:20]
    except (ValueError, KeyError, TypeError) as hata:
        raise HTTPException(400, "Renk listesi okunamadı.") from hata
    return yorumla(_sayfalari_oku(dosya)[0], liste)
