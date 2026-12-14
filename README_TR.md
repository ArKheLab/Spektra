<div align="center">

<img src="frontend/public/assets/logo.png" width="280" alt="Spektra Logosu">

### Yapay Zekâ Destekli Eğitimde Erişilebilirlik

**Eğitim materyallerini herkes için erişilebilir kılıyoruz.**

[English](README.md) | **Türkçe**

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white)
![Machine Learning](https://img.shields.io/badge/Machine_Learning-K--Means-F7931E?style=for-the-badge)
![Accessibility](https://img.shields.io/badge/Accessibility-Human_Centered_AI-00897B?style=for-the-badge)

**ArKhe Takımı tarafından geliştirilmiştir.**

Gençlik 2053 Yapay Zekâ ve İnovasyon Hackathonu · Aralık 2026 · Türkiye

**Tema:** Yapay Zekâ ile Sürdürülebilir Gelecek Tasarlamak

[ArKheLab](https://github.com/ArKheLab) · [İngilizce Dokümantasyon](README.md)

</div>

---

## Proje Hakkında

Spektra, kırmızı-yeşil renk görme eksikliği bulunan öğrencilerin
ders materyallerini, grafikleri ve diyagramları daha bağımsız
bir şekilde yorumlamalarını sağlamak amacıyla geliştirilmiş
yapay zekâ destekli bir eğitimde erişilebilirlik uygulamasıdır.

Görselin tamamını değiştiren geleneksel renk filtrelerinden farklı
olarak Spektra, yalnızca birbirine karışan renkleri tespit eder
ve ayırt edilebilir alternatiflerle değiştirir.

Uygulama; makine öğrenmesi, algısal renk analizi, görüntü işleme
ve üretken yapay zekâ teknolojilerini bir araya getirir.

> Sürdürülebilir bir gelecek, kimsenin geride kalmadığı bir gelecektir.

---

## Uygulama Görünümü

<div align="center">

<img src="collab/reports/arayuz.png" width="100%" alt="Spektra uygulama arayüzü">

*Solda orijinal kırmızı-yeşil grafik, sağda düzeltilmiş hali,
alt bölümde yapay zekâ açıklaması ve yapılandırılmış değer tablosu.*

</div>

---

## İçindekiler

- [Sorun](#sorun)
- [Çözüm](#çözüm)
- [Temel Özellikler](#temel-özellikler)
- [Sistem Mimarisi](#sistem-mimarisi)
- [Yapay Zekâ ve Makine Öğrenmesi](#yapay-zekâ-ve-makine-öğrenmesi)
- [Çoklu Grafik Analizi](#çoklu-grafik-analizi)
- [Özgün Yanlarımız](#özgün-yanlarımız)
- [Teknoloji Altyapısı](#teknoloji-altyapısı)
- [Yapay Zekâ Destekli Geliştirme](#yapay-zekâ-destekli-geliştirme)
- [Test ve Kalite Güvencesi](#test-ve-kalite-güvencesi)
- [Gizlilik ve Veri İşleme](#gizlilik-ve-veri-işleme)
- [Sürdürülebilir Etki](#sürdürülebilir-etki)
- [Repository Yapısı](#repository-yapısı)
- [Geliştirme](#geliştirme)
- [Kapsam ve Bilinen Sınırlar](#kapsam-ve-bilinen-sınırlar)
- [Örnek Veriler](#örnek-veriler)
- [Proje Ekibi](#proje-ekibi)
- [Lisans](#lisans)

---

## Sorun

Renk görme eksikliği dünya genelinde birçok insanın
günlük yaşamını ve eğitim deneyimini etkileyen bir durumdur.

Orijinal proje dokümantasyonumuzda kullanılan yaklaşık
yaygınlık oranları erkeklerde %8, kadınlarda %0,5'tir.
Bu oranlar incelenen popülasyona göre değişebilir.

En yaygın türlerden biri kırmızı-yeşil renk görme eksikliğidir.

Ders kitapları, sunumlar, akademik raporlar ve eğitim materyalleri
çoğunlukla renk kodlu grafikler kullanır.

Kırmızı ve yeşil renkleri ayırt etmekte zorlanan öğrenciler için
"kırmızı çizgi artıyor, yeşil çizgi azalıyor" gibi ifadeler,
iki seri birbirine benzer göründüğünde işlevini kaybedebilir.

Bu durum özellikle şu materyallerde erişilebilirlik engeli oluşturur:

- Ders sunumları
- Bilimsel diyagramlar
- Çizgi grafikleri
- Çubuk grafikleri
- Pasta grafikleri
- Eğitim amaçlı PDF dosyaları
- Araştırma materyalleri

Öğrencinin başka bir kişiden yardım istemesi veya grafikteki
bilgileri tahmin etmesi gerekebilir.

Diğer taraftan eğitimcilerin mevcut bütün materyalleri
yeniden hazırlaması her zaman mümkün değildir.

Spektra, mevcut materyalleri yeniden oluşturmaya gerek kalmadan
bu erişilebilirlik engellerini azaltmayı hedefler.

---

## Çözüm

Spektra, seçici renk düzeltme algoritmalarını
isteğe bağlı yapay zekâ destekli görsel yorumlama
özelliğiyle birleştirir.

### 1. Materyali Yükle

Kullanıcı ders materyalini PNG, JPG, JPEG veya PDF
formatında uygulamaya yükler.

- Maksimum dosya boyutu: 20 MB
- Maksimum PDF uzunluğu: 5 sayfa

### 2. Karışan Renkleri Tespit Et

Görselde bulunan baskın renkler K-Means kümeleme
algoritmasıyla belirlenir.

Her renk çifti, renk görme eksikliği simülasyonundan geçirilir
ve aralarındaki algısal renk farkı CIEDE2000 (ΔE) yöntemiyle ölçülür.

### 3. Seçici Renk Düzeltmesi Uygula

Yalnızca birbirine karışan renkler, renk körü dostu
Okabe-Ito renk paletinden seçilen alternatiflerle değiştirilir.

Siyah, beyaz, gri ve sorun oluşturmayan diğer renklerin
korunması hedeflenir.

### 4. Sonucu Doğrula

Düzeltilmiş görsel yeniden renk görme eksikliği
simülasyonundan geçirilir.

Renkler hâlâ birbirine karışıyorsa uygulama
tam düzeltme iddiasında bulunmak yerine kullanıcıyı uyarır.

### 5. Karşılaştır ve İndir

Kullanıcı orijinal ve düzeltilmiş görseli:

- Yan yana karşılaştırabilir.
- Sürgülü karşılaştırma aracını kullanabilir.
- Düzeltilmiş görseli PNG olarak indirebilir.

PDF dosyalarında her sayfa ayrı ayrı indirilebilir.

Aynı rengin PDF'in farklı sayfalarında mümkün olduğunca
aynı alternatif renge dönüştürülmesi hedeflenir.

### 6. Yapay Zekâ ile Anla

İsteğe bağlı Google Gemini entegrasyonu:

- Grafikleri Türkçe açıklar.
- Görselde neyin nerede bulunduğunu belirtir.
- Grafik serilerini tanımlar.
- Sayısal değerleri yapılandırılmış tabloya dönüştürür.
- Açıklamaların sesli dinlenmesini sağlar.

Açıklamalar kopyalanabilir, oluşturulan veri tabloları indirilebilir.

Renk geçişi içeren ısı haritaları, üç boyutlu yüzeyler
ve fotoğraflar otomatik renk düzeltmesiyle bozulmamaları
için korunur. Kullanıcı bu durumda uyarılır ve isterse
yapay zekâ açıklamasından yararlanabilir.

---

## Temel Özellikler

| Özellik | Açıklama |
| :--- | :--- |
| Seçici Renk Düzeltme | Görselin tamamı yerine yalnızca karışan renkleri değiştirir. |
| Renk Görme Simülasyonu | Protanopi ve döteranopi simülasyonları kullanır. |
| Makine Öğrenmesi | K-Means ile baskın renkleri belirler. |
| Algısal Renk Analizi | CIEDE2000 ile renkler arasındaki algısal farkı ölçer. |
| Yapay Zekâ Destekli Anlatım | Grafikleri ve eğitim materyallerini Türkçe açıklar. |
| Yapılandırılmış Veri Çıkarma | Grafik değerlerini okunabilir tablolara dönüştürür. |
| Çoklu Grafik Analizi | Aynı sayfadaki birden fazla grafiği ayrı ayrı inceler. |
| Görsel Karşılaştırma | Yan yana ve sürgülü karşılaştırma sunar. |
| PDF Desteği | Çok sayfalı eğitim materyallerini işler. |
| Çevrimdışı Renk Düzeltme | Temel renk düzeltme işlemleri internet gerektirmez. |
| Sesli Anlatım | Tarayıcının seslendirme özelliğini kullanır. |
| Sonuç Doğrulama | Düzeltilen renkleri simülasyonla yeniden ölçer. |
| Yedek AI Modeli | Geçici Gemini servis hatalarında alternatif model dener. |
| Önbellekleme | Tekrarlanan yapay zekâ isteklerini azaltır. |

---

## Sistem Mimarisi

```mermaid
flowchart TD
    A["Görsel veya PDF Yükle"] --> B["Görsel Analizi"]
    B --> C{"Renk Geçişi Var mı?"}

    C -->|Evet| D["Orijinali Koru ve Uyar"]
    C -->|Hayır| E["K-Means Renk Kümeleme"]

    E --> F["Renk Görme Eksikliği Simülasyonu"]
    F --> G["CIEDE2000 Renk Farkı Analizi"]
    G --> H["Seçici Renk Düzeltme"]
    H --> I["Düzeltme Sonrası Doğrulama"]

    I --> J["Görsel Karşılaştırma"]
    D --> J

    J --> K["Görseli İndir"]
    J -.->|İsteğe Bağlı AI İsteği| L["Google Gemini"]

    L --> M["Yapılandırılmış Yanıt"]
    M --> N["Grafik Açıklaması"]
    M --> O["Veri Tablosu"]
    M --> P["Sesli Anlatım"]
```

---

## Yapay Zekâ ve Makine Öğrenmesi

Spektra iki ayrı yapay zekâ katmanından oluşur.

| Katman | Görev | Çalışma Ortamı |
| :--- | :--- | :--- |
| Makine Öğrenmesi | Renklerin gruplanması ve düzeltme sürecinin desteklenmesi | Yerel bilgisayar |
| Görsel Dil Modeli | Grafik yorumlama ve yapılandırılmış veri çıkarma | Google Gemini servisi |

### Makine Öğrenmesi Katmanı

Temel renk düzeltme sistemi, görsellerdeki baskın renkleri
belirlemek için K-Means kümeleme algoritmasını kullanır.

Bu katmanda kullanılan yöntemler:

- K-Means renk kümeleme
- DaltonLens renk görme eksikliği simülasyonu
- CIEDE2000 algısal renk farkı ölçümü
- Okabe-Ito erişilebilir renk paleti
- Düzeltme sonrası yeniden doğrulama

Temel renk düzeltme işlemleri yerel olarak gerçekleştirilir
ve harici bir yapay zekâ servisine ihtiyaç duymaz.

### Üretken Yapay Zekâ Katmanı

Google Gemini, isteğe bağlı görsel yorumlama
ve yapılandırılmış grafik analizi sağlar.

Başlıca görevleri:

- Grafik ve diyagramların açıklanması
- Grafik elemanlarının tanımlanması
- Düzeltilmiş renklerin yorumlanması
- Sayısal değerlerin çıkarılması
- Bir sayfadaki grafiklerin konumlarının belirlenmesi
- Pydantic şemalarıyla yapılandırılmış yanıtların oluşturulması

Gemini'nin cevabı yalnızca serbest metinden oluşmaz.
Başlık, açıklama, grafik serileri, görsel konumları ve
sayısal değerler belirli bir veri şemasına bağlıdır.

Grafikte açıkça yazılmayan ve eksenden tahmin edilen
değerlerin yanına `*` işareti eklenir.

Kullanıcıya bu değerleri orijinal grafikten
kontrol etmesi gerektiği bildirilir.

Tablo altındaki matematiksel gözlemler,
çıkarılan veriler üzerinden programatik olarak hesaplanır.

Bu yaklaşım, dil modelinin hesaplama sırasında
yeni sayısal hatalar üretme riskini azaltır.

Google Gemini geçici bir servis hatası verdiğinde
yedek model denenir.

API anahtarı bulunmadığında veya harici servis çalışmadığında
renk düzeltme, karşılaştırma ve indirme özellikleri
çalışmaya devam eder.

### Model Eğitimi

Spektra kapsamında özel bir temel yapay zekâ modeli
eğitilmemiştir.

Renkleri gruplamak için K-Means algoritması her görselde
yeniden çalıştırılır.

Görsel yorumlama için önceden eğitilmiş
Google Gemini görsel dil modeli kullanılır.

---

## Çoklu Grafik Analizi

Spektra, aynı eğitim materyali içerisinde bulunan
birden fazla grafiği analiz edebilir.

Yapay zekâ önce sayfadaki grafiklerin konumlarını belirler
ve en fazla sekiz grafik bölgesi tespit eder.

Ardından grafikler ayrı ayrı incelenir.
Bu yaklaşım farklı grafiklere ait değerlerin
birbirine karışma riskini azaltır.

Otomatik grafik tespiti başarısız olduğunda kullanıcı,
grafiğin çevresine manuel olarak bir seçim kutusu çizebilir.

<div align="center">

<img src="collab/reports/coklu-grafik.png" width="100%" alt="Spektra çoklu grafik analizi">

*Birden fazla grafik içeren eğitim materyalinin renk düzeltmesi
ve yapay zekâ destekli analizi.*

</div>

### Örnek Demonstrasyon Sonucu

| Ölçüm | Sonuç |
| :--- | :--- |
| Demonstrasyon sayfasındaki grafik sayısı | 4 |
| Toplam sayısal değer | 23 |
| Doğru okunan değer | 23 |

Bu sonuç orijinal proje dokümantasyonunda
belirtilen özel bir demonstrasyon örneğine aittir.

Genel bir model doğruluk oranı veya bağımsız
performans benchmark'ı olarak değerlendirilmemelidir.

---

## Özgün Yanlarımız

### Seçici Renk Düzeltme

Geleneksel renk filtreleri görselin genel renk dağılımını
değiştirebilir.

Spektra, yalnızca gerçekten karışan renklerin değiştirilmesini
ve diğer piksellerin korunmasını hedefler.

### Ölçerek Doğrulama

Renk düzeltme sonucunun başarılı olup olmadığı
simülasyon ve algısal renk farkı ölçümleriyle değerlendirilir.

### PDF Sayfalarında Tutarlılık

Aynı rengin bir PDF dosyasının farklı sayfalarında
mümkün olduğunca aynı alternatif renge dönüştürülmesi hedeflenir.

### Renkten Bağımsız Bilgiye Erişim

Yapay zekâ grafiği, kullanıcının ekranda gördüğü düzeltilmiş
renklerle açıklar ve sayısal değerleri tabloya dönüştürür.

Bu sayede kullanıcı, renkleri ayırt etmekte zorlansa bile
grafikteki bilgilere alternatif yollarla erişebilir.

---

## Teknoloji Altyapısı

### Backend ve Makine Öğrenmesi

| Teknoloji | Kullanım Amacı |
| :--- | :--- |
| Python 3.13 | Temel uygulama mantığı |
| FastAPI | Backend API |
| Scikit-learn | K-Means renk kümeleme |
| Scikit-image | Görüntü işleme ve CIEDE2000 ölçümü |
| DaltonLens | Renk görme eksikliği simülasyonu |
| Pydantic | Yapılandırılmış yapay zekâ yanıtları |
| Google Gemini | Görsel yorumlama ve veri çıkarma |
| PDF İşleme | PDF sayfalarının görsele dönüştürülmesi |

### Frontend

| Teknoloji | Kullanım Amacı |
| :--- | :--- |
| React | Kullanıcı arayüzü |
| TypeScript | Tip güvenli frontend geliştirme |
| Vite | Frontend geliştirme ve derleme |
| Tailwind CSS | Arayüz tasarımı |

### Geliştirme ve Test

| Teknoloji | Kullanım Amacı |
| :--- | :--- |
| Git | Versiyon kontrolü |
| GitHub | Repository yönetimi ve ekip çalışması |
| Pytest | Otomatik yazılım testleri |

---

## Yapay Zekâ Destekli Geliştirme

Spektra, ekip çalışmasına dayalı mühendislik ve
yapay zekâ destekli yazılım geliştirme süreçleriyle
geliştirilmiştir.

Ekip; uygulama geliştirme, teknik araştırma,
hata ayıklama ve test oluşturma süreçlerinde
yapay zekâ geliştirme araçlarından yararlanmıştır.

### Geliştirme Sürecinde Kullanılan Araçlar

- Anthropic Claude Code
- OpenAI Codex
- Google Antigravity
- Google Gemini

Bu geliştirme araçları, uygulamanın kendisine
entegre edilen yapay zekâ teknolojilerinden ayrıdır.

---

## Test ve Kalite Güvencesi

Orijinal proje dokümantasyonunda pytest tabanlı
219 otomatik test bulunduğu belirtilmektedir.

Otomatik testlerin oluşturulmasında Claude Code
ve OpenAI Codex araçlarından yararlanılmıştır.

Test altyapısı aşağıdaki alanları kapsamaktadır:

- Renk tespiti
- Görüntü işleme
- Renk düzeltme algoritmaları
- Renk görme eksikliği simülasyonu
- Yapay zekâ destekli yorumlama
- Çoklu grafik işleme
- Uygulama işlevleri

Belirtilen test sayısı hackathon aşamasında
dokümante edilen test altyapısını ifade eder.

Bu sayı, bağımsız olarak doğrulanmış bir test başarı
oranı veya kod kapsama yüzdesi anlamına gelmez.

---

## Gizlilik ve Veri İşleme

Spektra, gereksiz harici veri aktarımını
en aza indirmeyi hedefleyen bir mimariye sahiptir.

| İşlem | Veri İşleme Yöntemi |
| :--- | :--- |
| Dosya Yükleme | Yerel olarak çalışan uygulamada işlenir. |
| Renk Tespiti | Yerel bilgisayarda gerçekleştirilir. |
| Renk Düzeltme | Yerel bilgisayarda gerçekleştirilir. |
| Sonuç Doğrulama | Yerel bilgisayarda gerçekleştirilir. |
| Yapay Zekâ Analizi | Kullanıcı istediğinde ilgili sayfa ve renk bilgileri Google Gemini'ye gönderilir. |
| Sesli Anlatım | Tarayıcının seslendirme altyapısı kullanılır. |
| Yüklenen Görseller | Uygulama tarafından kalıcı olarak saklanmaz. |
| Yapay Zekâ Yanıtları | Yerel `.cache/` klasöründe önbelleğe alınabilir. |

### Harici Veri Aktarımı

Temel renk düzeltme işlemleri internet bağlantısı
gerektirmez.

Yalnızca kullanıcı "Yapay zekâ ile açıkla" veya "Oku"
özelliklerini kullandığında ilgili sayfanın görseli
ve ölçülen renklerin listesi Google Gemini servisine gönderilir.

Tek bir grafik analiz edilirken de sayfanın tamamı
gönderilebilir. Bunun nedeni grafik lejantının
seçilen grafik bölgesinin dışında bulunabilmesidir.

Kişisel veya hassas bilgi içeren materyallerde
harici yapay zekâ özelliklerinin kullanılmaması önerilir.

### Sesli Anlatım

"Dinle" özelliği tarayıcının seslendirme altyapısını kullanır.

Cihazda Türkçe ses bulunmadığında bazı tarayıcılar
açıklama metnini kendi çevrimiçi ses servisine gönderebilir.

### Yerel Önbellek

Yapay zekâ tarafından oluşturulan yanıtlar,
aynı materyal için tekrarlanan servis çağrılarını
azaltmak amacıyla yerel `.cache/` klasöründe tutulabilir.

Kullanıcı bu klasörü silebilir.

---

## Sürdürülebilir Etki

Spektra, Gençlik 2053 Hackathonu kapsamında
"Yapay Zekâ ile Sürdürülebilir Gelecek Tasarlamak"
teması doğrultusunda geliştirilmiştir.

### Birleşmiş Milletler Sürdürülebilir Kalkınma Amaçları

| Amaç | Projenin Katkı Hedefi |
| :--- | :--- |
| SKA 4 — Nitelikli Eğitim | Eğitim materyallerine erişimi iyileştirmek |
| SKA 10 — Eşitsizliklerin Azaltılması | Renk görme eksikliğinden kaynaklanan erişim engellerini azaltmak |

### Mevcut Materyallerin Yeniden Kullanımı

Eğitimcilerin mevcut grafikleri yeniden çizmesi veya
materyalleri yeniden basması gerekmeksizin var olan
PDF ve görsellerin kullanılabilmesi hedeflenir.

### Kaynak Verimliliği

Temel renk düzeltme işlemleri yerel bilgisayarda
gerçekleştirilir.

Harici yapay zekâ servisleri yalnızca kullanıcı
talep ettiğinde çağrılır.

Önbellekleme mekanizması sayesinde aynı görsel için
gereksiz servis çağrılarının azaltılması amaçlanır.

### Eğitimde Eşitlik

Spektra, renk görme eksikliği bulunan öğrencilerin
sınıf arkadaşlarıyla aynı eğitim materyallerine
daha bağımsız şekilde erişebilmesini hedefler.

---

## Repository Yapısı

```text
Spektra/
├── ArKhe/
│   ├── arayuz/
│   ├── tests/
│   ├── duzeltme.py
│   ├── goruntu.py
│   ├── simulasyon.py
│   ├── sunucu.py
│   ├── tespit.py
│   └── yapay_zeka.py
│
├── frontend/
│   ├── public/
│   ├── src/
│   └── package.json
│
├── collab/
│   ├── reports/
│   ├── research/
│   ├── PROJE.md
│   ├── TASKS.md
│   └── PLAN.md
│
├── ornekler/
├── requirements.txt
├── README.md
└── README_TR.md
```

---

## Geliştirme

Kullanıcı arayüzünün kaynak kodları
`frontend/` klasöründe bulunmaktadır.

Orijinal proje dokümantasyonunda Node.js 22
ile denendiği belirtilen frontend derleme süreci:

```bash
cd frontend
npm ci
npm run build
```

Derleme işlemi tip kontrolü gerçekleştirir
ve çıktıyı `ArKhe/arayuz/` klasörüne yazar.

Oluşturulan derleme çıktısı da repository içerisinde tutulur.

### Ek Teknik Dokümantasyon

- [İngilizce Dokümantasyon](README.md)
- [Proje Dokümantasyonu](collab/PROJE.md)
- [Geliştirme Görevleri](collab/TASKS.md)
- [Geliştirme Planı](collab/PLAN.md)
- [Test Rehberi](collab/TEST_REHBERI.md)

---

## Kapsam ve Bilinen Sınırlar

Spektra, hackathon kapsamında geliştirilmiş
bir mühendislik projesidir.

Mevcut teknik sınırları şunlardır:

- Yalnızca kırmızı-yeşil renk görme eksikliğine,
  özellikle protanopi ve döteranopiye odaklanır.

- En iyi sonuç sade, düz renkli çubuk, çizgi
  ve pasta grafiklerinde alınır.

- Renk geçişi içeren görseller, ısı haritaları,
  karmaşık fotoğraflar ve üç boyutlu yüzeyler
  otomatik olarak yeniden renklendirilmez.

- Karışan renklerle yazılmış metinlerin renkleri
  de düzeltme sırasında değişebilir.

- Görselin içindeki metinlerde eski renk isimleri
  bulunmaya devam edebilir.

- Renkli zemin üzerindeki siyah yazıların kenar
  pikselleri renk düzeltmesinden etkilenebilir.

- Çok renkli veya yüksek oranda sıkıştırılmış
  JPG dosyalarında renk tespiti daha az güvenilir olabilir.

- Aynı grafiğin PNG formatındaki versiyonu
  daha iyi sonuç verebilir.

- Çoklu grafik analizinde her grafik ayrı bir
  Gemini isteği oluşturur.

- API kullanım sınırına ulaşıldığında analiz sırası
  durabilir. Önceden okunan değerler ekranda kalır.

- Manuel grafik seçimi fare veya dokunmatik ekran
  gerektirir. Henüz klavyeyle gerçekleştirilememektedir.

- Yapay zekâ yanlış değerler üretebilir veya
  yanıt süresi uzayabilir.

Önemli sayısal değerlerin her zaman
orijinal eğitim materyali üzerinden doğrulanması önerilir.

### Kullanıcı Deneyimi

Orijinal proje dokümantasyonunda uygulamanın
renk görme eksikliği bulunan bir kişiyle denendiği belirtilmektedir.

Bu deneme, geniş kapsamlı bir klinik çalışma
veya erişilebilirlik sertifikasyonu niteliğinde değildir.

---

## Örnek Veriler

`ornekler/` klasöründe demonstrasyon ve test
amacıyla kullanılan eğitim materyalleri bulunmaktadır.

Bu örneklerdeki sayısal veriler temsilidir.
Gerçek ölçümleri veya araştırma sonuçlarını ifade etmez.

Çoklu grafik örnekleri ve beklenen doğru değerler
`ornekler/coklu/` klasöründe yer almaktadır.

---

## Proje Ekibi

Spektra, Aralık 2026 tarihinde düzenlenen
Gençlik 2053 Yapay Zekâ ve İnovasyon Hackathonu
kapsamında ArKhe Takımı tarafından geliştirilmiştir.

### Orijinal Hackathon Ekibi

| İsim | GitHub |
| :--- | :--- |
| Sarp Dindaroğlu — Takım Kaptanı | [@sarppd](https://github.com/sarppd) |
| Görkem Bayraktar | [@gorkmbayraktar](https://github.com/gorkmbayraktar) |
| Ömer Faruk Akpınar | [@omerfaruk-code](https://github.com/omerfaruk-code) |
| Eray Turnalı | — |

### Organizasyon

Spektra, yapay zekâ, yazılım mühendisliği
ve araştırma-geliştirme alanlarına odaklanan
öğrenci mühendislik ekibi ArKheLab bünyesinde
barındırılmaktadır.

[ArKheLab Organizasyonu](https://github.com/ArKheLab)

---

## Lisans

Projeye henüz açık bir yazılım lisansı eklenmemiştir.

Repository'nin herkese açık olması, kaynak kodlarının
sınırsız şekilde yeniden dağıtılabileceği veya ticari
amaçlarla kullanılabileceği anlamına gelmez.

---

<div align="center">

<img src="https://github.com/ArKheLab.png" width="80" alt="ArKheLab Logosu">

### ArKhe Takımı Tarafından Geliştirilmiştir

**Engineering Intelligence. Building What's Next.**

[ArKheLab](https://github.com/ArKheLab)

*Kimseyi geride bırakmayan teknolojiler geliştiriyoruz.*

2026 · Türkiye

</div>
