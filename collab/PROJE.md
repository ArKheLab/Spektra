# Proje Tanımı ve Planı

Son güncelleme: 2026-12-12 16:30. Kaynak: "Renk körlüğü erişilebilirlik projesi" PDF'i.
PDF'te sonradan değişen fikirler var; burada yalnızca son kararlar yazılı.

## Ne yapıyoruz
Ders grafiklerini kırmızı-yeşil renk körü öğrenciler için okunur hale getiren yapay zekâ asistanı.
Tema: "Yapay zekâ ile sürdürülebilir gelecek" (BM amaç 4 ve 10).

## Ana akış
1. Öğretmen grafiği yükler (PNG/JPG).
2. DaltonLens simülasyonu: varsayılan deuteranopi, ikinci seçenek protanopi.
3. Yapay zekâ başlık, birim, kategori ve değerleri çıkarır; emin olmadığına "kontrol gerekli" der.
4. Öğretmen tabloyu kontrol eder, düzeltir, onaylar.
5. Onaylı tablodan grafik yeniden çizilir (Okabe-Ito + desen + değer etiketi).
6. Türkçe açıklama onaylı tablodan üretilir.
7. Öğretmen sonucu (grafik + tablo + açıklama) tek dosya olarak indirir ve derse koyar.

## Zorunlu kurallar
- Simülasyon için yalnızca daltonlens.
- Uygulama yapay zekâ olmadan da çalışır: tablo elle girilebilir.
- Sağlayıcı/model tek ayar dosyasından değişir. Sonuçlar önbelleğe yazılır.
- Yapay zekâ cevap vermezse uygulama çökmez.
- Hazır (canlı olmayan) örnek sonuç ekranda açıkça böyle etiketlenir.
- API anahtarı yalnızca `.env` içinde. Commit edilmez.
- Arayüz Türkçe.
- Sunumda yalnızca gerçekten biten özellikler "yaptık" diye anlatılır.
- Her rakamın kaynağı olur. Kendi çizdiğimiz veri "temsili veri" diye belirtilir.

## Teknik seçim (öneri)
Python 3.13, Streamlit, daltonlens, matplotlib, Pillow. Kod `ArKhe/`, örnek grafikler `ornekler/`.

## Kapsam
- Önce: sade, düz renkli çubuk grafik. Zaman kalırsa çizgi ve pasta.
- Desteklenmeyen grafikte: "şu an desteklenmiyor".
- İsteğe bağlı: orijinal resmi K-Means (scikit-learn) ile yeniden boyama. Yalnızca ana demo
  22:00'de hazırsa; 2-3 saatte iyi sonuç vermezse bırakılır.
- İleride: tritanopi, 3B/gradyanlı grafikler, tüm PDF/slayt tarama, Moodle, sesli okuma, pilot.

## Zaman planı
| Aşama | Saat | İş | Bitti sayılır |
|---|---|---|---|
| 1 | 12.12 16:30-18:00 | Yükleme + simülasyon | Kırmızı/yeşil benzeşiyor, griler değişmiyor |
| 2 | 18:00-20:30 | Veri çıkarma + önbellek (anahtar 19:00'a kadar) | Örneklerde değerler ölçüldü |
| 3 | 20:30-23:00 | Onay, yeniden çizim, açıklama, indirme | Baştan sona akış çalışıyor |
| 4 | 23:00-00:30 | Doğruluk testi, yedek örnek, ekran kaydı | "N değerden M'si doğru" yazıldı |
| Ek | 13.12 07:00-09:00 | İsteğe bağlı işler | |
| Kilit | 09:00-11:00 | Test, 60 sn video, README | Yeni özellik yok |
| Teslim | 11:30 (son 13:00) | Yükleme | |

## Jüri cümlesi
"Yapay zekâ ders grafiğini okuyor, öğretmen onaylıyor, bütün öğrenciler renge ihtiyaç duymadan
anlayabiliyor. Bir kez hazırlanıyor, yıllarca kullanılıyor."
