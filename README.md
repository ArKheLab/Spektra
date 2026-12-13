# EşitDijital

Kırmızı-yeşil renk körü üniversite öğrencileri için ders materyali asistanı. Öğrenci bir görsel veya PDF yükler; sistem ayırt edilemeyen renkleri bulur ve okunabilir hale getirir. Solda orijinal, sağda düzeltilmiş hali görünür.

## Neler yapıyor?

- **Yükleme:** PNG, JPG veya PDF. En fazla 20 MB, PDF en fazla 5 sayfa. 1200 pikselden geniş görseller küçültülür.
- **Karışan renkleri bulma:** Ana renkler K-Means (makine öğrenmesi) ile gruplanır, kırmızı ve yeşil körlüğü simülasyonunda birbirine yaklaşan çiftler ölçülür.
- **Düzeltme:** Yalnızca karışan renkler, ayırt edilebilen renklere çevrilir. Sonuç yeniden ölçülür; renkler hâlâ karışıyorsa uyarı çıkar.
- **Rapor:** Renk farkı, siyah-beyaz baskı için parlaklık farkı ve zeminle kontrast.
- **Karşılaştırma:** Yan yana veya sürgüyle.
- **Siyah-beyaz önizleme** ve düzeltilmiş görseli **PNG olarak indirme** (PDF'te her sayfa ayrı).
- **Yapay zekâ ile açıklama (isteğe bağlı):** Grafik, şema, harita veya fotoğrafta neyin nerede olduğunu Türkçe anlatır. Grafikteki değerleri tabloya döker; görselde yazılı olmayan, eksenden okunan değerler "kontrol et" işareti taşır. Açıklama sesli dinlenebilir, kopyalanabilir; değerler CSV olarak indirilebilir.
- **Bir sayfada birden çok grafik:** Yapay zekâ grafiklerin yerini bulur (en fazla 8), sonra her grafik ayrı okunur; böylece değerler birbirine karışmaz. Grafikler tek tek veya sırayla okutulabilir. Yer bulunamazsa ya da yanlışsa öğrenci grafiğin çevresine kendisi kutu çizer. ([örnek ekran](collab/reports/coklu-grafik.png))
- **Renk geçişli görseller** (3B yüzey, ısı haritası, fotoğraf) değiştirilmez, uyarı verilir. Yapay zekâ bunları da anlatabilir.

![Solda orijinal kırmızı-yeşil grafik, sağda düzeltilmiş hali, altta rapor ve yapay zekâ açıklaması](collab/reports/arayuz.png)

## Çalıştırma

Python 3.13 ile, proje klasöründe (Windows PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn ArKhe.sunucu:app
```

Tarayıcıda http://127.0.0.1:8000 adresini açın. Önceki sade arayüz http://127.0.0.1:8000/eski adresindedir. Testler: `.venv\Scripts\python -m pytest`

Derlenmiş arayüz `ArKhe/arayuz/` klasöründe hazırdır, çalıştırmak için Node gerekmez.

### Yapay zekâ anahtarı (isteğe bağlı)

Anahtar olmadan renk düzeltme, rapor ve indirme çalışır; yalnızca açıklama bölümü "Yapay zekâ şu an kullanılamıyor" yazar.

1. [Google AI Studio](https://aistudio.google.com/apikey) üzerinden bir Gemini API anahtarı alın.
2. Proje klasöründe `.env` adlı bir dosya oluşturup içine şu satırı yazın:

   ```
   GEMINI_API_KEY=buraya_kendi_anahtariniz
   ```

`.env` dosyası `.gitignore` içindedir. Anahtarınızı kimseyle paylaşmayın, depoya eklemeyin. Model ve bekleme süresi `ArKhe/ayarlar.json` dosyasından değiştirilir.

## Nasıl çalışıyor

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

Renk simülasyonu [daltonlens](https://pypi.org/project/daltonlens/) kütüphanesiyle yapılır. Kendi modelimizi eğitmedik; açıklamayı hazır bir görsel model (Gemini) yazar.

## Gizlilik

- Renk düzeltme bilgisayarınızda yapılır. Dosya yüklemek dışarıya hiçbir şey göndermez.
- Yalnızca "Yapay zekâ ile açıkla" veya "oku" düğmelerine basınca o sayfanın görseli ve ölçülen renklerin listesi Google'ın Gemini servisine gider. Tek grafik okunurken de sayfanın tamamı gönderilir, çünkü lejant grafiğin dışında olabilir. Kişisel bilgi içeren görsellerde bu düğmeleri kullanmayın.
- "Dinle" düğmesi tarayıcının ses özelliğini kullanır. Bilgisayarda Türkçe ses yüklü değilse bazı tarayıcılar açıklama metnini kendi çevrimiçi ses servisine gönderebilir.
- Yüklenen görseller uygulama tarafından saklanmaz. Yapay zekânın yazdığı cevaplar, aynı görsel yeniden sorulmasın diye bilgisayarınızdaki `.cache/` klasöründe tutulur; silebilirsiniz.

## Kapsam ve bilinen sınırlar

- Yalnızca kırmızı-yeşil renk körlüğü (protanopia ve deuteranopia). Gerçek renk körü kullanıcılarla henüz denenmedi.
- En iyi sonuç sade, düz renkli çubuk, çizgi ve pasta grafiklerde alınır.
- Siyah, beyaz ve gri yazılar değişmez. Karışan bir renkle yazılmış yazılar o renkle birlikte değişir. Görseldeki yazılarda eski renk adları geçebilir ("kırmızı çizgi" gibi).
- **Renkli zemindeki siyah yazılar (HATA-10):** Yazının ekran yumuşatmasından gelen renkli kenar pikselleri, altındaki renkle birlikte değişebilir. Yazı okunur kalır.
- **Çok serili JPG grafikler (HATA-13):** Yaklaşık on renkli, sıkıştırılmış JPG grafikler "çok fazla renk" veya "renk geçişi var" denerek düzeltilmeyebilir. Aynı grafiğin PNG hali daha iyi sonuç verir.
- Çok renkli grafiklerde siyah-beyaz baskı için parlaklık farkı her çiftte yeterli olmayabilir; ekranda yazılır.
- Çok grafikli sayfada her grafik ayrı bir Gemini isteğidir. Google geçici hata verirse yedek model de denenir, yani bir okuma iki istek harcayabilir. Kullanım sınırı dolarsa sıra durur, okunanlar ekranda kalır.
- Grafiğin çevresine elle kutu çizmek fare veya dokunmatik ekran ister, klavyeyle yapılamaz.
- Yapay zekâ hata yapabilir ve cevabı gecikebilir. Önemli değerleri görselden kontrol edin.

## Örnek veriler

`ornekler/` klasöründeki grafiklerin bütün verileri **temsilidir**, gerçek ölçüm değildir. Çok grafikli deneme sayfaları ve doğru değerleri `ornekler/coklu/` klasöründedir.

## Geliştirme

Arayüzün kaynağı `frontend/` klasöründedir (React, Vite, Tailwind). Değiştirdikten sonra yeniden derleyin (Node 22 ile denendi):

```powershell
cd frontend
npm ci
npm run build
```

Komut tip kontrolü yapar ve sonucu `ArKhe/arayuz/` klasörüne yazar; bu klasör de commit edilir.

Arayüzün tasarım kuralları [DESIGN.md](DESIGN.md) dosyasındadır. Yazı tipi Atkinson Hyperlegible Next, SIL Open Font License 1.1 ile dağıtılır; lisansı yazı tipiyle aynı klasördedir (`frontend/public/assets/`).

Plan: [collab/PROJE.md](collab/PROJE.md) · Görevler: [collab/TASKS.md](collab/TASKS.md)
