# EşitDijital tasarım kararları

**Fikir:** Ders kitabındaki şekil sayfası ve ölçüm raporu. Sayfa sakin, kesin ve ölçülebilir görünür. Grafikler konuşur, arayüz geri durur.

## İmza öğeler
- **Boş şekil:** Dosya yokken yükleme alanı, verisi olmayan bir eksendir ("Şekil 1. Senin grafiğin"). Dosya gelince yerine gerçek Şekil 1 oturur.
- **Renk değişimi şeridi:** Karşılaştırmanın hemen altında eski renk → yeni renk ve ölçülen fark. Cetvelde içi boş kare öncesini, dolu kare sonrasını, dik çizgi ayrışma sınırını gösterir. Değişen renk yoksa şerit de yoktur.

## Yerleşim
- Tek rapor ızgarası (`rapor-satiri`): kenar başlığı, metin, tablo. Şerit, bulgular, açıklama ve numaralı grafikler aynı sütunlara oturur.
- Bölümler boşluk ve ince çizgiyle ayrılır. Kalın çizgi yalnızca şeridi, çok grafikli bölümü ve tabloların başıyla sonunu belirtir. Kart ve gölge yok.
- Dosya açılınca yükleme bölümü üstte tek satıra iner.

## Renk
| Ad | Değer | Kullanım |
|---|---|---|
| mürekkep | `#14181F` | metin, uyarı çerçevesi, kalın çizgi |
| lacivert | `#1E3A8A` | tek vurgu: ana düğme, bağlantı, seçili durum, odak |
| gri | `#4B5563` | ikincil metin |
| kenar | `#6B7280` | düğme ve şekil kenarı |
| çizgi | `#CFD4DC` | yalnızca bölüm ayırır, bilgi taşımaz |

- Arayüzde başka renk yok. Ekrandaki her renkli alan kullanıcının grafiğinden gelir.
- Hiçbir durum yalnızca renkle anlatılmaz: uyarı ve "kontrol et" simge, kalın yazı ve koyu çerçeve taşır.
- Ölçülen en düşük kontrast: metin 6,6:1, düğme kenarı 4,8:1.

## Yazı
- Atkinson Hyperlegible Next: az görenler için tasarlandı, sıfırı çizgilidir, Türkçe harfleri tamdır. Dosyası ve lisansı (SIL OFL 1.1) `frontend/public/assets/` içinde, internetten yüklenmez.
- Dört boyut: giriş cümlesi, başlık (22 px), metin (17 px), küçük (15 px).
- Tablolarda rakamlar eşit genişlikte ve sağa hizalı; "kontrol et" sayının solunda durur, hizayı bozmaz.

## Yapma
Gradyan, gölge, 4 px'ten büyük köşe, hap biçimli rozet, başlık yanında süs simgesi, eşit üç sütunlu kartlar, pazarlama cümlesi, sahte sayı veya doğrulanmamış rozet ekleme. Yapay zekâ uyarısını rapor başına bir kez, görünür yerde yaz.
