# EşitDijital

Kırmızı-yeşil renk körü üniversite öğrencileri için ders materyali asistanı. Öğrenci bir görsel veya PDF yükler; sistem ayırt edilemeyen renkleri bulur ve okunabilir hale getirir. Solda orijinal, sağda düzeltilmiş hali görünür.

> **Durum:** Geliştirme aşamasında. Şu an çalışan: görsel/PDF yükleme, karışan renkleri bulma, düzeltme, renk geçişi uyarısı, siyah-beyaz önizleme ve renk erişilebilirliği raporu. Yapay zekâ (lejant okuma, Türkçe açıklama) henüz yok.

![Solda orijinal kırmızı-yeşil grafik, sağda düzeltilmiş hali](collab/reports/rapor.png)

## Çalıştırma

Python 3.13 ile, proje klasöründe (Windows PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn ArKhe.sunucu:app
```

Tarayıcıda http://127.0.0.1:8000 adresini açın. Testler: `.venv\Scripts\python -m pytest`

## Nasıl çalışacak

```mermaid
flowchart LR
    A[Görsel veya PDF yükle] --> B{Renk geçişi var mı?}
    B -- Var --> C[Uyar, orijinali değiştirme]
    B -- Yok --> D[Karışan renkleri ölç]
    D --> E[Yapay zekâ: lejant ve açıklama]
    E --> F[Karışan renkleri yeniden boya]
    F --> G[Simülasyonla doğrula]
    G --> H[Sol: orijinal, sağ: düzeltilmiş]
```

Yapay zekâ servisi kullanılamazsa tespit, simülasyon ve düzeltme onsuz çalışacak şekilde tasarlanıyor.

## Kapsam

- Yalnızca kırmızı-yeşil renk körlüğü (deuteranopia, ikinci seçenek protanopia).
- Yalnızca sade, düz renkli çubuk, çizgi ve pasta grafikler. Gradyanlı, gölgeli, 3B görseller ve fotoğraflar düzeltilmez, uyarı verilir.

- Yazılar siyah, beyaz veya gri ise değişmez. Karışan bir renkle yazılmış yazılar, o renkle birlikte yeni renge geçer.

## Örnek veriler

`ornekler/` klasöründeki grafiklerin bütün verileri **temsilidir**, gerçek ölçüm değildir.

## Geliştirme

Plan: [collab/PROJE.md](collab/PROJE.md) · Görevler: [collab/TASKS.md](collab/TASKS.md)
