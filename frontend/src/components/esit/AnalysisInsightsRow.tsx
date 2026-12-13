import { useEffect, useState, type ReactNode } from "react";
import { Check, Copy, FileSpreadsheet, Loader2, Search, Sparkles, Volume2, VolumeX } from "lucide-react";
import { ekrandakiRenkler, type Deger, type HazirYorum, type Renk, type Sayfa, type YorumDurumu } from "../../lib/api";
import { csvMetni, KONTROL, kopyalanacakMetin, okunacakMetin } from "../../lib/yorum";

// Yalnızca "Okunan Değerler" başlığı için: mavi çerçeveli, üst satırı açık mavi tablo
function DegerlerSimgesi() {
  return (
    <svg viewBox="0 0 24 20" className="h-4.5 w-4.5 shrink-0" aria-hidden="true">
      <rect width="24" height="20" rx="1" fill="#4A8AD0" />
      <rect x="1.5" y="1.5" width="5.5" height="5" fill="#A0CDF8" />
      <rect x="8.5" y="1.5" width="14" height="5" fill="#A0CDF8" />
      <rect x="1.5" y="8" width="5.5" height="4.5" fill="#FFFFFF" />
      <rect x="8.5" y="8" width="14" height="4.5" fill="#FFFFFF" />
      <rect x="1.5" y="14" width="5.5" height="4.5" fill="#FFFFFF" />
      <rect x="8.5" y="14" width="14" height="4.5" fill="#FFFFFF" />
    </svg>
  );
}

const KUCUK_DUGME =
  "inline-flex shrink-0 items-center gap-1 rounded-md border bg-card px-2 py-1 text-xs font-medium whitespace-nowrap text-foreground transition-colors hover:bg-muted";

function Kontrol({ gerekli }: { gerekli: boolean }) {
  return gerekli ? (
    <span className="ml-1 rounded bg-highlight px-1.5 py-0.5 text-[11px] font-semibold whitespace-nowrap text-highlight-foreground">{KONTROL}</span>
  ) : null;
}

function Kart({ simge, baslik, sag, children }: { simge: ReactNode; baslik: string; sag?: ReactNode; children: ReactNode }) {
  return (
    <article className="flex min-w-0 flex-col rounded-2xl border bg-card p-5 shadow-panel">
      <header className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="flex items-center gap-2 font-display text-base font-semibold text-foreground">
          {simge}
          {baslik}
        </h3>
        {sag}
      </header>
      <div className="mt-3 flex-1 space-y-3 text-sm leading-relaxed text-foreground">{children}</div>
    </article>
  );
}

const Soluk = ({ children }: { children: ReactNode }) => <p className="text-muted-foreground">{children}</p>;
export const AltBaslik = ({ children }: { children: ReactNode }) => <h4 className="pt-1 text-sm font-semibold text-foreground">{children}</h4>;

const DAVET: Record<Sayfa["durum"], string> = {
  duzeltilemez: "Renklerini düzeltemedik, ama yapay zekâ sana anlatabilir.",
  uyari: "Emin olmadığın yeri yapay zekâ anlatabilir.",
  duzeltildi: "Hâlâ anlaşılmayan bir yer mi var?",
  sorun_yok: "Görseli anlamakta zorlandın mı?",
};

function AciklaDugmesi({ sayfa, bekliyor, onAcikla }: { sayfa: Sayfa; bekliyor: boolean; onAcikla: () => void }) {
  return (
    <>
      <p>{DAVET[sayfa.durum]} Yapay zekâ neyin nerede olduğunu ve renklerin neyi ayırdığını yazar.</p>
      <button
        type="button"
        data-acikla
        disabled={bekliyor}
        onClick={onAcikla}
        className="inline-flex min-h-10 items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground transition-colors hover:bg-primary/90 disabled:opacity-70"
      >
        {bekliyor ? <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" /> : <Sparkles className="h-4 w-4" aria-hidden="true" />}
        {bekliyor ? "Yapay zekâ okuyor…" : "Yapay zekâ ile açıkla"}
      </button>
      <p className="text-xs text-muted-foreground">Basarsan bu sayfanın görseli Google Gemini servisine gönderilir.</p>
    </>
  );
}

export function Aciklama({ yorum }: { yorum: HazirYorum }) {
  return (
    <>
      {yorum.baslik && <p className="font-semibold">{yorum.baslik}</p>}
      <p>
        {yorum.aciklama}
        <Kontrol gerekli={yorum.aciklama_kontrol_gerekli} />
      </p>
      {yorum.ogeler.length > 0 && (
        <>
          <AltBaslik>Görselde ne nerede?</AltBaslik>
          <ul className="list-disc space-y-1.5 pl-5">
            {yorum.ogeler.map((o, i) => (
              <li key={i}>
                {o.yer && <strong>{o.yer}: </strong>}
                {o.ne}
                <Kontrol gerekli={o.kontrol_gerekli} />
              </li>
            ))}
          </ul>
        </>
      )}
    </>
  );
}

export function AciklamaAraclari({ yorum, renkler }: { yorum: HazirYorum; renkler: Renk[] }) {
  const [okuyor, setOkuyor] = useState(false);
  const [kopya, setKopya] = useState<"" | "tamam" | "hata">("");
  const sesVar = "speechSynthesis" in window;

  // Sayfa veya dosya değişince okuma durur
  useEffect(() => () => window.speechSynthesis?.cancel(), []);

  const dinle = () => {
    window.speechSynthesis.cancel();
    if (okuyor) return setOkuyor(false);
    const konusma = new SpeechSynthesisUtterance(okunacakMetin(yorum));
    konusma.lang = "tr-TR";
    // Varsa bilgisayarda yüklü Türkçe ses seçilir: metin ses için internete gitmez
    const sesler = window.speechSynthesis.getVoices().filter((s) => s.lang.toLowerCase().startsWith("tr"));
    konusma.voice = sesler.find((s) => s.localService) ?? sesler[0] ?? null;
    konusma.onend = konusma.onerror = () => setOkuyor(false);
    setOkuyor(true);
    window.speechSynthesis.speak(konusma);
  };

  const kopyala = async () => {
    try {
      await navigator.clipboard.writeText(kopyalanacakMetin(yorum, renkler));
      setKopya("tamam");
    } catch {
      setKopya("hata");
    }
    window.setTimeout(() => setKopya(""), 2000);
  };

  return (
    <div className="flex flex-wrap items-center gap-1.5">
      {sesVar && (
        <button type="button" onClick={dinle} className={KUCUK_DUGME}>
          {okuyor ? <VolumeX className="h-3.5 w-3.5 text-primary" aria-hidden="true" /> : <Volume2 className="h-3.5 w-3.5 text-primary" aria-hidden="true" />}
          {okuyor ? "Durdur" : "Dinle"}
        </button>
      )}
      <button type="button" onClick={() => void kopyala()} className={KUCUK_DUGME}>
        {kopya === "tamam" ? <Check className="h-3.5 w-3.5 text-primary" aria-hidden="true" /> : <Copy className="h-3.5 w-3.5" aria-hidden="true" />}
        <span role="status">{kopya === "tamam" ? "Kopyalandı" : kopya === "hata" ? "Kopyalanamadı" : "Kopyala"}</span>
      </button>
    </div>
  );
}

function DegerTablosu({ yorum }: { yorum: HazirYorum }) {
  const kategoriler = [...new Set(yorum.degerler.map((d) => d.kategori))];
  const seriler = [...new Set(yorum.degerler.map((d) => d.seri))];
  const hucre = (seri: string, kategori: string) => {
    const bulunan = yorum.degerler.filter((d) => d.seri === seri && d.kategori === kategori);
    return bulunan.length
      ? bulunan.map((d, i) => (
          <span key={i}>
            {i > 0 && ", "}
            {d.deger}
            {d.kontrol_gerekli && <Yildiz />}
          </span>
        ))
      : "–";
  };
  const TH = "px-3 py-2 font-semibold";
  const TD = "px-3 py-2 font-mono font-semibold tabular-nums";
  const tekSutun = kategoriler.length === 1; // pasta gibi: her seri bir satır
  return (
    <div className="max-h-96 overflow-auto rounded-lg border" tabIndex={0} role="region" aria-label="Okunan değerler tablosu">
      <table className="w-full border-collapse text-left text-xs">
        <thead className="sticky top-0 bg-muted text-muted-foreground">
          <tr>
            <th scope="col" className={TH}>{tekSutun ? "Veri" : <span className="sr-only">Kategori</span>}</th>
            {tekSutun ? (
              <th scope="col" className={TH}>{kategoriler[0] || "Değer"}</th>
            ) : (
              seriler.map((s) => <th key={s} scope="col" className={TH}>{s || "Değer"}</th>)
            )}
          </tr>
        </thead>
        <tbody className="divide-y divide-border">
          {(tekSutun ? seriler : kategoriler).map((satir) => (
            <tr key={satir}>
              <th scope="row" className="px-3 py-2 font-medium text-foreground">{satir}</th>
              {tekSutun ? (
                <td className={TD}>{hucre(satir, kategoriler[0])}</td>
              ) : (
                seriler.map((s) => <td key={s} className={TD}>{hucre(s, satir)}</td>)
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// Tablodaki tahmini (kontrol gereken) değerin yanındaki sade işaret
const Yildiz = () => (
  <span className="ml-0.5 font-normal text-muted-foreground" title="Tahmini değer">
    *
  </span>
);

/** "46%", "%46", "420 kWh", "1.234,5 kg" gibi bir değerden sayıyı ve birimi ayırır. */
function sayiAyir(metin: string): { sayi: number; birim: string; yuzde: boolean } | null {
  const bulunan = metin.match(/-?\d+(?:[.,]\d+)*/);
  if (!bulunan) return null;
  let s = bulunan[0];
  if (s.includes(".") && s.includes(",")) s = s.replace(/\./g, "").replace(",", ".");
  else if (s.includes(",")) s = s.replace(",", ".");
  else if (/^-?\d{1,3}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, "");
  const sayi = Number(s);
  if (!Number.isFinite(sayi)) return null;
  const yuzde = metin.includes("%");
  const birim = metin.replace(bulunan[0], "").replace("%", "").trim();
  return { sayi, birim, yuzde };
}

const sayiYaz = (n: number) => n.toLocaleString("tr-TR", { maximumFractionDigits: 2 });

/** Tablodaki en yüksek ve en düşük değeri karşılaştıran tek cümle; en az iki sayı yoksa null. */
function gozlemCumlesi(degerler: Deger[], baslik: string): string | null {
  const sayilar = degerler.flatMap((d) => {
    const a = sayiAyir(d.deger);
    return a ? [{ ...a, d, tur: `${a.yuzde ? "%" : ""}|${a.birim}` }] : [];
  });
  // Birimleri karışık tablolarda en sık görülen birimdeki değerler karşılaştırılır
  const sayac = new Map<string, number>();
  for (const s of sayilar) sayac.set(s.tur, (sayac.get(s.tur) ?? 0) + 1);
  const tur = [...sayac].sort((a, b) => b[1] - a[1])[0]?.[0];
  const ayni = sayilar.filter((s) => s.tur === tur);
  if (ayni.length < 2) return null;
  const enYuksek = ayni.reduce((a, b) => (b.sayi > a.sayi ? b : a));
  const enDusuk = ayni.reduce((a, b) => (b.sayi < a.sayi ? b : a));
  const etiket = (d: Deger) => [d.kategori, d.seri].filter(Boolean).join(", ");
  const yaklasik = enYuksek.d.kontrol_gerekli || enDusuk.d.kontrol_gerekli ? "yaklaşık " : "";
  if (enYuksek.sayi === enDusuk.sayi) return `Tablodaki değerler ${yaklasik}eşit: ${enYuksek.d.deger}.`;
  // Değerlerde birim yoksa grafiğin başlığındaki parantezli birim kullanılır: "… tüketimi (kWh)"
  const baslikBirimi = enYuksek.birim || enYuksek.yuzde ? "" : (baslik.match(/\(([^()\s]{1,8})\)\s*$/)?.[1] ?? "");
  const yuzde = enYuksek.yuzde || baslikBirimi === "%";
  const birimAdi = enYuksek.birim || baslikBirimi;
  const birim = yuzde ? " yüzde puan" : birimAdi ? ` ${birimAdi}` : "";
  return (
    `En yüksek değer (${etiket(enYuksek.d)}: ${enYuksek.d.deger}), en düşük değerden ` +
    `(${etiket(enDusuk.d)}: ${enDusuk.d.deger}) ${yaklasik}${sayiYaz(enYuksek.sayi - enDusuk.sayi)}${birim} daha yüksek.`
  );
}

export function Degerler({ yorum, baslik }: { yorum: HazirYorum; baslik?: string }) {
  if (!yorum.degerler.length) return <Soluk>Bu görselde tabloya aktarılacak değer bulunamadı.</Soluk>;
  const gozlem = gozlemCumlesi(yorum.degerler, baslik || yorum.baslik);
  return (
    <>
      <DegerTablosu yorum={yorum} />
      {gozlem && <p data-gozlem>{gozlem}</p>}
      {yorum.degerler.some((d) => d.kontrol_gerekli) && (
        <p className="text-xs text-muted-foreground">* Tahmini değer, grafikten kontrol edin.</p>
      )}
    </>
  );
}

export function CsvDugmesi({ yorum, ad }: { yorum: HazirYorum; ad: string }) {
  return yorum.degerler.length ? (
    <button type="button" onClick={() => csvIndir(yorum, ad)} className={KUCUK_DUGME}>
      <FileSpreadsheet className="h-3.5 w-3.5 text-primary" aria-hidden="true" />
      Tablo İndir
    </button>
  ) : null;
}

export function KullanilamiyorNotu({ neden }: { neden: string }) {
  return (
    <p className="rounded-lg border-2 border-accent p-3 font-medium">
      ⚠ Yapay zekâ şu an kullanılamıyor. {neden} Renk düzeltmesi bundan etkilenmez.
    </p>
  );
}

function csvIndir(yorum: HazirYorum, ad: string) {
  const adres = URL.createObjectURL(new Blob([csvMetni(yorum.degerler)], { type: "text/csv;charset=utf-8" }));
  const bag = document.createElement("a");
  bag.href = adres;
  bag.download = ad;
  bag.click();
  window.setTimeout(() => URL.revokeObjectURL(adres), 1000);
}

export function AnalysisInsightsRow({ sayfa, yorum, onAcikla, csvAdi }: {
  sayfa: Sayfa | null;
  yorum: YorumDurumu;
  onAcikla: () => void;
  csvAdi: string;
}) {
  const hazir = yorum?.durum === "hazir" ? yorum : null;
  const renkler = sayfa ? ekrandakiRenkler(sayfa) : [];

  return (
    <section aria-label="Analiz özeti" className="grid gap-5 lg:grid-cols-2">
      <Kart
        baslik="Grafik açıklaması"
        simge={<Search className="h-4.5 w-4.5 shrink-0 text-bluish-green" aria-hidden="true" />}
        sag={hazir && <AciklamaAraclari yorum={hazir} renkler={renkler} />}
      >
        <div aria-live="polite" className="space-y-3">
          {!sayfa ? (
            <Soluk>İstersen yapay zekâ görseli açıklar; açıklama burada görünecek.</Soluk>
          ) : hazir ? (
            <Aciklama yorum={hazir} />
          ) : (
            <>
              {yorum?.durum === "kullanilamiyor" && <KullanilamiyorNotu neden={yorum.neden} />}
              <AciklaDugmesi sayfa={sayfa} bekliyor={yorum?.durum === "bekliyor"} onAcikla={onAcikla} />
            </>
          )}
        </div>
      </Kart>

      <Kart
        baslik="Okunan Değerler"
        simge={<DegerlerSimgesi />}
        sag={
          hazir && <CsvDugmesi yorum={hazir} ad={csvAdi} />
        }
      >
        {!hazir ? (
          <Soluk>Yapay zekânın okuduğu değerler burada tablo olarak görünecek.</Soluk>
        ) : hazir.grafik_sayisi > 1 ? (
          <>
            <p>Bu sayfada {hazir.grafik_sayisi} grafik bulundu. Değerler karışmasın diye her grafik ayrı okunur.</p>
            <a href="#grafikler" className="inline-block font-semibold text-primary underline underline-offset-2">Grafiklere git</a>
          </>
        ) : (
          <Degerler yorum={hazir} />
        )}
      </Kart>
    </section>
  );
}
