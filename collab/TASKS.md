# Gorev Panosu - EsitDijital

Durumlar: TODO, DOING, REVIEW, DONE, BLOCKED
Son guncelleme: 2026-12-12. Ayrintilar: `PROJE.md`. Kontrol gecmeden sonraki asamaya gecilmez.

| ID | Gorev | Sahip | Durum | Kontrol / not |
|----|-------|-------|-------|---------------|
| TASK-001 | Asama 1: ornek dosyalar, yukleme (gorsel + PDF), kucultme, simulasyon, sol/sag iskelet | Claude | REVIEW | Kontrol gecti: kirmizi/yesil farki 71,8 -> 5,0; gri en fazla 0,40 (< 0,5); simulasyon ekranda gosterilmez, yalnizca olcum icin |
| TASK-002 | Asama 2: K-Means, karisan cift raporu, renk gecisi uyarisi | Claude | REVIEW | Kontrol gecti: ciftler bulunuyor, gradyanda uyari cikiyor |
| TASK-003 | Asama 3: Okabe-Ito boyama, tekrar simulasyonla dogrulama | Claude | REVIEW | Kontrol gecti: kirmizi/yesil farki 5,0 -> 57,6; karismayan renklere dokunulmaz; parlaklik (L* >= 20) ve kontrast (>= 3) ana ornekte saglaniyor, saglanamazsa ekranda yazar; yeni renkler digerleriyle karismiyor; mavi-mor gibi ciftler de bulunuyor; soluk zemin gecisi engel degil; toplam 73 test. Ekran: `reports/rapor.png`, `reports/siyah-beyaz.png` |
| TASK-004 | Asama 4: Gemini, JSON semasi, aciklama, deger tablosu, onbellek, cokmeme | Claude | REVIEW | Kontrol gecti: 3 ornekte baslik, renk eslesmesi ve degerler dogru; anahtar/baglanti yoksa uyari cikar, duzeltme calisir; gorsel yalnizca dugmeye basilinca gonderilir; model `ArKhe/ayarlar.json`. Ekran: `reports/yapay-zeka.png` |
| TASK-005 | Asama 5: yeni arayuz (React, `frontend/`; derlenmisi `ArKhe/arayuz/`) | Claude | REVIEW | Dal `claude/frontend`. Eski arayuz `/eski`. Ekran: `reports/arayuz.png` |
| TASK-006 | Testleri gozden gecirme, hata ve guvenlik (.env) taramasi | Codex | REVIEW | Codex 4 hata buldu (`reports/bugs-001.md`). Claude: 01, 02, 04 duzeltildi; 03 hata sayilmadi, testinin beklentisi degisti. Otomatik testler 122/122 |
| TASK-007 | README'yi tamamlama, 600 karakterlik aciklama, slaytlar, 60 sn video senaryosu | Gemini | TODO | README guncellendi (Claude, 13.12); kalan: aciklama, slaytlar, video. Yalnizca biten ozellikler "yaptik" diye yazilir |
| TASK-008 | 2. test turu: duzeltilen hatalar ve her gorseli anlatan yapay zeka | Claude | REVIEW | Codex 05, 06, 07, 08, 09, 11'i, Claude 12'yi duzeltti. 10 ve 13 acik, teslimden sonra (README'de yazili). Otomatik testler 162/162. Rapor `reports/bugs-002.md` |
| TASK-009 | Bir sayfada birden cok grafigi ayri ayri okuma | Claude | REVIEW | Dal `claude/coklu-grafik`. Gercek Gemini: 4 grafikli sayfa 23/23, ortak lejantli sayfada Matematik 6/6; Tarih grafigi istek siniri doldugu icin denenmedi. Ekran: `reports/coklu-grafik.png` |
| TASK-010 | Arayuzun gorsel tasarimini yenileme (islev ayni) | Claude | REVIEW | Dal `claude/tasarim`, kurallar `DESIGN.md`. Onceki gorunum: etiket `yedek-tasarim-oncesi` |
