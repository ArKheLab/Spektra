# Test rehberi (TASK-006, Codex)

Arayüz tasarımına geçmeden önce uygulamanın bağımsız testi. Amaç hata bulmak; "çalışıyor" demek değil.

## Uygulama ne yapıyor?

Kullanıcı: kırmızı-yeşil renk körü üniversite öğrencisi. Ders grafiğini yükler, sistem karıştırdığı renkleri ayırt edebileceği renklere çevirir.

| # | Özellik | Beklenen davranış |
|---|---------|-------------------|
| 1 | Yükleme | PNG, JPG, PDF. En fazla 20 MB, PDF en fazla 20 sayfa. 1200 pikselden geniş görsel küçülür. Bozuk, boş, parolalı dosyada Türkçe hata çıkar, sunucu çökmez |
| 2 | Renk geçişi kontrolü | Gradyan, fotoğraf, 3B görsel DÜZELTİLMEZ: `duzeltilemez`, görsel birebir aynı kalır |
| 3 | Tespit | K-Means ana renkleri bulur; hem kırmızı hem yeşil körlüğü simülasyonunda ΔE < 12 olan çiftler "karışıyor" sayılır |
| 4 | Düzeltme | YALNIZCA karışan renkler Okabe-Ito paletine (veya tonlarına) çevrilir. Yeni renk görseldeki hiçbir renkle karışmaz |
| 5 | Doğrulama | Sonuç yeniden ölçülür. `duzeltildi` / `uyari` / `duzeltilemez` / `sorun_yok` |
| 6 | Rapor | Çiftlerin önceki/sonraki farkı, parlaklık farkı (L* ≥ 20 hedef), zeminle kontrast (≥ 3 hedef) |
| 7 | Değişen renkler | Aynı renk ailesinde kalanlarda "tonu değişti, daha açık/koyu" yazar |
| 8 | Siyah-beyaz önizleme | Düğme düzeltilmiş görseli gri tonlu gösterir, ikinci basış geri döner |
| 9 | İndirme | "Düzeltilmiş görseli indir": `<ad>_duzeltilmis.png`, çok sayfalı PDF'te `<ad>_sayfa1_duzeltilmis.png` |
| 10 | Yapay zekâ ile açıkla | Yalnızca düğmeye basınca görsel Gemini'ye gider. Türkçe açıklama, renk-veri eşleşmesi, değer tablosu, "kontrol et" işaretleri. Aynı görsel ikinci kez "önbellekten" gelir. Birden çok grafikte tablo çıkmaz |
| 11 | Yapay zekâ yoksa | "Yapay zekâ şu an kullanılamıyor" yazar, renk düzeltmesi çalışmaya devam eder |

Kod: `ArKhe/goruntu.py` (dosya açma), `simulasyon.py` (daltonlens), `tespit.py` (K-Means, ölçüm), `duzeltme.py` (renk seçimi, boyama, rapor), `yapay_zeka.py` (Gemini, önbellek), `sunucu.py` (API), `index.html` (arayüz). API: `POST /api/yukle` (alan: `dosya`), `POST /api/acikla` (alanlar: `dosya`, `renkler` JSON).

## Asla bozulmaması gerekenler (en önemli testler)

1. Beyaz, siyah, gri pikseller değişmez.
2. Karışmayan renkler değişmez.
3. Siyah yazılar ve sayılar, ekran yumuşatmasından gelen renkli kenarları dahil, değişmez.
4. Aynı kaynak renk her yerde aynı yeni renge gider (grafik ile lejant tutarlı).
5. `duzeltildi` deniyorsa renkler gerçekten ayrışmıştır. Yanlış "düzeltildi" en ağır hatadır.
6. Simülasyon ekranda gösterilmez.
7. Yüklemek tek başına dışarıya hiçbir şey göndermez.
8. API anahtarı hiçbir cevapta, hata mesajında, kayıtta veya commit'te görünmez.

## Yapılacaklar

1. `git switch claude/esitdijital`, `git pull`, sonra `git switch -c codex/test`.
2. Mevcut testleri çalıştır: `.venv\Scripts\python -m pytest` (beklenen: 73 geçti, yaklaşık 1,5 dakika).
3. Uygulamayı kendi portunda aç: `.venv\Scripts\python -m uvicorn ArKhe.sunucu:app --port 8060`. 8053'teki süreç Görkem'in açık uygulaması, ona dokunma.
4. Yukarıdaki 11 özelliği ve 8 kuralı dene. Kendi grafiklerini üret (matplotlib): çubuk, çizgi, pasta, dağılım, kesikli ve 1 piksellik çizgi, koyu ve renkli zemin, 2-10 seri, renkli yazı, JPG kalite 30-95, çok küçük ve çok uzun görsel, saydam PNG, CMYK JPG, yatay/dikey PDF.
5. Arayüzü tarayıcıda dene: peş peşe hızlı dosya seçme, düğmeler, dar ekran, yalnızca klavyeyle kullanım.
6. Güvenlik: git geçmişinde anahtar var mı, `.env` yok sayılıyor mu, dosya adı veya yapay zekâ cevabı üzerinden HTML çalıştırılabiliyor mu, `/ornekler` dışına çıkılabiliyor mu.
7. Yeni testlerini `ArKhe/tests/test_codex.py` dosyasına yaz.

## Kurallar

- Uygulama kodunu (`ArKhe/*.py`, `index.html`, `ayarlar.json`) DEĞİŞTİRME; hatayı raporla, Claude düzeltir. (Bu turda PLAN.md'deki "küçük hataları düzeltir" maddesi geçerli değil.)
- `.env` dosyasını okuma, içeriğini yazdırma. Var olduğunu bilmen yeterli.
- Gerçek Gemini çağrısı en fazla 5 kez ve yalnızca `ornekler/` ile kendi ürettiğin görsellerle. Otomatik testlerde internete çıkma; `test_yapay_zeka.py`'deki taklidi kullan.
- Görkem'in kişisel dosyalarını (İndirilenler, Ekran Görüntüleri) kullanma, depoya koyma.
- Yeni özellik ekleme, arayüz tasarımı önerme. `main`'e dokunma.
- Çalıştırmadığın bir şeyi "test edildi" diye yazma.

## Bilinen sınırlar (hata olarak yazma)

- Çok renkli grafiklerde parlaklık farkı her çiftte 20'ye ulaşmıyor; ekranda "Parlaklık farkı sınırlı" yazıyor.
- Karışan renkle yazılmış yazılar o renkle birlikte değişir.
- Kırmızıdan yeşile sıralı paletlerde sıralama hissi kaybolur.
- PDF sayfaları tek PDF değil, ayrı PNG olarak iner.
- Çok sıkıştırılmış JPG'de kenarlarda birkaç piksellik iz kalabilir.
- Yapay zekâ cümleleri bazen hatalı olabilir, Türkçe harf atlayabilir; cevap 3-35 saniye sürebilir.
- README'deki "yapay zekâ henüz yok" satırı eski; TASK-007'de güncellenecek.

## Rapor: `collab/reports/bugs-001.md`

Görkem kod bilmiyor; sade Türkçe yaz. En üste 5 satırlık özet: kaç test yapıldı, kaçı geçti, en önemli sorun ne, arayüz tasarımına geçilebilir mi. Sonra her hata için:

```
### HATA-01 | Önem: kritik / orta / küçük | kısa başlık
Ne yaptım: (adım adım, kullanılan görsel veya kod)
Beklenen:
Olan: (ölçüm veya hata mesajı)
Yer: dosya:satır (biliniyorsa)
```

Önem: **kritik** = yanlış bilgi gösteriyor, çöküyor veya anahtar sızıyor; **orta** = özellik çalışmıyor ama fark ediliyor; **küçük** = görünüm, metin. Sonda "Denemediklerim" başlığı olsun.

Bitince `TASKS.md`'de TASK-006'yı `REVIEW` yap, `inbox/claude.md` sonuna kısa devir notu ekle, `[codex]` ön ekiyle commit et ve `codex/test` dalını gönder.
