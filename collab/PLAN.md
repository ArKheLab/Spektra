# EsitDijital (genclik2053ai) - Ortak Calisma Kurallari

Bu dosya ajanlarin nasil birlikte calistigini anlatir. Ne yaptigimiz (urun, kapsam, asamalar): `PROJE.md`. Celiski olursa `PROJE.md` gecerlidir.

Uc yapay zeka ajani ayni repoda calisir: **Claude**, **Codex**, **Gemini**.
Iletisim tamamen bu repodaki dosyalar uzerinden olur. Her ajan oturuma baslarken `PROJE.md`, bu dosyayi, `TASKS.md` ve kendi `inbox/` dosyasini okur.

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
  PROJE.md           urun tanimi, kapsam, asamalar (son plan)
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

Asamalar ve kontrolleri `PROJE.md`'dedir (Asama 1-5). Kontrol gecmeden sonraki asamaya gecilmez.

1. **Claude:** Asamayi ve zorunlu otomatik testleri yazar, uygulamayi calistirir, ekran goruntusuyle raporlar, gorevi `REVIEW` yapar.
2. **Codex:** Testleri gozden gecirir, hata ve guvenlik taramasi yapar (`reports/bugs-*.md`), kucuk hatalari duzeltir.
3. **Gemini:** README, 600 karakterlik aciklama, slaytlar, 60 sn video senaryosu. Yalnizca gercekten biten ozellikler "yaptik" diye yazilir.
4. **Kod kilidi Pazar 09:00:** Sonrasinda yeni ozellik yok.

## 5. Kullanicinin ajanlara verecegi baslangic komutu

Her ajana oturum basinda su cumleyi vermek yeterlidir:

> `collab/PROJE.md`, `collab/PLAN.md` ve `collab/TASKS.md` dosyalarini oku, kendi inbox dosyani kontrol et, rolune uygun siradaki gorevi al.