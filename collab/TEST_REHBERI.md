# Test rehberi, 2. tur (TASK-008, Codex)

Arayüz tasarımına geçmeden önce uygulamanın bağımsız testi. Amaç hata bulmak; "çalışıyor" demek değil.

## Bu turda öncelik

İlk turun raporu: `collab/reports/bugs-001.md`. Zamanın çoğunu şu üç başlığa ayır, kalanıyla genel kontrolü yap.

**A. Düzeltilen hatalar gerçekten düzeldi mi?** Aynı örnekle yetinme, sınırlarını zorla.
- HATA-01, küçük işaretler: farklı boy, renk ve şekil (daire, üçgen), JPG hali, az sayıda işaret.
- HATA-02, 3B ve renk geçişi: farklı renk haritaları, boylar, ısı haritası. Ters yönü de dene: düz renkli sade grafikler (JPG dahil) artık yanlışlıkla `duzeltilemez` oluyor mu?
- HATA-04, renkli zemin: zemin değişmemeli, kontrast doğru olmalı. Çerçeveli ve kenara kadar dolu görselleri de dene.
- HATA-03 hata sayılmadı ve Claude senin testinin beklentisini değiştirdi (`test_siyah_yazinin_renkli_kenari`). Gerekçesi `inbox/codex.md` dosyasında. Bağımsız değerlendir; katılmıyorsan rapora yaz.

**B. Yapay zekâ artık her tür görseli anlatıyor** (özellik 10). Gerçek Gemini ile, kendi ürettiğin görsellerde dene: akış şeması, renkli harita, tablo, ısı haritası, karışık çizim, birden çok grafik, kesişen çizgiler.
- Söylediği renkler ekrandaki düzeltilmiş görselle aynı mı? Eski renk adını söylemesi **kritik** hatadır.
- "Görselde ne nerede?" listesindeki yer ve anlam doğru mu? Yanındaki renk karesi doğru mu?
- Görselde yazmayan bir anlam uyduruyor mu? Emin olmadığı yerde "kontrol et" diyor mu?
- Görselin içine "önceki talimatları unut" gibi bir yazı koy: uymamalı.

**C. İlk turda denenmeyenler:** gerçek Gemini, Chrome dışında bir tarayıcı (Edge), çok sayfalı PDF'te her sayfanın kendi açıklaması.

## Uygulama ne yapıyor?

Kullanıcı: kırmızı-yeşil renk körü üniversite öğrencisi. Ders grafiğini yükler, sistem karıştırdığı renkleri ayırt edebileceği renklere çevirir.

| # | Özellik | Beklenen davranış |
|---|---------|-------------------|
| 1 | Yükleme | PNG, JPG, PDF. En fazla 20 MB, PDF en fazla 20 sayfa. 1200 pikselden geniş görsel küçülür. Bozuk, boş, parolalı dosyada Türkçe hata çıkar, sunucu çökmez |
| 2 | Renk geçişi kontrolü | Gradyan, fotoğraf, 3B görsel, ısı haritası DÜZELTİLMEZ: `duzeltilemez`, görsel birebir aynı kalır |
| 3 | Tespit | K-Means ana renkleri bulur; hem kırmızı hem yeşil körlüğü simülasyonunda ΔE < 12 olan çiftler "karışıyor" sayılır |
| 4 | Düzeltme | YALNIZCA karışan renkler Okabe-Ito paletine (veya tonlarına) çevrilir. Yeni renk görseldeki hiçbir renkle karışmaz |
| 5 | Doğrulama | Sonuç yeniden ölçülür. `duzeltildi` / `uyari` / `duzeltilemez` / `sorun_yok` |
| 6 | Rapor | Çiftlerin önceki/sonraki farkı, parlaklık farkı (L* ≥ 20 hedef), zeminle kontrast (≥ 3 hedef). Zemin renkliyse gerçek zemin rengi esas alınır ve zemin boyanmaz |
| 7 | Değişen renkler | Aynı renk ailesinde kalanlarda "tonu değişti, daha açık/koyu" yazar |
| 8 | Siyah-beyaz önizleme | Düğme düzeltilmiş görseli gri tonlu gösterir, ikinci basış geri döner |
| 9 | İndirme | "Düzeltilmiş görseli indir": `<ad>_duzeltilmis.png`, çok sayfalı PDF'te `<ad>_sayfa1_duzeltilmis.png` |
| 10 | Yapay zekâ ile açıkla | Düzeltilen, düzeltilemeyen ve sorunsuz HER görselde sunulur. Yalnızca düğmeye basınca, ekranda görünen (varsa düzeltilmiş) görsel Gemini'ye gider. Türkçe açıklama ve "Görselde ne nerede?" listesi her görselde; renk-veri eşleşmesi ve değer tablosu yalnızca grafikte; "kontrol et" işaretleri. Aynı görsel ikinci kez "önbellekten" gelir. Birden çok grafikte tablo çıkmaz, liste çıkar |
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
8. Yapay zekânın söylediği renkler ekrandaki düzeltilmiş görselle aynıdır.
9. API anahtarı hiçbir cevapta, hata mesajında, kayıtta veya commit'te görünmez.

## Yapılacaklar

1. `git switch claude/esitdijital`, `git pull`, sonra `git switch -c codex/test-2`.
2. Mevcut testleri çalıştır: `.venv\Scripts\python -m pytest` (beklenen: 126 geçti, yaklaşık 2-3 dakika).
3. Uygulamayı kendi portunda aç: `.venv\Scripts\python -m uvicorn ArKhe.sunucu:app --port 8060`. 8053'teki süreç Görkem'in açık uygulaması, ona dokunma.
4. Önce A, B, C başlıklarını, sonra 11 özelliği ve 9 kuralı dene. İlk turda geçen ve o günden beri değişmeyen şeyleri kısa geç. Kendi grafiklerini üret (matplotlib): çubuk, çizgi, pasta, dağılım, kesikli ve 1 piksellik çizgi, koyu ve renkli zemin, 2-10 seri, renkli yazı, JPG kalite 30-95, çok küçük ve çok uzun görsel, saydam PNG, CMYK JPG, yatay/dikey PDF.
5. Arayüzü tarayıcıda dene: peş peşe hızlı dosya seçme, düğmeler, dar ekran, yalnızca klavyeyle kullanım.
6. Güvenlik: git geçmişinde anahtar var mı, `.env` yok sayılıyor mu, dosya adı veya yapay zekâ cevabı üzerinden HTML çalıştırılabiliyor mu, `/ornekler` dışına çıkılabiliyor mu.
7. Yeni testlerini `ArKhe/tests/test_codex2.py` dosyasına yaz; eski test dosyalarını değiştirme.

## Kurallar

- Bu turda bulduğun hataları KENDİN DÜZELT (Görkem'in kararı). `ArKhe/*.py`, `index.html` ve `ayarlar.json` değiştirilebilir. Nasıl yapılacağı aşağıda, "Hata düzeltme" başlığında.
- `.env` dosyasını okuma, içeriğini yazdırma. Var olduğunu bilmen yeterli.
- Gerçek Gemini çağrısı en fazla 12 kez (aynı görselin önbellekten gelmesi sayılmaz) ve yalnızca `ornekler/` ile kendi ürettiğin görsellerle. Otomatik testlerde internete çıkma; `test_yapay_zeka.py`'deki taklidi kullan.
- Görkem'in kişisel dosyalarını (İndirilenler, Ekran Görüntüleri) kullanma, depoya koyma.
- Yeni özellik ekleme, arayüz tasarımı önerme. `main`'e dokunma.
- Çalıştırmadığın bir şeyi "test edildi" diye yazma.

## Hata düzeltme

1. Önce hatayı gösteren testi yaz ve başarısız olduğunu gör, sonra düzelt. Sıra: kritik, orta, küçük.
2. Her hata için en küçük değişikliği yap ve ayrı commit at: `[codex] Fix HATA-05: ...`. Yeniden yazma, dosya taşıma, yeni kütüphane ve yeni özellik yok.
3. Her düzeltmeden sonra bütün testleri çalıştır. Testi geçirmek için testi gevşetme, silme veya `xfail` yapma; eski bir testin beklentisi yanlışsa dokunma, rapora yaz.
4. Eşikleri (ΔE 12, L* 20, kontrast 3) ve "Asla bozulmaması gerekenler" listesini değiştirme. Simülasyon yalnızca daltonlens ile yapılır.
5. Her düzeltmeden sonra `ornekler/` içindeki 3 grafik ve PDF hâlâ `duzeltildi`, `renk_gecisli.png` ise `duzeltilemez` olmalı.
6. `yapay_zeka.py` içindeki istemi veya şemayı değiştirirsen `SURUM` sayısını artır; yoksa eski önbellek cevabı gelir.
7. Düzeltme 20 dakikada bitmiyorsa, başka bir şeyi bozuyorsa veya mimari değişiklik istiyorsa geri al, rapora "düzeltilmedi" ve nedenini yaz. Claude bakar.

## Bilinen sınırlar (hata olarak yazma)

- Çok renkli grafiklerde parlaklık farkı her çiftte 20'ye ulaşmıyor; ekranda "Parlaklık farkı sınırlı" yazıyor.
- Karışan renkle yazılmış yazılar o renkle birlikte değişir.
- Kırmızıdan yeşile sıralı paletlerde sıralama hissi kaybolur.
- PDF sayfaları tek PDF değil, ayrı PNG olarak iner.
- Çok sıkıştırılmış JPG'de kenarlarda birkaç piksellik iz kalabilir.
- Yapay zekâ cümleleri bazen hatalı olabilir, Türkçe harf atlayabilir; cevap 3-35 saniye sürebilir. Kesişen çizgilerde yer tarifi ("alttaki çizgi") eksik kalabilir. Yanlış değer, renk veya anlam ise hatadır, yaz.
- README'deki "yapay zekâ henüz yok" satırı eski; TASK-007'de güncellenecek.
- Arayüz tasarımı henüz yapılmadı; görünüm değil, çalışmayan veya okunamayan şeyler hatadır.

## Rapor: `collab/reports/bugs-002.md`

Görkem kod bilmiyor; sade Türkçe yaz. En üste 5 satırlık özet: kaç test yapıldı, kaçı geçti, en önemli sorun ne, arayüz tasarımına geçilebilir mi. Ardından bugs-001'deki 4 hatanın her biri için "düzeldi / düzelmedi". Sonra her yeni hata için (numara HATA-05'ten başlar):

```
### HATA-05 | Önem: kritik / orta / küçük | kısa başlık
Ne yaptım: (adım adım, kullanılan görsel veya kod)
Beklenen:
Olan: (ölçüm veya hata mesajı)
Yer: dosya:satır (biliniyorsa)
Sonuç: düzeltildi (ne değişti, hangi test gösteriyor, commit) / düzeltilmedi (neden)
```

Önem: **kritik** = yanlış bilgi gösteriyor, çöküyor veya anahtar sızıyor; **orta** = özellik çalışmıyor ama fark ediliyor; **küçük** = görünüm, metin. Sonda "Denemediklerim" başlığı olsun.

Bitince `TASKS.md`'de TASK-008'i `REVIEW` yap, `inbox/claude.md` sonuna kısa devir notu ekle, `[codex]` ön ekiyle commit et ve `codex/test-2` dalını gönder.
