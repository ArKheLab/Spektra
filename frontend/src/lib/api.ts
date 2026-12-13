/** Python sunucusunun (ArKhe/sunucu.py) verdiği cevapların yapısı ve istekler. */

export interface Renk {
  ad: string;
  hex: string;
}

export interface RenkCifti {
  a: Renk;
  b: Renk;
  once: number;
  sonra: number;
  ayristi: boolean;
}

export interface Rapor {
  esik: number;
  ciftler: RenkCifti[];
  parlaklik: {
    esik: number;
    cift_sayisi: number;
    yeterli_sayisi: number;
    en_dusuk: { a: Renk; b: Renk; fark: number } | null;
    yeterli: boolean;
  };
  zemin: string;
  kontrast_esik: number;
  kontrast: (Renk & { oran: number; degisti: boolean; yeterli: boolean })[];
}

export type SayfaDurumu = "duzeltildi" | "uyari" | "duzeltilemez" | "sorun_yok";

export interface Sayfa {
  no: number;
  /** Görseller "data:image/png;base64,..." adresi olarak gelir. */
  orijinal: string;
  duzeltilmis: string;
  siyah_beyaz: string | null;
  durum: SayfaDurumu;
  mesaj: string;
  degisimler: { eski: Renk; yeni: Renk; not: string }[];
  renkler: (Renk & { yeni: Renk | null })[];
  rapor: Rapor | null;
}

export interface Deger {
  seri: string;
  kategori: string;
  deger: string;
  kontrol_gerekli: boolean;
}

/** Görseldeki yer: [x0, y0, x1, y1], görselin genişliğine ve yüksekliğine oranla 0-1 arası. */
export type Kutu = [number, number, number, number];

export interface HazirYorum {
  durum: "hazir";
  onbellekten: boolean;
  grafik_mi: boolean;
  grafik_sayisi: number;
  baslik: string;
  aciklama: string;
  aciklama_kontrol_gerekli: boolean;
  ogeler: { yer: string; ne: string; renk_no: number; kontrol_gerekli: boolean }[];
  seriler: { ad: string; renk_no: number; kontrol_gerekli: boolean }[];
  degerler: Deger[];
  /** Yalnızca birden çok grafik varsa dolu. */
  grafikler: { baslik: string; kutu: Kutu }[];
}

export type Yorum = HazirYorum | { durum: "kullanilamiyor"; neden: string };
export type YorumDurumu = Yorum | { durum: "bekliyor" } | undefined;

/** Sayfadaki tek bir grafik ve onun kendi açıklaması. */
export interface Grafik {
  id: string;
  baslik: string;
  kutu: Kutu;
  /** Yerini öğrenci çizdi. */
  elle: boolean;
  yorum: YorumDurumu;
}

export const EN_FAZLA_BOYUT = 20 * 1024 * 1024;

/** Mesajı kullanıcıya gösterilebilen hata. */
export class KullaniciHatasi extends Error {}

const SUNUCU_YOK = "Sunucuya ulaşılamadı. Uygulamanın çalıştığından emin olun.";

export async function yukle(dosya: File, signal: AbortSignal): Promise<Sayfa[]> {
  if (dosya.size > EN_FAZLA_BOYUT) {
    throw new KullaniciHatasi("Dosya çok büyük. En fazla 20 MB yükleyebilirsiniz.");
  }
  const form = new FormData();
  form.append("dosya", dosya);
  let cevap: Response;
  try {
    cevap = await fetch("/api/yukle", { method: "POST", body: form, signal });
  } catch (hata) {
    if (signal.aborted) throw hata;
    throw new KullaniciHatasi(SUNUCU_YOK);
  }
  const veri = await cevap.json().catch(() => null);
  if (!cevap.ok || !Array.isArray(veri?.sayfalar) || !veri.sayfalar.length) {
    throw new KullaniciHatasi(typeof veri?.detail === "string" ? veri.detail : "Dosya işlenemedi.");
  }
  return veri.sayfalar;
}

export async function ornekAl(ad: string, signal: AbortSignal): Promise<File> {
  let cevap: Response;
  try {
    cevap = await fetch("/ornekler/" + encodeURIComponent(ad), { signal });
  } catch (hata) {
    if (signal.aborted) throw hata;
    throw new KullaniciHatasi(SUNUCU_YOK);
  }
  if (!cevap.ok) throw new KullaniciHatasi("Örnek dosya bulunamadı.");
  return new File([await cevap.blob()], ad);
}

/** Ekranda görünen renkler: değişen renklerin yenisi, diğerlerinin kendisi. */
export function ekrandakiRenkler(s: Sayfa): Renk[] {
  return s.renkler.map((r) => r.yeni || r);
}

/**
 * Öğrencinin ekranda gördüğü görseli ve renkleri gönderir; yapay zekânın söylediği renkler ekrana uyar.
 * Görsel baytları ve renk sırası değişirse sunucudaki hazır (önbellekteki) cevap kullanılmaz.
 * kutu verilirse sunucu sayfanın yalnızca o bölgesindeki grafiği okutur.
 */
export async function acikla(s: Sayfa, signal: AbortSignal, kutu?: Kutu): Promise<Yorum> {
  try {
    const form = new FormData();
    form.append("dosya", await (await fetch(s.duzeltilmis)).blob(), "sayfa.png");
    form.append("renkler", JSON.stringify(ekrandakiRenkler(s)));
    if (kutu) form.append("kutu", JSON.stringify(kutu));
    const cevap = await fetch("/api/acikla", { method: "POST", body: form, signal });
    if (cevap.status === 400) return { durum: "kullanilamiyor", neden: (await cevap.json()).detail };
    if (!cevap.ok) throw new Error();
    return await cevap.json();
  } catch {
    return { durum: "kullanilamiyor", neden: "Sunucuya ulaşılamadı." };
  }
}
