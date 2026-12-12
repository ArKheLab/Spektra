# TASK-006 bağımsız test raporu

- Test edilen sürüm `5c6f31a`, dal `codex/test`, yerel adres `127.0.0.1:8060`.
- 118 kontrolün 114'ü geçti. Mevcut otomatik testler 73/73, yeni otomatik testler 30/34, tarayıcı kontrolleri 11/11. Dört yeni test doğrulanan hatalar nedeniyle beklenen başarısızlık olarak işaretli.
- 4 hata bulundu. Üçü kritik, biri orta önemde.
- En önemli hata, iki küçük renkli işaret hâlâ karışırken uygulamanın “düzeltildi” demesi.
- Tasarıma geçilmemeli. Önce kritik hatalar düzeltilmeli ve aynı örnekler yeniden denenmeli.

## Hatalar

Her hatanın örnek görseli test sırasında üretilir. Belirtilen test adını `.venv\Scripts\python -m pytest ArKhe/tests/test_codex.py -k TEST_ADI --runxfail -q` komutunda kullanarak tek başına tekrar çalıştırabilirsiniz.

### HATA-01 | Önem: kritik | Küçük işaretler karışırken başarı mesajı çıkıyor

**Ne yaptım:** Beyaz zeminde kırmızı, yeşil ve mavi bloklar olan bir PNG hazırladım. Üstüne 8×8 piksellik iki işaret koydum. Renkleri `#005adc` ve `#5a3cdc`. Dosyayı yükledim ve çıktıda iki işaretin ortasındaki pikselleri yeniden ölçtüm. Test adı `test_kucuk_isaretler_duzeltildi_durumunda_ayrismali`.

**Beklenen:** İşaretler ayrışmalı veya uygulama hâlâ karışan renkler olduğunu söylemeli.

**Olan:** Uygulama “Karışan renkler düzeltildi ve diğer renklerle karışmadığı ölçüldü” dedi. İki işaretin rengi aynı kaldı. Aralarındaki renk farkı (ΔE) önce de sonra da 1,7. Uygulamanın ayrışma eşiği 12.

**Yer:** `ArKhe/duzeltme.py:299` ve `ArKhe/duzeltme.py:350`. Son ölçüm, tespitte bulunan renk gruplarına dayanıyor.

### HATA-02 | Önem: kritik | Renk geçişli 3B grafik yeniden boyanıyor

**Ne yaptım:** Matplotlib ile mor, mavi, yeşil ve sarı arasında renk geçişi olan 270×270 piksellik bir 3B yüzey grafiği hazırladım. PNG'yi yükledim ve iki görüntüyü piksel piksel karşılaştırdım. Test adı `test_gecisli_gorsel_degismez[3b]`.

**Beklenen:** Türkçe renk geçişi uyarısı çıkmalı ve orijinal görüntü aynen kalmalı.

**Olan:** Uygulama “düzeltildi” dedi ve 9.459 pikseli boyadı. Yüzeyin yüksekliğini anlatan renk geçişi değişti. Aynı deneyde düz gradyan ve fotoğraf aynen kaldı.

**Yer:** `ArKhe/duzeltme.py:292`, geçiş ölçümü `ArKhe/tespit.py:65`.

### HATA-03 | Önem: orta | Siyah rakamın renkli kenarı değişiyor

**Ne yaptım:** Kırmızı bloğun üzerine siyah bir 7 çizdim. Siyah yazının renkli ekran yumuşatmasını temsil etmek için bitişiğine bir piksellik koyu kırmızımsı bir kenar ekledim. PNG'yi yükleyip rakamın kenarını karşılaştırdım. Test adı `test_siyah_yazinin_renkli_kenari`.

**Beklenen:** Siyah rakam ve kenarları piksel piksel aynı kalmalı.

**Olan:** Siyah çizginin 240 pikseli korundu. Renkli kenarın 65 pikselinin tamamı kırmızı blokla birlikte yeniden boyandı. Kenar rengi `#8b2226` iken `#8a470b` oldu.

**Yer:** `ArKhe/tespit.py:181` ve `ArKhe/duzeltme.py:338`.

### HATA-04 | Önem: kritik | Kontrast raporu renkli zemin için yanlış sayı veriyor

**Ne yaptım:** Arka planı koyu mor (`#3b2252`) olan üç renkli bir grafik hazırladım. Ayrıca küçük bir gri çizgi ekledim. PNG'yi yükledim ve düzeltilmiş açık mavi bloğun kontrastını görüntünün gerçek arka planına göre hesapladım. Test adı `test_renkli_zeminde_gercek_kontrast`.

**Beklenen:** Rapor koyu mor zemini esas almalı. Açık mavi bloğun kontrastı 5,9 ve yeterli görünmeli.

**Olan:** Rapor zemini gri kabul etti. Açık maviye 1,6 yazıp düşük kontrast uyarısı verdi. Kiremit rengi için de 3,5 yerine 1,0 gösterdi.

**Yer:** `ArKhe/duzeltme.py:115` ve `ArKhe/duzeltme.py:257`.

## Rehberdeki 11 özellik

| # | Deneme ve sonuç |
|---|---|
| 1 | PNG, üç JPEG kalitesi (30, 65, 95), saydam PNG, CMYK JPEG ve yatay/dikey PDF açıldı. 1×1, 4×3500 ve 2200×120 piksel denendi. Boş dosya, bozuk PNG ve PDF, parolalı PDF, 21 sayfa ve 20 MB üstü için Türkçe hata geldi. Tam 20 sayfa ve tam 20 MB kabul edildi. Ardından ana sayfa cevap verdi. |
| 2 | Gradyan ve fotoğraf değişmedi. 3B grafikte HATA-02 görüldü. |
| 3 | Çubuk, çizgi, pasta, dağılım, kesikli çizgi ve 1 piksellik çizgiyle 2–10 seri denendi. Kırmızı-yeşil örneğinde iki renk körlüğü türü için yeniden ölçüm yapıldı. Küçük işaretler HATA-01'de kaçtı. |
| 4 | Düz renkli örnekte karışan seri renkleri değişti. Mavi seri korundu. Koyu ve renkli zeminler denendi. Yazı kenarı HATA-03'te boyandı. |
| 5 | Dört sonuç durumu kontrol edildi. Mevcut testte zorla aynı hedef renge gönderilen çift “uyarı” verdi. Gerçek küçük işaret örneğinde başarı mesajı hatalıydı (HATA-01). |
| 6 | Renk farkı önce 5,0, sonra 55,7 olarak ölçüldü. Parlaklık ve kontrast eşikleri kontrol edildi. Renkli zeminde yanlış sayı çıktı (HATA-04). |
| 7 | Değişen renkler listesi ve daha açık/koyu ton metinleri kontrol edildi. 3B denemesinde de “tonu değişti, daha koyu” üretildi, fakat o görselin hiç boyanmaması gerekirdi. |
| 8 | Chrome'da siyah-beyaz düğmesi yalnızca sağdaki görseli değiştirdi. İkinci basış ilk renkli görüntüyü geri getirdi. |
| 9 | PNG dosyası doğru adla indi ve içeriği ekrandaki düzeltilmiş PNG ile aynıydı. Örnek PDF'te iki sayfanın indirme adı doğruydu. İlk sayfa `ders_notu_sayfa1_duzeltilmis.png` olarak indi. |
| 10 | Tarayıcıda taklit yanıtla Türkçe açıklama, renk-seri eşleşmesi, tablo ve “kontrol et” işareti görüldü. Taklit önbellek yanıtında etiket çıktı. İki grafik yanıtında tablo çıkmadı. Mevcut otomatik test aynı görsel ikinci kez sorulunca yeni Gemini isteği oluşmadığını denetledi. |
| 11 | Taklit kesintide “Yapay zekâ şu an kullanılamıyor” yazdı. Düzeltilmiş görselin indirme bağlantısı ve içeriği aynı kaldı. |

## Rehberdeki 8 kural

1. Gri, beyaz ve siyah pikseller düz renkli örnekte aynı kaldı.
2. Karışmayan mavi blok ve aynı renkteki küçük lejant kutusu aynı kaldı.
3. Siyah rakamın renkli kenarı değişti (HATA-03).
4. Düz renkli örnekte her kırmızı ve yeşil kaynak pikseli, çubukta ve lejantta kendi tek hedef rengine gitti.
5. “Düzeltildi” mesajı küçük işaretli örnekte yanlış çıktı (HATA-01).
6. Chrome'da sonuçta yalnız orijinal ve düzeltilmiş görüntü göründü. Simülasyon için ayrı görüntü çıkmadı.
7. Chrome ağ kaydında yükleme tek başına açıklama isteği veya harici istek üretmedi. Mevcut sunucu testinde de yükleme sırasında taklit Gemini'ye istek gitmedi.
8. Mevcut taklit Gemini testlerinde sahte anahtar hata cevabına girmedi. Git'in bildiği geçmişte `.env` kaydı ve bilinen anahtar biçimlerine uyan satır bulunmadı. Git, kökte ve `ArKhe/` altındaki `.env` yolunu yok sayıyor.

## Tarayıcı ve güvenlik

Chrome'da 11 kontrol geçti. Hızlı seçimde son görsel ekranda kaldı. 320 piksel genişliğinde paneller alt alta geldi ve yatay taşma görülmedi. Tab ve Boşluk tuşlarıyla örnek açıldı ve önizleme değiştirildi. Taklit yapay zekâ yanıtındaki zararsız HTML görünümlü başlık ekranda düz metin kaldı.

Örnek klasöründe mevcut bir dosyanın 200, eksik bir dosyanın 404 döndüğü görüldü. Kod incelemesinde örneklerin tek dizinle sunulduğu ve kurulu dosya sunucusunun çözümlenmiş yolu bu dizine göre denetlediği görüldü. Dosya adı ekrana metin olarak, yapay zekâ metinleri de metin düğümleri olarak ekleniyor.

## Denemediklerim

- Gerçek Gemini çağrısı, modelin gerçek okuma doğruluğu ve gerçek anahtarın servis günlüklerindeki davranışı. Yapay zekâ kontrollerinde taklit kullanıldı.
- Çalıştırılabilir HTML girdileri ve örnek klasörünün dışına çıkma girişimleri. Bu kısım kod incelemesi ve zararsız kontrollerle sınırlı kaldı.
- Başka tarayıcılar, ekran okuyucu ve fiziksel telefon.
