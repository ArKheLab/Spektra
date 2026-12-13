# Spektra

**Renk körü üniversite öğrencileri için ders materyali asistanı.**

Öğrenci, hocasının paylaştığı grafiği veya PDF ders notunu yükler. Spektra, kırmızı-yeşil renk körünün ayırt edemeyeceği renkleri ölçerek bulur, yalnızca onları okunabilir renklere çevirir ve istenirse grafiği yapay zekâ ile Türkçe olarak anlatır. Solda orijinal, sağda düzeltilmiş hâl görünür.

> Gençlik 2053 hackathonu, tema: **Yapay zekâ ile sürdürülebilir gelecek**

![Solda orijinal kırmızı-yeşil grafik, sağda düzeltilmiş hâli, altta yapay zekâ açıklaması ve okunan değerler](collab/reports/arayuz.png)

## Problem

- Erkeklerin yaklaşık %8'i, kadınların yaklaşık %0,5'i bir tür renk körlüğü yaşar. Bunların büyük çoğunluğu kırmızı-yeşil renk körlüğüdür.
- Ders notlarındaki grafikler çoğu zaman tam da bu renklerle çizilir. Renk körü öğrenci hangi çizginin hangi seri olduğunu çıkaramaz.
- Grafikler resim veya PDF olarak paylaşıldığı için öğrenci renkleri değiştiremez, içindeki sayılara da kolayca ulaşamaz.

## Çözüm

| Adım | Ne olur? |
|---|---|
| 1. Yükleme | PNG, JPG veya PDF (en fazla 20 MB, PDF en fazla 5 sayfa). |
| 2. Karmaşıklık kontrolü | Fotoğraf, renk geçişi, gölge veya 3B varsa görsel **değiştirilmez**, öğrenciye açıkça söylenir. |
| 3. Tespit | Ana renkler K-Means ile gruplanır. Gruplar renk körlüğü simülasyonundan (daltonlens) geçirilir. Simülasyonda birbirine yaklaşan çiftler CIEDE2000 renk farkıyla ölçülür. |
| 4. Düzeltme | Yalnızca karışan renkler, renk körü dostu **Okabe-Ito** paletinden seçilen renklere çevrilir. Yeni renkler parlaklık bakımından da ayrışır, bu yüzden siyah-beyaz baskıda da ayırt edilir. Siyah, beyaz, gri ve sorunsuz renkler değişmez. |
| 5. Doğrulama | Sonuç yeniden simülasyondan geçirilir. Renkler hâlâ karışıyorsa uyarı çıkar. |
| 6. Yapay zekâ (isteğe bağlı) | Düğmeye basılınca Gemini grafiği Türkçe anlatır, değerleri tabloya döker ve tablonun altına tek cümlelik bir karşılaştırma yazar. |

### Öne çıkan özellikler

- **Karşılaştırma:** Yan yana veya sürgüyle. Düzeltilmiş görsel PNG olarak indirilebilir (PDF'te her sayfa ayrı).
- **Okunan değerler:** Tablo hâlinde gösterilir ve CSV olarak indirilip Excel'de açılabilir. Görselde yazılı olmayan, yapay zekânın eksenden tahmin ettiği değerler `*` ile işaretlenir.
- **Erişilebilir açıklama:** Açıklama sesli dinlenebilir ve kopyalanabilir.
- **Bir sayfada birden çok grafik:** Yapay zekâ önce grafiklerin yerini bulur (en fazla 8), sonra her grafiği ayrı okur; değerler birbirine karışmaz. Yer bulunamazsa öğrenci grafiğin çevresine kendisi kutu çizer. ([örnek ekran](collab/reports/coklu-grafik.png))
- **Yapay zekâsız da çalışır:** İnternet veya anahtar yoksa renk tespiti, düzeltme ve indirme yine çalışır.

## Nasıl çalışıyor?

```mermaid
flowchart LR
    A[Görsel veya PDF yükle] --> B{Renk geçişi var mı?}
    B -- Var --> C[Uyar, orijinali değiştirme]
    B -- Yok --> D[Karışan renkleri ölç]
    D --> F[Yalnızca karışan renkleri değiştir]
    F --> G[Simülasyonla yeniden ölç]
    G --> H[Sol: orijinal, sağ: düzeltilmiş]
    C -. düğmeye basılırsa .-> E[Yapay zekâ: ne nerede, ne anlama geliyor]
    H -. düğmeye basılırsa .-> E
```

### Neden model eğitmedik?

Renk körlüğünün göze etkisi bilimsel formüllerle hesaplanabiliyor. Bu yüzden renk düzeltmeyi bir **ölçüm algoritması** yapıyor: aynı girdi her zaman aynı sonucu verir ve sonuç sayılarla kanıtlanır. Yapay zekâyı yalnızca bir algoritmanın yapamayacağı iş için, yani grafiği anlamak ve anlatmak için, hazır bir model (Google Gemini) olarak kullandık. Bu yol daha şeffaf, daha ucuz ve daha az enerji harcıyor.

## Sürdürülebilirlik

- **Yeniden kullanım:** Var olan ders materyali yeniden çizilmez veya yeniden basılmaz, olduğu gibi dönüştürülür.
- **Daha az renkli baskı:** Düzeltilen renkler siyah-beyaz baskıda da ayırt edilebilir.
- **Gereksiz hesaplama yok:** Yapay zekâ yalnızca öğrenci isteyince çalışır. Cevaplar önbelleğe alınır, aynı görsel için tekrar istek gönderilmez. Model eğitmediğimiz için büyük bir eğitim maliyeti de oluşmaz.
- **Fırsat eşitliği:** BM Sürdürülebilir Kalkınma Amaçları'ndan Amaç 4 (Nitelikli Eğitim) ve Amaç 10 (Eşitsizliklerin Azaltılması) ile doğrudan ilişkili.

## Dürüstlük ilkesi

Spektra emin olmadığı bir şeyi kesinmiş gibi göstermez:

- Güvenle düzeltemeyeceği görsele dokunmaz ve bunu söyler. Yanlış düzeltme, hiç düzeltmemekten daha zararlıdır.
- Yapay zekânın tahmin ettiği değerleri `*` ile işaretler.
- Düzeltmeden sonra renkler hâlâ karışıyorsa uyarı verir.

## Kalite

- 219 otomatik test: gri tonların korunması, aynı rengin her yerde aynı renge gitmesi, renk geçişli görsellerin değiştirilmemesi, PDF işleme, yapay zekâ cevaplarının doğrulanması.
- Tek bir grafik yaklaşık 1 saniyede düzeltilir.
- Ekip denemesinde 4 grafikli bir sayfada yapay zekâ 23 değerin 23'ünü doğru okudu.

## Teknolojiler

| Katman | Kullanılan |
|---|---|
| Sunucu | Python 3.13, FastAPI |
| Görüntü işleme | NumPy, scikit-learn (K-Means), scikit-image (CIEDE2000), daltonlens, PyMuPDF |
| Yapay zekâ | Google Gemini (model `ArKhe/ayarlar.json` dosyasından seçilir; ulaşılamazsa yedek modele geçer) |
| Arayüz | React, Vite, Tailwind CSS |

## Çalıştırma

Python 3.13 ile, proje klasöründe (Windows PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn ArKhe.sunucu:app
```

Tarayıcıda http://127.0.0.1:8000 adresini açın. Önceki sade arayüz ve ayrıntılı ölçüm raporu http://127.0.0.1:8000/eski adresindedir. Testler: `.venv\Scripts\python -m pytest`

Derlenmiş arayüz `ArKhe/arayuz/` klasöründe hazırdır, çalıştırmak için Node gerekmez.

### Yapay zekâ anahtarı (isteğe bağlı)

1. [Google AI Studio](https://aistudio.google.com/apikey) üzerinden bir Gemini API anahtarı alın.
2. Proje klasöründe `.env` adlı bir dosya oluşturup içine şu satırı yazın:

   ```
   GEMINI_API_KEY=buraya_kendi_anahtariniz
   ```

`.env` dosyası `.gitignore` içindedir. Anahtarınızı kimseyle paylaşmayın, depoya eklemeyin.

## Gizlilik

- Renk düzeltme tamamen bilgisayarınızda yapılır. Dosya yüklemek dışarıya hiçbir şey göndermez.
- Yalnızca "Yapay zekâ ile açıkla" veya "oku" düğmelerine basınca o sayfanın görseli ve ölçülen renklerin listesi Google'ın Gemini servisine gider. Kişisel bilgi içeren görsellerde bu düğmeleri kullanmayın.
- "Dinle" düğmesi tarayıcının ses özelliğini kullanır. Bilgisayarda Türkçe ses yüklü değilse bazı tarayıcılar metni kendi çevrimiçi ses servisine gönderebilir.
- Yüklenen görseller saklanmaz. Yapay zekâ cevapları yalnızca bilgisayarınızdaki `.cache/` klasöründe tutulur; silebilirsiniz.

## Kapsam ve bilinen sınırlar

- Yalnızca kırmızı-yeşil renk körlüğü (deuteranopia ve protanopia). Gerçek renk körü kullanıcılarla henüz denenmedi.
- En iyi sonuç sade, düz renkli çubuk, çizgi ve pasta grafiklerde alınır.
- Görseldeki yazılarda eski renk adları geçebilir ("kırmızı çizgi" gibi).
- Renkli zemindeki siyah yazıların kenar piksellerinde küçük renk izleri kalabilir; yazı okunur kalır.
- Yaklaşık on renkli, sıkıştırılmış JPG grafikler düzeltilmeyebilir; aynı grafiğin PNG hâli daha iyi sonuç verir.
- Yapay zekâ hata yapabilir. Önemli değerleri görselden kontrol edin.

## Yol haritası

- [ ] Gerçek renk körü öğrencilerle kullanıcı testi
- [ ] Tarayıcı eklentisi: web sayfalarındaki grafikleri yerinde düzeltme
- [ ] Toplu PDF dönüştürme
- [ ] Kalıcı web sitesi olarak yayın

## Geliştirme

Arayüzün kaynağı `frontend/` klasöründedir. Değiştirdikten sonra yeniden derleyin (Node 22 ile denendi):

```powershell
cd frontend
npm ci
npm run build
```

Sonuç `ArKhe/arayuz/` klasörüne yazılır; bu klasör de commit edilir.

`ornekler/` klasöründeki grafiklerin verileri **temsilidir**, gerçek ölçüm değildir.

Plan: [collab/PROJE.md](collab/PROJE.md) · Görevler: [collab/TASKS.md](collab/TASKS.md)
