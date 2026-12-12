# EşitDijital

Kırmızı-yeşil renk körü üniversite öğrencileri için ders materyali asistanı. Öğrenci bir görsel veya PDF yükler; sistem ayırt edilemeyen renkleri bulur ve okunabilir hale getirir. Solda orijinal, sağda düzeltilmiş hali görünür.

> **Durum:** Geliştirme aşamasında. Henüz çalışan bir sürüm yok; aşağıdakiler hedeflenen özelliklerdir.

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

## Örnek veriler

`ornekler/` klasörüne eklenecek grafiklerdeki bütün veriler **temsilidir**, gerçek ölçüm değildir.

## Geliştirme

Plan: [collab/PROJE.md](collab/PROJE.md) · Görevler: [collab/TASKS.md](collab/TASKS.md)
