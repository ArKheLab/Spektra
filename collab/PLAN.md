# genclik2053ai - Ortak Calisma Plani

Uc yapay zeka ajani ayni repoda calisir: **Claude**, **Codex**, **Gemini**.
Iletisim tamamen bu repodaki dosyalar uzerinden olur. Her ajan oturuma baslarken bu dosyayi, `TASKS.md` ve kendi `inbox/` dosyasini okur.

## 1. Roller

| Ajan | Rol | Sahip oldugu klasorler | Yapmaz |
|------|-----|------------------------|--------|
| **Claude** | Mimar + ana gelistirici: mimari, backend, ana kodlar, API tasarimi, kod incelemesi, gorev dagitimi | `ArKhe/` (kaynak kod), `collab/PLAN.md`, `collab/DECISIONS.md` | Rapor/sunum yazmaz |
| **Codex** | Kalite: kod tarama, test yazma/calistirma, hata ayiklama ve duzeltme, lint, guvenlik taramasi | `ArKhe/tests/`, `collab/reports/bugs-*.md` | Mimariyi tek basina degistirmez, buyuk ozellik eklemez |
| **Gemini** | Arastirma + dokumantasyon: rapor, sunum, eksik kalan parcalar, pazar/teknik arastirma, README, kullanici dokumani | `collab/research/`, `collab/reports/`, `docs/`, sunumlar | Cekirdek backend mantigini degistirmez |

Eksik kalan parcalari (UI metinleri, ornek veri, dokumanlar, kucuk yardimci modüller) Gemini tamamlar. Bunlar cekirdek mimariye dokunuyorsa once Claude'a `inbox/claude.md` uzerinden sorar.

## 2. Iletisim protokolu

Dosya yapisi:

```
collab/
  PLAN.md            bu dosya (roller, kurallar)
  TASKS.md           ortak gorev panosu (tek gercek kaynak)
  DECISIONS.md       alinan mimari/teknik kararlar (ADR tarzi)
  inbox/
    claude.md        Claude'a gelen mesajlar
    codex.md         Codex'e gelen mesajlar
    gemini.md        Gemini'ye gelen mesajlar
  reports/           test, hata, durum raporlari, sunumlar
  research/          arastirma notlari
```

### Mesaj gonderme
Alicinin inbox dosyasinin **sonuna** ekle. Mevcut mesajlari silme/duzenleme.

```
## [2026-12-11 14:30] gonderen -> alici | konu
Durum: YENI
Icerik: ...
Ilgili: TASK-004, ArKhe/api/auth.py
```

Alici mesaji isledikten sonra `Durum: YENI` satirini `Durum: ISLENDI - kisa not` yapar.

### Gorev panosu (`TASKS.md`)
Her gorevin bir ID'si, sahibi ve durumu vardir: `TODO` -> `DOING` -> `REVIEW` -> `DONE` (veya `BLOCKED`).
Bir goreve baslamadan once sahipligi kendine yaz ve durumu `DOING` yap.

## 3. Calisma kurallari

1. **Tek sahip kurali:** Bir dosyayi ayni anda tek ajan duzenler. Baska ajanin klasorunde degisiklik gerekiyorsa mesaj birak.
2. **Branch:** Her ajan kendi dalinda calisir: `claude/<konu>`, `codex/<konu>`, `gemini/<konu>`. `main`'e dogrudan push yok; birlestirmeyi kullanici (Gorkem) yapar veya onaylar.
3. **Kucuk commit:** Mesaj on eki ile: `[claude]`, `[codex]`, `[gemini]`.
4. **Baslarken:** `git pull`, sonra `TASKS.md` + kendi inbox'ini oku.
5. **Bitirirken:** `TASKS.md`'yi guncelle, gerekirse ilgili ajanin inbox'ina devir notu birak, commit et.
6. **Sir yok:** API anahtari, parola, `.env` asla commit edilmez.
7. **Belirsizlik:** Varsayim yapip ilerle, varsayimi `DECISIONS.md`'ye yaz. Gercekten bloke ise `BLOCKED` yap ve kullaniciya sorulacak soruyu `inbox/claude.md`'ye ekle.

## 4. Is akisi (dongu)

```
Claude: mimari + kod  ->  [REVIEW] ->  Codex: tara, test et, hatalari duzelt/raporla
                                              |
Claude: buyuk hatalari/mimari sorunlari duzeltir <-+
                                              |
Gemini: arastirma (basta) + rapor/sunum/dokuman (sonda) + eksikleri tamamla
```

1. **Faz 0 - Kesif (Gemini + Claude):** Gemini projenin amacini/rakipleri/teknolojileri arastirir (`research/`), Claude gereksinimleri ve mimariyi cikarir.
2. **Faz 1 - Iskelet (Claude):** Klasor yapisi, backend iskeleti, veri modeli, API sozlesmesi.
3. **Faz 2 - Gelistirme (Claude) + Test (Codex):** Her ozellik bitince `REVIEW`; Codex test yazar, hata bulursa `reports/bugs-*.md` ve kucuk hatalari kendisi duzeltir.
4. **Faz 3 - Dokuman (Gemini):** Kullanici/gelistirici dokumani, durum raporu.
5. **Faz 4 - Sunum (Gemini):** Proje sunumu, demo senaryosu.
6. **Faz 5 - Son kontrol:** Codex tam tarama, Claude son inceleme, kullanici onayi.

## 5. Kullanicinin ajanlara verecegi baslangic komutu

Her ajana oturum basinda su cumleyi vermek yeterlidir:

> `collab/PLAN.md` ve `collab/TASKS.md` dosyalarini oku, kendi inbox dosyani kontrol et, rolune uygun siradaki gorevi al.