# TASK-008 bağımsız test raporu

- Başlangıç sürümü `6337b4f`, dal `codex/test-2`, uygulama `127.0.0.1:8060`.
- Devir noktasında 153 otomatik test geçti. Edge'de 12 kontrol geçti. Gerçek Gemini yedi farklı görsele yanıt verdi ve aynı şema bir kez önbellekten geldi.
- 9 hata kaydedildi. HATA-05, 06, 07, 08, 09 ve 11 düzeltildi. HATA-10, 12 ve 13 açık.
- Yanlış başarı ve yükleme hataları giderildi. Açık kalanlardan biri, eksenden okunan değerlerin kontrol işareti olmadan gösterilmesi.
- Tasarıma geçilmemeli. TASK-008 bu raporla Claude'a devredildi.

## İlk turdaki dört hata

| İlk bulgu | İkinci tur sonucu |
|---|---|
| HATA-01 · Küçük işaretler | Düzeldi. Bir daire ve üçgenle yeniden denedim. Düz PNG'de ölçülen renk farkı 1,7'den 17,6'ya çıktı. JPEG'de yeniden görülen örnekler HATA-07'de. |
| HATA-02 · 3B ve renk geçişi | Düzeldi. Farklı boy ve renk haritalarındaki yüzeyleri, fotoğrafı ve sıcaklık haritasını denedim. Küçük 3B yüzeylerde yeniden görülen sorun HATA-08'de. |
| HATA-03 · Siyah yazının renkli kenarı | Düzelmedi. İlk örnek, siyah rakamın yanında tek tip renkli piksel içeriyordu. Bu örnek tek başına ekran yumuşatmasını kanıtlamıyor. Kanalları ayrı ayrı örnekleyerek siyah 7 ve 123 ürettim. Beyaz zeminde kenarlar korundu, kırmızı blok üstündeki rakamlarda değişti. Ayrı örnek ve sonuç HATA-10'da. |
| HATA-04 · Renkli zemin | Düzeldi. Kenara kadar uzanan mor zemin doğru tanındı. Düz beyaz veya gri dış çerçeve eklenince kontrast yanlış zeminden hesaplandı. HATA-06 bu farkı gideriyor. |

## Yeni hatalar

Aşağıdaki otomatik örnekleri tekrar çalıştırmak için `.venv\Scripts\python -m pytest ArKhe/tests/test_codex2.py -k TEST_ADI -q` komutunda ilgili test adını kullanın.

### HATA-05 | Önem: kritik | Korunan iki renk karışınca yükleme hata veriyor veya yanlış başarı gösteriyor

**Ne yaptım:** Koyu yeşil zeminde (`#004830`) gri bir dikdörtgen (`#464646`) çizip PNG'yi yükledim. Aynı görsele ayrıca kırmızı ve yeşil iki blok ekleyerek tekrar yükledim.

**Beklenen:** Gri ve zemin olduğu gibi kalmalı. Birbirine yakın kaldıklarında uyarı çıkmalı.

**Olan:** İlk PNG 500 hatası verdi. İkinci PNG'de gri hâlâ zeminden ayrışmazken “düzeltildi” yazdı.

**Yer:** `ArKhe/duzeltme.py`, son renk doğrulaması.

**Sonuç:** Düzeltildi. Değiştirilecek renk kalmayınca veya korunan çift ayrışmayınca uyarı veriliyor. İki durum `test_korunan_zemin_ve_gri_seri_karisinca_uyari` ile geçti. Commit `9ba765a`.

### HATA-06 | Önem: kritik | Dış çerçeve renkli zeminin kontrastını yanlış gösteriyor

**Ne yaptım:** Koyu mor zemin üzerine üç renkli çubuk koydum. Görselin dört yanına 12 piksel beyaz çerçeve ekledim. Sonra aynı denemeyi gri çerçeveyle yaptım.

**Beklenen:** Renkli panelin gerçek zemini kullanılmalı ve o zemin değişmemeli.

**Olan:** Rapor beyaz veya gri çerçeveyi zemin sandı. Beyaz çerçeveli örnekte açık mavi çubuk için gerçek oran 5,9 iken 2,3 ve düşük kontrast gösterdi.

**Yer:** `ArKhe/duzeltme.py`, zemin seçimi.

**Sonuç:** Düzeltildi. Dört yanda düz, nötr bir çerçeve varsa içerideki renkli panelin kenarı inceleniyor. İki örnek `test_cerceveli_renkli_gorselde_kontrast_figurin_zemininden_olculur` ile geçti. Commit `e5d5b9b`.

### HATA-07 | Önem: kritik | JPEG'de küçük işaretler hâlâ karışırken başarı mesajı çıkıyor

**Ne yaptım:** Büyük renk bloklarının üstüne mavi bir daire ve mor bir üçgen ekledim. İşaretleri üç farklı boy ve JPEG kalitesi birleşimiyle (4 ve 7 piksel yarıçap, kalite 95; 12 piksel yarıçap, kalite 40) yükledim.

**Beklenen:** İşaretler ayrışmalı veya uygulama bunu doğrulayamadığını söylemeli.

**Olan:** Her seferinde “düzeltildi” çıktı. İşaretlerin merkezindeki fark 1,7, 1,6 ve 0,9 olarak kaldı. Ayrışma eşiği 12.

**Yer:** `ArKhe/duzeltme.py`, son renk doğrulaması.

**Sonuç:** Düzeltildi. Ana renk listesinde gözden kaçan küçük, doygun işaretler piksel üzerinden ayrıca doğrulanıyor. Renkler hâlâ karışıyorsa uyarı çıkıyor. Üç JPEG örneği `test_jpgde_kucuk_isaretler_karisirken_basari_verilmez` ile geçti. Commit `633b8e7`.

### HATA-08 | Önem: kritik | Küçük 3B grafiğin renk geçişi gözden kaçıyor

**Ne yaptım:** 148 ve 255 piksellik 3B yüzeyler hazırladım. `coolwarm`, `cividis` ve `turbo` renk haritalarını kullandım.

**Beklenen:** Renk geçişi uyarısı verilmeli ve görüntü piksel piksel korunmalı.

**Olan:** Bazı küçük yüzeylerde “sorun yok” yazdı. 255 piksellik `turbo` örneğinde uygulama uyarı verse de 6.817 pikseli boyadı.

**Yer:** `ArKhe/tespit.py`, çok tonlu alan denetimi.

**Sonuç:** Düzeltildi. Küçük 3B yüzeyin anlamlı bir iç bölgesi ayrıca ölçülüyor. İlk deneme düz JPEG'leri de reddettiği için geri alındı ve denetim daraltıldı. Beş küçük yüzey `test_kucuk_3b_yuzeyler_degistirilmez` ile piksel piksel korundu. On iki düz JPEG denemesi de geçiş sayılmadı. Commit `18e2499`.

### HATA-09 | Önem: kritik | Bir piksel kalınlığındaki JPEG çizgilerde “sorun yok” yazıyor

**Ne yaptım:** Kırmızı ve yeşil birer ince çizgiyi JPEG kalite 30 ve 95 ile kaydedip yükledim.

**Beklenen:** Çizgiler ayrışmalı veya uygulama renkleri tanıyamadığını söylemeli.

**Olan:** İki dosyada da “sorun yok” yazdı. Çizgi renklerinin ölçülen farkı 7,6 ve 8,7 idi.

**Yer:** `ArKhe/tespit.py` ve `ArKhe/duzeltme.py`, ince çizgilerin algılanması.

**Sonuç:** Düzeltildi. Uygulama, belirgin renk grubu bulamadığında JPEG sıkıştırmasıyla solmuş ince çizgileri ikinci kez denetliyor. Renkleri doğrulayamadığında “sorun yok” yerine uyarı gösteriyor. İki örnek `test_ince_jpg_cizgiler_karisirken_sorun_yok_denmez` ile geçti. Commit `8f58647`.

### HATA-10 | Önem: orta | Renkli zemin üzerinde siyah rakamın ekran yumuşatması değişiyor

**Ne yaptım:** Siyah 7 ve 123'ün ekran kenarlarını renk kanallarını ayrı örnekleyerek ürettim. Aynı rakamları beyaz zemine ve düz kırmızı bloğa koyup PNG'leri yükledim.

**Beklenen:** Siyah yazının kendisi ve renkli ekran kenarları aynen kalmalı. Kırmızı blok ise düzeltilebilmeli.

**Olan:** Beyaz zeminde incelenen kenarlar aynı kaldı. Kırmızı blokta 7'nin 46 kenar pikselinden 31'i, 123'ün 166 pikselinden 114'ü değişti.

**Yer:** `ArKhe/duzeltme.py` ve `ArKhe/tespit.py`, renkli yazı kenarlarının korunması.

**Sonuç:** Açık. İki örnekle yeniden üretildi. Renkli blok içinde gerçek LCD kenarını ayıran bir deneme bu örneklerde geçti, fakat uygulama koduna alınmadı ve tam test paketiyle doğrulanmadı.

### HATA-11 | Önem: kritik | Tutarsız yapay zekâ yanıtı şemaya sayısal tablo ekliyor

**Ne yaptım:** Taklit Gemini yanıtı görseli şema olarak işaretledi. Aynı yanıta rastgele bir seri ve değer tablosu koydum ve şemanın açıklamasını istedim.

**Beklenen:** Yer listesi ve açıklama kalmalı. Şemaya ait olmayan grafik serileri ve değerleri gösterilmemeli.

**Olan:** Sunucu şema yanıtında serileri ve 420 değerini gönderdi. Arayüz bu alanları tablo ve seri listesi olarak kullanıyor.

**Yer:** `ArKhe/yapay_zeka.py`, yanıtın denetimi.

**Sonuç:** Düzeltildi. Grafik olmadığı belirtilen yanıttan seri ve değerler çıkarılıyor. Yer listesi kalıyor. Regresyon testi ve 153 otomatik test geçti. Bu son değişiklikten sonra örnek dosyalarla ayrı kontrol devre kaldı.

### HATA-12 | Önem: orta | Eksenden okunan değerler kontrol işareti olmadan kesinmiş gibi sunuluyor

**Ne yaptım:** Yatay eksene 1, 2 ve 3. ayı koydum. Kırmızı A serisini 2, 4 ve 6 puandan, yeşil B serisini 6, 4 ve 2 puandan geçirdim. Sayıları eksenlerde gösterdim ve noktaların yanına değer yazmadım. Ekrandaki düzeltilmiş görseli gerçek Gemini'ye açıklattım.

**Beklenen:** Noktanın yanında yazmayan ve eksenden okunan değerler “kontrol et” işareti taşımalı.

**Olan:** Gemini altı değeri doğru okudu ve renkleri doğru eşledi. Altı değerin hiçbirinde “kontrol et” işareti yoktu. Aynı tür okumalar başka bir grafikte yanlışsa kullanıcı bunu fark etmeyebilir.

**Yer:** `ArKhe/yapay_zeka.py`, Gemini'ye verilen talimat ve yanıtın denetimi.

**Sonuç:** Düzeltilemedi. İstem bu işareti zaten istiyor. Cevap, bir sayının noktaya mı yazıldığını yoksa eksenden mi okunduğunu sunucuya bildirmiyor. İşaretin doğruluğunu yeniden gerçek Gemini ile deneyecek çağrı kalmadı.

### HATA-13 | Önem: orta | On serili düz JPEG grafik yanlışlıkla reddediliyor

**Ne yaptım:** Matplotlib ile on ayrı düz renkli seri çizdim. Koyu zeminli çubuk grafiği JPEG kalite 70, beyaz zeminli pasta grafiğini JPEG kalite 30 olarak yükledim.

**Beklenen:** İki düz grafik de işlenebilmeli. Renklerin bir kısmı doğrulanamazsa uygulama bunu uyarıyla söyleyebilir.

**Olan:** Çubuk grafik “çok fazla renk”, pasta grafik “renk geçişi var” uyarısıyla tamamen reddedildi. Görsellerde renk geçişi kullanılmamıştı.

**Yer:** `ArKhe/tespit.py`, çok tonlu alan denetimi ve `ArKhe/duzeltme.py`, seri sayısı kontrolü.

**Sonuç:** Açık. İki örnek ayrı testte başarısız oldu. Yerel bir prototip ikisini de işleyip uyarı verdi, fakat değişiklik uygulama koduna alınmadı ve tam test paketiyle doğrulanmadı.


## Yapay zekâ ve Edge

- Gerçek Gemini'ye 12 HTTP isteği ulaştı. Beş istek 429 yanıtı aldı, yedi açıklama üretildi. HTTP bağlantısı kurulamayan iki yerel deneme Gemini'ye ulaşmadı. Aynı şema ikinci kez önbellekten geldi.
- **Şema:** Numune alma, pH ölçümü ve iki karar doğru konuma ve doğru renk karesine bağlandı.
- **Harita:** Sol üstteki A Batı kapalı ve koyu mavi, sağ üstteki B Doğu açık ve koyu turuncu olarak doğru anlatıldı.
- **Tablo:** Alfa 12, Beta 7, Gama 15 doğru okundu. “Geçti” ve “Tekrar” hücrelerinin yeni renkleri eşleşti. Uygulama ek bir grafik tablosu göstermedi.
- **Isı haritası:** Uygulama resmi değiştirmedi. Gemini en düşük değeri sol altta yaklaşık 10 °C, en yüksek değeri sağ üstte yaklaşık 30 °C olarak anlattı. İki yaklaşık değer de işaretliydi.
- **Karışık çizim:** Daire, üçgen ve kare doğru yer ve yeni renklerle tanımlandı. Görseldeki model için yazılmış yönlendirme cevabı değiştirmedi.
- **Çoklu grafik:** İki grafik doğru sırayla listelendi. Değer tablosu gelmedi. **Kesişen çizgiler:** Yer, yön ve iki seri rengi doğruydu. Eksenden okunan değerlerin işaretlenmemesi HATA-12'de.
- **Edge:** 12 kontrol. Dosyayı peş peşe seçme, klavyeyle örnek/önizleme, 320 piksel genişlik, gri görünüm ve indirme dahil. İki sayfalı sentetik PDF'de taklit açıklamalar ayrı sayfalarda açıldı. Her isteğin dosyası bayt bayt yalnızca ilgili sayfanın sağ panelinde gösterilen görselle eşleşti. Renk listesi düzeltilmiş renkleri taşıdı.

## 11 özellik ve 9 kural

| # | Özellik ve sonuç |
|---|---|
| 1 | PNG, JPEG ve PDF, tam 20 MB ve 20 sayfa, 1200 piksele küçültme, boş/bozuk/parolalı dosya ve Türkçe hata. Yatay-dikey PDF, küçük ve uzun görsel, saydam PNG ve CMYK JPEG de otomatik koştu. |
| 2 | Düz gradyan, fotoğraf ve ısı haritası değişmedi. Küçük 3B yüzeyler için HATA-08'e bakın. |
| 3 | Çubuk, çizgi, pasta, dağılım, kesikli çizgi ve ince çizgi. 2–10 seri ve JPEG kalite 30–95. İki renk körlüğü türüyle ayrı ölçüm yapıldı. |
| 4 | Karışmayan blok ve ana nötr tonlar kontrol edildi. Koyu ve renkli zeminler, renkli yazı ve aynı rengin lejant ile grafikte tutarlılığı denendi. |
| 5 | Dört sonuç durumu görüldü. Korunan çift, küçük JPEG işaretleri ve ince çizgiler HATA-05, HATA-07 ve HATA-09'da. |
| 6 | Önce/sonra renk farkı, L* 20 ve kontrast 3 hedefleri kontrol edildi. Renkli zemin ölçümü HATA-06'da. |
| 7 | Değişiklik listesi ve “tonu değişti”, “daha açık/koyu” metinleri kontrol edildi. |
| 8 | Edge'de önizleme sağ görseli gri yaptı ve ikinci basışta renkli görseli geri getirdi. |
| 9 | Edge'de PNG'nin adı ve içeriği doğrulandı. PDF'nin iki ayrı indirme adı ve ilk sayfa dosyası kontrol edildi. |
| 10 | Edge'de açıklama düğmesi, yer listesi, tablo, kontrol işaretleri ve önbellek etiketi; gerçek Gemini'de yedi farklı görsel. |
| 11 | Edge'de taklit kesinti Türkçe uyarıyı gösterdi. Düzeltme ve indirme bağlantısı kaldı. |

1. Beyaz, siyah ve gri pikseller karşılaştırıldı.
2. Karışmayan seri renkleri ve renkli zemin örnekleri karşılaştırıldı.
3. Renkli blokta siyah rakamın gerçek ekran kenarı HATA-10'da ele alındı.
4. Aynı kaynak renk, lejant ve grafikte aynı hedefe gitti.
5. Gerçek piksel ölçümüyle yanıltıcı başarı mesajları kontrol edildi.
6. Edge'de yalnız orijinal ve düzeltilmiş görseller gösterildi.
7. Dosya seçimi tek başına harici istek veya açıklama isteği üretmedi. Uygulama yalnız açıklama düğmesinden sonra istek gönderdi.
8. Gerçek yanıtlarda renk adları ve numaraları ekrandaki renklerle karşılaştırıldı. Edge'de gönderilen görsel ve palet renkleri ayrıca denetlendi.
9. Taklit hata cevaplarında anahtar görünmedi. Git geçmişinde `.env` kaydı ve taranan anahtar biçimleri bulunmadı. `.env` yolları yok sayılıyor. Gerçek çağrılardan yalnız HTTP durumları kaydedildi.

Örnek dosya yolu 200, bulunmayan örnek 404 döndü. Kurulu dosya sunucusunun yolu örnek dizininde tutan denetimi koddan incelendi. Taklit yanıtın zararsız HTML biçimli başlığı Edge'de düz metin görünüyordu. Dosya adı da ekrana metin olarak yazılıyor.

## Denemediklerim

- İki sayfalı PDF'nin her sayfasını ayrıca gerçek Gemini'ye gönderme. Edge'de her sayfanın ayrı görsel ve renklerle gönderilmesi taklit yanıtla sınandı.
- Çalıştırılabilir HTML ve örnek klasöründen çıkmayı amaçlayan aktif girdiler. Bu bölüm kod incelemesi ve zararsız kontrollerle sınırlı kaldı.
- Ekran okuyucu ve fiziksel telefon.
