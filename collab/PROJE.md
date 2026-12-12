# SON PLAN: EşitDijital

Güncelleme: 2026-12-12. Önceki planların yerine geçer.

Kırmızı-yeşil renk körü öğrenci, hocanın ders materyalini (PDF veya görsel) yükler. Sistem, renk
körünün ayırt edemeyeceği yerleri tespit eder ve okunabilir hale getirir. Ekranın solunda orijinal,
sağında düzeltilmiş hali görünür.

## Kullanıcı
Kırmızı-yeşil renk körü üniversite öğrencisi. Öğretmen onayı YOK.

## Akış
1. Öğrenci PNG/JPG veya PDF yükler. PDF sayfaları görsele çevrilir (PyMuPDF). Her görsel en fazla
   1200 px genişliğe küçültülür.
2. KARMAŞIKLIK KONTROLÜ: Görselde renk geçişi (gradyan, gölge, fotoğraf, 3B) var mı ölçülür. Varsa o
   görsel/sayfa DÜZELTİLMEZ; "Bu görselde renk geçişi var, güvenle düzeltemiyoruz" uyarısı gösterilir
   ve orijinal olduğu gibi kalır. Asla zorla düzeltme yapılmaz.
3. TESPİT (ölçüme dayalı): K-Means (scikit-learn) ile ana renk grupları bulunur. Gruplar daltonlens
   ile deuteranopia simülasyonundan geçirilir. Simülasyonda birbirine çok yaklaşan renk çiftleri
   (ΔE eşiği) "renk körünün ayırt edemeyeceği çiftler" olarak raporlanır.
4. YAPAY ZEKÂ (görsel model, Gemini): Katı JSON döndürür: hangi renk grubu hangi veriyi temsil ediyor
   (lejanttan), başlık ve sade Türkçe açıklama, okuyabildiği değerler; emin olmadığı her şey
   "kontrol_gerekli": true.
5. DÜZELTME: Yalnızca karışan renk grupları, yapay zekânın eşleştirmesine göre Okabe-Ito paletine
   boyanır. Aynı kaynak renk her yerde aynı hedef renge. Beyaz, siyah, gri DEĞİŞMEZ. Kenar pikselleri
   uzaklık ağırlıklı karıştırılır. Değerlere/yazılara asla dokunulmaz.
6. DOĞRULAMA: Düzeltilmiş görsel tekrar simülasyondan geçirilir; çiftler ayırt ediliyorsa
   "düzeltildi", hâlâ karışıyorsa uyarı.
7. EKRAN: Sol = orijinal, sağ = düzeltilmiş. Altta: sorunlar, Türkçe açıklama, yapay zekânın okuduğu
   değerler tablosu (kontrol gerekli işaretleriyle). Bir düğmeyle orijinalin simülasyonu.

## Kapsam
- SADECE kırmızı-yeşil. Varsayılan deuteranopia, ikinci seçenek protanopia. Tritanopia kapsam dışı.
- SADECE sade, düz renkli grafikler (Excel tarzı çubuk, çizgi, pasta). Karmaşık olanlara uyarı.

## Zorunlu teknik kurallar
1. Simülasyon için SADECE daltonlens. Elle renk matrisi yazılmaz.
2. Uygulama yapay zekâ OLMADAN da çalışır: tespit, simülasyon ve K-Means düzeltmesi çalışır; arayüzde
   "yapay zekâ şu an kullanılamıyor" yazar.
3. Yapay zekâ cevapları önbelleğe kaydedilir (görsel hash'i -> JSON); "önbellekten" etiketi görünür.
4. Sağlayıcı tek ayar dosyasından değişir. Anahtar `.env` içinde `GEMINI_API_KEY`. `.env` commit edilmez.
5. Arayüz Türkçe. Python sunucu (FastAPI veya Flask) + tek HTML sayfası.
6. Otomatik testler: gri koruma (simülasyondan sonra ΔE < 0.5), beyaz/siyah/gri düzeltmede değişmiyor,
   aynı renk aynı hedefe, renk geçişli test görseli "düzeltilemez".
7. Ekipte kod bilen yok. Her aşama sonunda uygulama çalıştırılır, ekran görüntüsü alınır, ne çalışıp
   ne çalışmadığı sade Türkçe yazılır. Çalışmayan şey çalışıyor gibi raporlanmaz.

## Aşamalar (kontrol geçmeden sonrakine geçilmez)
1. Temel: yükleme (görsel + PDF), küçültme, simülasyon, sol/sağ iskelet. Kontrol: kırmızı/yeşil
   simülasyonda benzeşiyor, gri testi geçiyor.
2. Tespit + karmaşıklık kontrolü. Kontrol: sade grafikte çiftler bulunuyor, gradyanda uyarı çıkıyor.
3. Düzeltme + doğrulama. Kontrol: düzeltilmiş görselde seriler ayırt ediliyor. Bitince commit.
4. Yapay zekâ: JSON şeması, seri-renk eşleştirmesi, açıklama, tablo, önbellek, çökmeme. Kontrol:
   örneklerde açıklama doğru.
5. Arayüz cilası.

Ekler (yalnızca 1-5 sağlamsa): sorunlu bölgeleri kutuyla işaretleme (ve sade kısımları düzeltme),
önce/sonra sürgüsü, protanopia sekmesi.

## Test örnekleri
`ornekler/`: 3 sade kırmızı-yeşil grafik (biri "Örnek kampüs aylık elektrik tüketimi (kWh)"), 1
gradyanlı görsel, 1 adet 2 sayfalık PDF, doğru değerler `dogru_degerler.json`. Hepsi temsili veridir.

## Süre
Kod kilidi Pazar 09:00. Bir aşama çok uzarsa dur ve Görkem'e sor; eklerden kes, çekirdeği bozma.
