import { useEffect, useState, type ReactNode } from "react";
import { AlertTriangle, Check, Copy, FileSpreadsheet, Loader2, Scale, Sparkles, Volume2, VolumeX } from "lucide-react";
import { ekrandakiRenkler, type HazirYorum, type Renk, type Sayfa, type YorumDurumu } from "../../lib/api";
import { csvMetni, KONTROL, kopyalanacakMetin, okunacakMetin } from "../../lib/yorum";

const KUCUK_DUGME =
  "inline-flex shrink-0 items-center gap-1 rounded-md border bg-card px-2 py-1 text-xs font-medium whitespace-nowrap text-foreground transition-colors hover:bg-muted";

const sayi = (x: number) => x.toLocaleString("tr-TR", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

function RenkAdi({ renk }: { renk: Renk }) {
  return (
    <span className="whitespace-nowrap">
      <span className="mr-1 inline-block h-3.5 w-3.5 rounded-sm border border-muted-foreground align-[-2px]" style={{ background: renk.hex }} />
      {renk.ad}
    </span>
  );
}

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

function Sorunlar({ sayfa }: { sayfa: Sayfa }) {
  const { rapor, degisimler } = sayfa;
  const sorunlu = sayfa.durum === "duzeltilemez" || sayfa.durum === "uyari";
  return (
    <>
      <p className={sorunlu ? "rounded-lg border-2 border-accent p-3 font-medium" : undefined}>
        {sorunlu && "⚠ "}
        {sayfa.mesaj}
      </p>
      {rapor && (
        <>
          <ul className="space-y-2" aria-label="Karışan renk çiftleri">
            {rapor.ciftler.map((c, i) => (
              <li key={i} className="rounded-lg border bg-muted/40 p-3 text-xs">
                <div className="flex flex-wrap items-center justify-between gap-x-2 font-semibold">
                  <span>
                    <RenkAdi renk={c.a} /> ile <RenkAdi renk={c.b} />
                  </span>
                  <span>{c.ayristi ? "✓ Ayrıştı" : "⚠ Hâlâ yakın"}</span>
                </div>
                <p className="mt-1 text-muted-foreground">
                  Renk farkı {sayi(c.once)} idi, düzeltmeden sonra {sayi(c.sonra)}.
                </p>
              </li>
            ))}
          </ul>
          <p className="text-xs text-muted-foreground">
            Renk körü gözüyle ölçülen fark (ΔE). {rapor.esik} ve üzeri ayrışmış sayılır.
          </p>
        </>
      )}
      {degisimler.length > 0 && (
        <>
          <AltBaslik>Değişen renkler</AltBaslik>
          <ul className="space-y-1 text-xs">
            {degisimler.map((d, i) => (
              <li key={i}>
                <RenkAdi renk={d.eski} /> → <RenkAdi renk={d.yeni} />
                {d.not && ` (${d.not})`}
              </li>
            ))}
          </ul>
          <p className="text-xs text-muted-foreground">Görseldeki yazılarda eski renk adları geçebilir.</p>
        </>
      )}
      {rapor && (
        <>
          <AltBaslik>Siyah-beyaz baskı için parlaklık farkı</AltBaslik>
          <div className="text-xs">
            {rapor.parlaklik.en_dusuk ? (
              <>
                <p>
                  {rapor.parlaklik.yeterli ? "✓ Yeterli" : "⚠ Sınırlı, bazı renkler birbirine benzeyebilir"}
                  {rapor.parlaklik.cift_sayisi > 1 && ` (${rapor.parlaklik.cift_sayisi} çiftten ${rapor.parlaklik.yeterli_sayisi} tanesi yeterli)`}
                </p>
                <p>
                  En yakın: <RenkAdi renk={rapor.parlaklik.en_dusuk.a} /> ile <RenkAdi renk={rapor.parlaklik.en_dusuk.b} />, fark{" "}
                  {sayi(rapor.parlaklik.en_dusuk.fark)}
                </p>
                <p className="text-muted-foreground">{rapor.parlaklik.esik} ve üzeri yeterli sayılır.</p>
              </>
            ) : (
              <p>Karşılaştırılacak ikinci bir renkli seri yok.</p>
            )}
          </div>
          <AltBaslik>Zeminle kontrast (zemin: {rapor.zemin})</AltBaslik>
          <ul className="space-y-1 text-xs">
            {rapor.kontrast.map((k, i) => (
              <li key={i}>
                <RenkAdi renk={k} />
                {!k.degisti && " (değiştirilmedi)"}: {sayi(k.oran)} {k.yeterli ? "✓ Yeterli" : "⚠ Düşük, ince çizgi ve yazıda soluk kalabilir"}
              </li>
            ))}
            <li className="text-muted-foreground">{rapor.kontrast_esik} ve üzeri yeterli sayılır.</li>
          </ul>
        </>
      )}
    </>
  );
}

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

export function Aciklama({ yorum, sayfa, renkler }: { yorum: HazirYorum; sayfa: Sayfa; renkler: Renk[] }) {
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
                {renkler[o.renk_no] && (
                  <>
                    {" "}
                    (<RenkAdi renk={renkler[o.renk_no]} />)
                  </>
                )}
                <Kontrol gerekli={o.kontrol_gerekli} />
              </li>
            ))}
          </ul>
        </>
      )}
      {yorum.seriler.some((s) => renkler[s.renk_no]) && (
        <>
          <AltBaslik>{sayfa.degisimler.length ? "Düzeltilmiş grafikte" : "Grafikte"} hangi renk neyi gösteriyor?</AltBaslik>
          <ul className="space-y-1">
            {yorum.seriler.map((s, i) => (
              <li key={i}>
                {renkler[s.renk_no] && (
                  <>
                    <RenkAdi renk={renkler[s.renk_no]} />:{" "}
                  </>
                )}
                <strong>{s.ad}</strong>
                <Kontrol gerekli={s.kontrol_gerekli} />
              </li>
            ))}
          </ul>
        </>
      )}
      <p className="text-xs text-muted-foreground">Bu bölümü yapay zekâ yazdı, hata yapabilir. Önemli bilgileri görselden kontrol et.</p>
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
      {yorum.onbellekten && <span className="rounded-full border px-2 py-0.5 text-xs text-muted-foreground">önbellekten</span>}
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
            <Kontrol gerekli={d.kontrol_gerekli} />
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

export function Degerler({ yorum }: { yorum: HazirYorum }) {
  if (!yorum.degerler.length) return <Soluk>Bu görselde tabloya aktarılacak değer bulunamadı.</Soluk>;
  return (
    <>
      <DegerTablosu yorum={yorum} />
      <p className="text-xs text-muted-foreground">
        Değerleri yapay zekâ okudu. &quot;{KONTROL}&quot; yazanlar görselde yazılı olmayabilir veya emin olunmayan değerlerdir.
      </p>
    </>
  );
}

export function CsvDugmesi({ yorum, ad }: { yorum: HazirYorum; ad: string }) {
  return yorum.degerler.length ? (
    <button type="button" onClick={() => csvIndir(yorum, ad)} className={KUCUK_DUGME}>
      <FileSpreadsheet className="h-3.5 w-3.5 text-primary" aria-hidden="true" />
      CSV indir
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

export function AnalysisInsightsRow({ sayfa, yukleniyor, yorum, onAcikla, csvAdi }: {
  sayfa: Sayfa | null;
  yukleniyor: boolean;
  yorum: YorumDurumu;
  onAcikla: () => void;
  csvAdi: string;
}) {
  const hazir = yorum?.durum === "hazir" ? yorum : null;
  const renkler = sayfa ? ekrandakiRenkler(sayfa) : [];
  const ciftSayisi = sayfa?.rapor?.ciftler.length ?? 0;

  return (
    <section aria-label="Analiz özeti" className="grid gap-5 lg:grid-cols-3">
      <Kart
        baslik="Tespit edilen sorunlar"
        simge={<AlertTriangle className="h-4.5 w-4.5 shrink-0 text-accent" aria-hidden="true" />}
        sag={ciftSayisi > 0 && <span className="font-mono text-xs text-muted-foreground">{ciftSayisi} karışan çift</span>}
      >
        {sayfa ? <Sorunlar sayfa={sayfa} /> : <Soluk>{yukleniyor ? "Karışan renkler aranıyor…" : "Analiz sonrası burada listelenecek."}</Soluk>}
      </Kart>

      <Kart
        baslik="Grafik açıklaması"
        simge={<Sparkles className="h-4.5 w-4.5 shrink-0 text-bluish-green" aria-hidden="true" />}
        sag={hazir && <AciklamaAraclari yorum={hazir} renkler={renkler} />}
      >
        <div aria-live="polite" className="space-y-3">
          {!sayfa ? (
            <Soluk>İstersen yapay zekâ görseli açıklar; açıklama burada görünecek.</Soluk>
          ) : hazir ? (
            <Aciklama yorum={hazir} sayfa={sayfa} renkler={renkler} />
          ) : (
            <>
              {yorum?.durum === "kullanilamiyor" && <KullanilamiyorNotu neden={yorum.neden} />}
              <AciklaDugmesi sayfa={sayfa} bekliyor={yorum?.durum === "bekliyor"} onAcikla={onAcikla} />
            </>
          )}
        </div>
      </Kart>

      <Kart
        baslik="Okunan değerler"
        simge={<Scale className="h-4.5 w-4.5 shrink-0 text-primary" aria-hidden="true" />}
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
