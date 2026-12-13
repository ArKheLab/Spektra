# Spektra

**Kırmızı-yeşil renk körü öğrenciler için ders materyali asistanı.** Öğrenci bir ders notunun ekran görüntüsünü veya PDF'ini yükler. Spektra, birbirine karışan renkleri bulur ve yalnızca onları ayırt edilebilir renklere çevirir. İstenirse yapay zekâ grafiği Türkçe anlatır ve içindeki değerleri tabloya döker.

Gençlik 2053 Hackathon · Tema: *Yapay Zeka ile Sürdürülebilir Gelecek Tasarlamak* · Takım **ArKhe**\n
Sürdürülebilir bir gelecek, kimsenin geride kalmadığı bir gelecektir.

![Solda orijinal kırmızı-yeşil grafik, sağda düzeltilmiş hali, altta yapay zekâ açıklaması ve okunan değerler](collab/reports/arayuz.png)

## Sorun

Erkeklerin yaklaşık %8'inde, kadınların yaklaşık %0,5'inde renk görme eksikliği vardır; en yaygın türü kırmızı-yeşil renk körlüğüdür. Ders kitapları, sunumlar ve raporlar ise çoğunlukla kırmızı ve yeşille çizilmiş grafiklerle doludur. Bu öğrenciler için "kırmızı çizgi artıyor, yeşil çizgi azalıyor" cümlesi anlamsızdır: iki seri aynı renkte görünür, lejant işe yaramaz.

Bugün öğrenci ya bir arkadaşına sorar ya da grafiği tahmin eder. Materyal hazırlayan hocanın her grafiği yeniden çizmesi de gerçekçi değildir.

## Çözüm: Spektra ne yapıyor?

1. **Yükle:** PNG, JPG veya PDF (en fazla 20 MB, PDF en fazla 5 sayfa).
2. **Karışan renkleri bul:** Görseldeki ana renkler makine öğrenmesiyle (K-Means) gruplanır. Her renk çifti, kırmızı-yeşil renk körlüğü simülasyonundan geçirilir ve aralarındaki algısal fark (CIEDE2000 ΔE) ölçülür.
3. **Yalnızca gerekeni düzelt:** Karışan renkler, renk körü dostu Okabe-Ito paletinden seçilen renklere çevrilir. Siyah, beyaz, gri ve sorunsuz renkler hiç değişmez. Sonuç yeniden ölçülür; renkler hâlâ karışıyorsa ekranda uyarı çıkar.
4. **Karşılaştır ve indir:** Girdi ile çıktı yan yana veya sürgüyle karşılaştırılır, düzeltilmiş görsel PNG olarak indirilir (PDF'te her sayfa ayrı).
5. **Yapay zekâyla anla (isteğe bağlı):** "Yapay zekâ ile açıkla" düğmesi grafiği Türkçe anlatır, neyin nerede olduğunu söyler ve değerleri tabloya döker. Açıklama sesli dinlenebilir ve kopyalanabilir, tablo indirilebilir.

Renk geçişli görseller (ısı haritası, 3B yüzey, fotoğraf) bozulmasın diye değiştirilmez; öğrenciye uyarı verilir ve yapay zekâ bunları da anlatabilir.

## Yapay zekâ nasıl kullanılıyor?

Spektra'da iki ayrı yapay zekâ katmanı vardır.

| Katman | Ne yapar | Nerede çalışır |
|---|---|---|
| **Makine öğrenmesi (K-Means)** | Görseldeki ana renkleri gruplar, karışan çiftleri bulur | Bilgisayarda, internetsiz |
| **Görsel dil modeli (Google Gemini)** | Grafiği anlatır, serilerin hangi renkte olduğunu söyler, değerleri okur, bir sayfadaki grafiklerin yerini bulur | Yalnızca düğmeye basılınca |

Gemini'nin cevabı serbest metin değil, şemaya bağlı yapılandırılmış veridir (başlık, açıklama, "görselde ne nerede", seriler, değerler). Bu sayede:

- **Değerler tabloya dökülür.** Görselde yazmayan, eksenden tahmin edilen değerlerin yanına `*` konur ve tablonun altında "Tahmini değer, grafikten kontrol edin." yazar.
- **Bir sayfada birden çok grafik varsa** yapay zekâ önce grafiklerin yerini bulur (en fazla 8), sonra her grafiği ayrı okur; değerler birbirine karışmaz. Yer yanlış bulunursa öğrenci grafiğin çevresine kendisi kutu çizer. Dört grafikli deneme sayfamızda 23 değerin 23'ü doğru okundu. ([örnek ekran](collab/reports/coklu-grafik.png))
- **Tablonun altındaki gözlem cümlesi** ("En yüksek değer …, en düşük değerden 230 kWh daha yüksek.") yapay zekâya sorulmaz; okunan tablodan bilgisayarda hesaplanır, böylece sayılar uydurulamaz.
- **Yapay zekâ olmadan da çalışır.** Anahtar yoksa ya da servis hata verirse renk düzeltme, karşılaştırma ve indirme etkilenmez. Google geçici hata verirse yedek model denenir.

## Sürdürülebilir etki

- **Eşit eğitim (BM Sürdürülebilir Kalkınma Amaçları 4 ve 10):** Renk körü öğrenci, sınıf arkadaşlarıyla aynı materyali aynı anda ve kimseye bağımlı olmadan okuyabilir.
- **Mevcut materyal yeniden kullanılır:** Hocanın grafiği yeniden çizmesi, materyalin yeniden basılması gerekmez; var olan PDF ve ekran görüntüleri olduğu gibi kullanılır.
- **Az kaynak tüketir:** Renk düzeltme sıradan bir dizüstü bilgisayarda, internet olmadan birkaç saniyede yapılır. Yapay zekâ yalnızca öğrenci isteyince çağrılır. Aynı görselin cevabı bilgisayarda saklanır ve aynı soru tekrar sorulduğunda servise yeniden gidilmez.
- **Gizliliğe saygılı:** Yüklenen dosyalar dışarı gönderilmez ve saklanmaz (ayrıntı: [Gizlilik](#gizlilik)).

## Özgün yanları

- **Seçici düzeltme:** Klasik renk körlüğü filtreleri bütün görselin rengini kaydırır; Spektra yalnızca gerçekten karışan renkleri değiştirir, geri kalan her pikseli korur.
- **Ölçerek doğrulama:** Her düzeltme simülasyonla yeniden ölçülür. "Düzeltildi" yazısı tahmin değil, ölçüm sonucudur.
- **Tutarlılık:** Aynı renk, bir PDF'in bütün sayfalarında mümkün olduğunca aynı yeni renge çevrilir.
- **Renkten bağımsız anlatım:** Yapay zekâ grafiği, öğrencinin ekranda gördüğü düzeltilmiş renklerle anlatır ve değerleri tabloya döker; öğrenci rengi hiç ayırt edemese de veriye ulaşır.

## Nasıl çalışıyor?

```mermaid
flowchart LR
    A[Görsel veya PDF yükle] --> B{Renk geçişi var mı?}
    B -- Var --> C[Uyar, orijinali değiştirme]
    B -- Yok --> D[K-Means ile ana renkleri bul]
    D --> S[Renk körlüğü simülasyonunda karışan çiftleri ölç]
    S --> F[Yalnızca karışan renkleri değiştir]
    F --> G[Simülasyonla yeniden ölç]
    G --> H[Sol: girdi, sağ: çıktı]
    C -. düğmeye basılırsa .-> E[Gemini: anlatım, ne nerede, değer tablosu]
    H -. düğmeye basılırsa .-> E
```

| Bölüm | Teknoloji |
|---|---|
| Sunucu | Python 3.13, FastAPI |
| Renk körlüğü simülasyonu | [daltonlens](https://pypi.org/project/daltonlens/) |
| Renk gruplama ve fark ölçümü | scikit-learn (K-Means), scikit-image (CIEDE2000) |
| PDF okuma | PDF sayfaları görsele çevrilir (en fazla 5 sayfa) |
| Yapay zekâ | Google Gemini, şemalı (Pydantic) cevap, yedek model, önbellek |
| Arayüz | React, TypeScript, Vite, Tailwind CSS |
| Test | pytest, 219 otomatik test |

Kendi modelimizi eğitmedik: renkleri gruplamak için K-Means'i her görselde yeniden çalıştırıyoruz, görseli anlatmak için hazır bir görsel model (Gemini) kullanıyoruz.

## Çalıştırma

Python 3.13 ile, proje klasöründe (Windows PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn ArKhe.sunucu:app
```

Tarayıcıda http://127.0.0.1:8000 adresini açın. Denemek için `ornekler/` klasöründeki dosyaları "Dosya seç" ile yükleyebilirsiniz: çubuk (`kampus_elektrik.png`), çizgi (`deney_sicaklik.png`), pasta (`ulasim_pasta.png`) ve iki sayfalık PDF (`ders_notu.pdf`).

Önceki sade arayüz ve ayrıntılı ölçüm raporu (renk farkı, siyah-beyaz baskı için parlaklık farkı, zeminle kontrast) http://127.0.0.1:8000/eski adresindedir.

Testler: `.venv\Scripts\python -m pytest`. Derlenmiş arayüz `ArKhe/arayuz/` klasöründe hazırdır, çalıştırmak için Node gerekmez.

### Yapay zekâ anahtarı (isteğe bağlı)

Anahtar olmadan renk düzeltme, karşılaştırma ve indirme çalışır; yalnızca açıklama bölümü "Yapay zekâ şu an kullanılamıyor" yazar.

1. [Google AI Studio](https://aistudio.google.com/apikey) üzerinden bir Gemini API anahtarı alın.
2. Proje klasöründe `.env` adlı bir dosya oluşturup içine şu satırı yazın:

   ```
   GEMINI_API_KEY=buraya_kendi_anahtariniz
   ```

`.env` dosyası `.gitignore` içindedir. Anahtarınızı kimseyle paylaşmayın, depoya eklemeyin. Model ve bekleme süresi `ArKhe/ayarlar.json` dosyasından değiştirilir.

## Gizlilik

- Renk düzeltme bilgisayarınızda yapılır. Dosya yüklemek dışarıya hiçbir şey göndermez.
- Yalnızca "Yapay zekâ ile açıkla" veya "oku" düğmelerine basınca o sayfanın görseli ve ölçülen renklerin listesi Google'ın Gemini servisine gider. Tek grafik okunurken de sayfanın tamamı gönderilir, çünkü lejant grafiğin dışında olabilir. Kişisel bilgi içeren görsellerde bu düğmeleri kullanmayın.
- "Dinle" düğmesi tarayıcının ses özelliğini kullanır. Bilgisayarda Türkçe ses yüklü değilse bazı tarayıcılar açıklama metnini kendi çevrimiçi ses servisine gönderebilir.
- Yüklenen görseller uygulama tarafından saklanmaz. Yapay zekânın yazdığı cevaplar, aynı görsel yeniden sorulmasın diye bilgisayarınızdaki `.cache/` klasöründe tutulur; silebilirsiniz.

## Kapsam ve bilinen sınırlar

- Yalnızca kırmızı-yeşil renk körlüğü (protanopi ve döteranopi). Gerçek renk körü kullanıcılarla henüz denenmedi.
- En iyi sonuç sade, düz renkli çubuk, çizgi ve pasta grafiklerde alınır.
- Karışan bir renkle yazılmış yazılar o renkle birlikte değişir. Görseldeki yazılarda eski renk adları geçebilir ("kırmızı çizgi" gibi).
- Renkli zemindeki siyah yazıların ekran yumuşatmasından gelen renkli kenar pikselleri, altındaki renkle birlikte değişebilir. Yazı okunur kalır.
- Yaklaşık on renkli, sıkıştırılmış JPG grafikler "çok fazla renk" veya "renk geçişi var" denerek düzeltilmeyebilir. Aynı grafiğin PNG hali daha iyi sonuç verir.
- Çok renkli grafiklerde siyah-beyaz baskı için parlaklık farkı her çiftte yeterli olmayabilir; `/eski` arayüzündeki raporda yazılır.
- Çok grafikli sayfada her grafik ayrı bir Gemini isteğidir. Kullanım sınırı dolarsa sıra durur, okunanlar ekranda kalır.
- Grafiğin çevresine elle kutu çizmek fare veya dokunmatik ekran ister, klavyeyle yapılamaz.
- Yapay zekâ hata yapabilir ve cevabı gecikebilir. Önemli değerleri görselden kontrol edin.

## Örnek veriler

`ornekler/` klasöründeki grafiklerin bütün verileri **temsilidir**, gerçek ölçüm değildir. Çok grafikli deneme sayfaları ve doğru değerleri `ornekler/coklu/` klasöründedir.

## Geliştirme

Arayüzün kaynağı `frontend/` klasöründedir. Değiştirdikten sonra yeniden derleyin (Node 22 ile denendi):

```powershell
cd frontend
npm ci
npm run build
```

Komut tip kontrolü yapar ve sonucu `ArKhe/arayuz/` klasörüne yazar; bu klasör de commit edilir.

Plan: [collab/PROJE.md](collab/PROJE.md) · Görevler: [collab/TASKS.md](collab/TASKS.md)

## Takım ArKhe

- Sarp Dindaroğlu
- Görkem Bayraktar
- Ömer Faruk Akpınar
- Eray Turnalı
