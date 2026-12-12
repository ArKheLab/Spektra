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

from .goruntu import DosyaHatasi, sayfalara_cevir
from .simulasyon import simule_et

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
    return {
        "sayfalar": [
            {"no": no, "orijinal": png_adresi(s), "simulasyon": png_adresi(simule_et(s))}
            for no, s in enumerate(sayfalar, 1)
        ]
    }
