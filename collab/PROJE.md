# SON PLAN: EşitDijital

Kırmızı-yeşil renk körü öğrenci, hocanın ders materyalini (PDF veya görsel) yükler. Sistem, renk körünün ayırt edemeyeceği yerleri tespit eder ve okunabilir hale getirir. Ekranın solunda orijinal, sağında düzeltilmiş hali görünür.

Depo: `genclik2053ai`. Bu depoda yalnızca bu proje geliştirilir.

## Kullanıcı
Kırmızı-yeşil renk körü üniversite öğrencisi. Öğretmen onayı YOK.

## Akış
1. Öğrenci PNG/JPG veya PDF yükler. PDF sayfaları görsele çevrilir (PyMuPDF). Her görsel en fazla 1200 px genişliğe küçültülür.
2. KARMAŞIKLIK KONTROLÜ: Görselde renk geçişi (gradyan, gölge, fotoğraf, 3B) var mı ölçülür (örn. nicemlenmiş renk sayısı / komşu piksellerde çok sayıda yakın ton). Varsa o görsel/sayfa DÜZELTİLMEZ; "Bu görselde renk geçişi var, güvenle düzeltemiyoruz" uyarısı gösterilir ve orijinal olduğu gibi kalır. Asla zorla düzeltme yapılmaz. (Zaman kalırsa: sorunlu bölgeleri kutuyla işaretle, sade kısımları düzelt.)
3. TESPİT (ölçüme dayalı): K-Means (scikit-learn) ile ana renk grupları bulunur. Gruplar daltonlens ile deuteranopia simülasyonundan geçirilir. Simülasyonda birbirine çok yaklaşan renk çiftleri (ΔE eşiği) "renk körünün ayırt edemeyeceği çiftler" olarak raporlanır.
4. YAPAY ZEKÂ (görsel model, Gemini): Görseli inceler ve katı JSON döndürür: hangi renk grubu hangi veriyi temsil ediyor (lejanttan), grafiğin başlığı ve sade Türkçe açıklaması, okuyabildiği değerler; emin olmadığı her şey `"kontrol_gerekli": true`. Yalnızca grafikleri değil her tür görseli anlatır (şema, harita, fotoğraf) ve neyin nerede olduğunu listeler; düzeltilen, düzeltilemeyen ve sorunsuz her görselde sunulur (Görkem, 12.12). Yapay zekâya öğrencinin ekranda gördüğü (varsa düzeltilmiş) görsel gider ki söylediği renkler ekrana uysun.
5. DÜZELTME: Yalnızca karışan renk grupları, yapay zekânın eşleştirmesine göre Okabe-Ito paletine boyanır. Yeni renkler görseldeki DİĞER RENKLERLE KARIŞMAZ (hem kırmızı hem yeşil körlüğü için ölçülür). Karışmayan renklere ASLA dokunulmaz; parlaklık ve kontrast ayarı da yalnızca karışan renklerde yapılır (Görkem, 12.12): parlaklık farkı L* ≥ 20 hedeflenir, sağlanamazsa canlı palet kalır ve ekranda "Parlaklık farkı sınırlı" yazar. Aynı kaynak renk her yerde aynı hedef renge (lejant tutarlı kalır). Beyaz, siyah, gri DEĞİŞMEZ. Kenar pikselleri uzaklık ağırlıklı karıştırılır. Değerlere/yazılara asla dokunulmaz.
6. DOĞRULAMA: Düzeltilmiş görsel tekrar simülasyondan geçirilir; karışan çiftler artık ayırt ediliyorsa "düzeltildi", hâlâ karışıyorsa uyarı verilir.
7. EKRAN: Sol = orijinal, sağ = düzeltilmiş. Altta: tespit edilen sorunlar, Türkçe açıklama, (ek bilgi olarak) yapay zekânın okuduğu değerler tablosu, kontrol gerekli işaretleriyle. Simülasyon EKRANDA GÖSTERİLMEZ (Görkem, 12.12): yalnızca tespit ve doğrulama için arka planda kullanılır.

## Kapsam
- SADECE kırmızı-yeşil renk körlüğü. Varsayılan deuteranopia, ikinci seçenek protanopia. Tritanopia kapsam dışı.
- SADECE sade, düz renkli grafikler/görseller (Excel tarzı çubuk, çizgi, pasta). Karmaşık olanlar tespit edilip uyarı verilir.

## Zorunlu teknik kurallar
1. Simülasyon için SADECE daltonlens. Elle renk matrisi yazma.
2. Uygulama yapay zekâ OLMADAN da çalışır: API yoksa/çökerse tespit, simülasyon ve K-Means tabanlı düzeltme çalışır; arayüzde "yapay zekâ şu an kullanılamıyor" yazar.
3. Yapay zekâ cevapları önbelleğe kaydedilir (görsel hash'i -> JSON). Önbellekten gelen sonuçta "önbellekten" etiketi görünür.
4. Yapay zekâ sağlayıcısı tek ayar dosyasından değiştirilebilir. Anahtar `.env` içinde `GEMINI_API_KEY` adıyla. `.env` ASLA commit edilmez; `.gitignore`'da olduğunu kontrol et.
5. Arayüz Türkçe. Python sunucu (FastAPI veya Flask) + tek HTML sayfası. Basit tut.
6. Otomatik testler: gri koruma (gri tonlar simülasyondan sonra ΔE < 0.5), beyaz/siyah/gri düzeltmede değişmiyor, aynı renk aynı hedefe gidiyor, renk geçişli test görseli "düzeltilemez" olarak işaretleniyor.
7. Ekipte kod bilen yok. Her aşama sonunda uygulamayı çalıştır, sonucu ekran görüntüsüyle göster ve ne çalıştığını / ne çalışmadığını sade Türkçe ile yaz. Çalışmayan bir şeyi çalışıyor gibi raporlama.

## Aşamalar (kontrol geçmeden sonrakine geçme)
1. **Temel:** yükleme (görsel + PDF), küçültme, simülasyon, sol/sağ sayfa iskeleti. Kontrol: kırmızı/yeşil simülasyonda benzeşiyor, gri testi geçiyor.
2. **Tespit + karmaşıklık kontrolü:** K-Means, karışan çift raporu, renk geçişi uyarısı. Kontrol: sade grafikte çiftler bulunuyor, renk geçişli görselde uyarı çıkıyor.
3. **Düzeltme + doğrulama:** Okabe-Ito boyama, tekrar simülasyon kontrolü. Kontrol: düzeltilmiş görselde seriler ayırt ediliyor. BİTİNCE: çalışan sürümü commit et.
4. **Yapay zekâ:** JSON şeması, seri-renk eşleştirmesi, Türkçe açıklama, değer tablosu, önbellek, çökmeme. Kontrol: örneklerde açıklama doğru.
5. **Arayüz cilası:** sol/sağ görünüm düzgün, uyarılar anlaşılır.

Ekler (yalnızca 1-5 sağlamsa): sorunlu bölgeleri kutuyla işaretleme, önce/sonra sürgüsü, protanopia sekmesi.

## Test örnekleri
`ornekler/` klasörüne matplotlib ile üret: 3 sade kırmızı-yeşil grafik (biri "Örnek kampüs aylık elektrik tüketimi (kWh)", değerleri üzerinde yazılı), 1 renk geçişli (gradyanlı) görsel, 1 adet 2 sayfalık PDF. Doğru değerleri `ornekler/dogru_degerler.json`'a kaydet. Bunlar temsili veridir, README'de öyle belirt.

## Süre
Kod kilidi Pazar (13 Aralık) 09:00. Bir aşama planlanandan çok uzarsa dur, Görkem'e sor; eklerden kes, çekirdeği bozma.
