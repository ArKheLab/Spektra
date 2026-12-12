"""EşitDijital sunucusu.

Çalıştırma (proje klasöründe): .venv\\Scripts\\python -m uvicorn ArKhe.sunucu:app
"""
import base64
import io
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image

from .duzeltme import duzelt, siyah_beyaz
from .goruntu import DosyaHatasi, sayfalara_cevir

KOK = Path(__file__).parent
EN_FAZLA_BOYUT = 20 * 1024 * 1024

app = FastAPI(title="EşitDijital")
app.mount("/ornekler", StaticFiles(directory=KOK.parent / "ornekler"), name="ornekler")


def png_adresi(rgb) -> str:
    tampon = io.BytesIO()
    Image.fromarray(rgb).save(tampon, "PNG")
    return "data:image/png;base64," + base64.b64encode(tampon.getvalue()).decode()


@app.get("/")
def ana_sayfa():
    return FileResponse(KOK / "index.html")


@app.post("/api/yukle")
def yukle(dosya: UploadFile = File(...)):
    veri = dosya.file.read(EN_FAZLA_BOYUT + 1)
    if len(veri) > EN_FAZLA_BOYUT:
        raise HTTPException(413, "Dosya çok büyük. En fazla 20 MB yükleyebilirsiniz.")
    try:
        sayfalar = sayfalara_cevir(veri)
    except DosyaHatasi as hata:
        raise HTTPException(400, str(hata)) from hata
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
