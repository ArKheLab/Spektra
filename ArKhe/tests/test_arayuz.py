"""Derlenmiş yeni arayüz Node olmadan, yalnızca Python sunucusuyla açılmalı."""
import re
from pathlib import Path

from fastapi.testclient import TestClient

from ArKhe.sunucu import app

KAYNAK = Path(__file__).parents[2] / "frontend"


def test_ana_sayfa_ve_dosyalari_sunulur():
    istemci = TestClient(app)
    html = istemci.get("/").text
    assert 'id="root"' in html
    adresler = re.findall(r'(?:src|href)="(/[^"]+)"', html)
    assert any(a.endswith(".js") for a in adresler) and any(a.endswith(".css") for a in adresler)
    for adres in adresler:
        cevap = istemci.get(adres)
        assert cevap.status_code == 200
        if adres.endswith(".js"):
            assert cevap.headers["content-type"].startswith("text/javascript")


def test_eski_arayuz_calisir():
    assert "Görsel veya PDF seç" in TestClient(app).get("/eski").text


def test_sayfa_internetten_dosya_istemez():
    istemci = TestClient(app)
    html = istemci.get("/").text
    assert not re.findall(r'(?:src|href)="(?:https?:)?//', html)
    for adres in re.findall(r'href="(/assets/[^"]+\.css)"', html):
        assert "url(http" not in istemci.get(adres).text and "@import" not in istemci.get(adres).text


def test_yapay_zekaya_ekrandaki_gorsel_ve_renkler_gider():
    kod = (KAYNAK / "src" / "lib" / "api.ts").read_text(encoding="utf-8")
    assert "fetch(s.duzeltilmis)" in kod and "fetch(s.orijinal)" not in kod
    assert "s.renkler.map((r) => r.yeni || r)" in kod
    kaynaklar = "".join(p.read_text(encoding="utf-8") for p in (KAYNAK / "src").rglob("*.ts*"))
    assert "dangerouslySetInnerHTML" not in kaynaklar and "innerHTML" not in kaynaklar
