import { useEffect, useRef, useState } from "react";
import { ScanEye, Sparkles } from "lucide-react";
import { AnalysisInsightsRow } from "./components/esit/AnalysisInsightsRow";
import { GrafikOkuma } from "./components/esit/GrafikOkuma";
import { SplitWorkspace } from "./components/esit/SplitWorkspace";
import { UploadZone } from "./components/esit/UploadZone";
import { acikla, KullaniciHatasi, ornekAl, yukle, type Grafik, type Sayfa, type Yorum, type YorumDurumu } from "./lib/api";

const PALET = [
  { hex: "#0072B2", ad: "Mavi" },
  { hex: "#E69F00", ad: "Turuncu" },
  { hex: "#56B4E9", ad: "Açık mavi" },
  { hex: "#F0E442", ad: "Sarı" },
  { hex: "#0F172A", ad: "Koyu" },
];

export default function App() {
  const [dosyaAdi, setDosyaAdi] = useState<string | null>(null);
  const [yukleniyor, setYukleniyor] = useState(false);
  const [hata, setHata] = useState<string | null>(null);
  const [sayfalar, setSayfalar] = useState<Sayfa[]>([]);
  const [secili, setSecili] = useState(0);
  /** Her sayfanın açıklaması ayrı tutulur. */
  const [yorumlar, setYorumlar] = useState<Record<number, YorumDurumu>>({});
  /** Her sayfanın grafikleri ve açıklamaları ayrı tutulur; sırayla okunurken "sira" kaçıncıda olduğunu gösterir. */
  const [grafikler, setGrafikler] = useState<Record<number, Grafik[]>>({});
  const [sira, setSira] = useState<Record<number, { i: number; n: number } | undefined>>({});
  const [yuklemeNo, setYuklemeNo] = useState(0);
  const iptal = useRef<AbortController | null>(null);

  useEffect(() => () => iptal.current?.abort(), []);

  const baslat = async (ad: string, dosyaAl: (signal: AbortSignal) => Promise<File>) => {
    iptal.current?.abort(); // eski dosyanın bekleyen cevapları ekrana yazılmaz
    const kontrol = new AbortController();
    iptal.current = kontrol;
    setDosyaAdi(ad);
    setYukleniyor(true);
    setHata(null);
    setSayfalar([]);
    setSecili(0);
    setYorumlar({});
    setGrafikler({});
    setSira({});
    setYuklemeNo((n) => n + 1);
    document.getElementById("workspace")?.scrollIntoView({ behavior: "smooth" });
    try {
      const sonuc = await yukle(await dosyaAl(kontrol.signal), kontrol.signal);
      if (!kontrol.signal.aborted) setSayfalar(sonuc);
    } catch (h) {
      if (kontrol.signal.aborted) return;
      setHata(h instanceof KullaniciHatasi ? h.message : "Dosya işlenemedi.");
      setDosyaAdi(null);
      document.getElementById("yukleme")?.scrollIntoView({ behavior: "smooth" });
    } finally {
      if (!kontrol.signal.aborted) setYukleniyor(false);
    }
  };

  const sayfayiAcikla = async (no: number) => {
    const kontrol = iptal.current;
    if (!kontrol || yorumlar[no]?.durum === "bekliyor") return;
    setYorumlar((y) => ({ ...y, [no]: { durum: "bekliyor" } }));
    const yorum = await acikla(sayfalar[no], kontrol.signal);
    if (kontrol.signal.aborted) return;
    setYorumlar((y) => ({ ...y, [no]: yorum }));
    if (yorum.durum === "hazir") {
      setGrafikler((g) => ({ ...g, [no]: yorum.grafikler.map((x, i) => ({ ...x, id: `${no}-${i}`, elle: false, yorum: undefined })) }));
    }
  };

  /** Dosya değiştiyse null döner; sayfa değiştiyse cevap yine kendi sayfasına yazılır. */
  const grafigiOku = async (no: number, grafik: Grafik): Promise<Yorum | null> => {
    const kontrol = iptal.current;
    if (!kontrol) return null;
    const yaz = (yorum: YorumDurumu) =>
      setGrafikler((g) => ({ ...g, [no]: (g[no] ?? []).map((x) => (x.id === grafik.id ? { ...x, yorum } : x)) }));
    yaz({ durum: "bekliyor" });
    const yorum = await acikla(sayfalar[no], kontrol.signal, grafik.kutu);
    if (kontrol.signal.aborted) return null;
    yaz(yorum);
    return yorum;
  };

  const hepsiniOku = async (no: number) => {
    const kalan = (grafikler[no] ?? []).filter((g) => g.yorum?.durum !== "hazir");
    for (const [i, grafik] of kalan.entries()) {
      setSira((s) => ({ ...s, [no]: { i: i + 1, n: kalan.length } }));
      const yorum = await grafigiOku(no, grafik);
      if (!yorum) return; // dosya değişti
      if (yorum.durum !== "hazir") break; // hata veya kullanım sınırı: kalanlar gönderilmez
    }
    setSira((s) => ({ ...s, [no]: undefined }));
  };

  const elleSec = (no: number, kutu: Grafik["kutu"]) => {
    const grafik: Grafik = { id: `${no}-elle-${(grafikler[no] ?? []).length}`, baslik: "", kutu, elle: true, yorum: undefined };
    setGrafikler((g) => ({ ...g, [no]: [...(g[no] ?? []), grafik] }));
    void grafigiOku(no, grafik);
  };

  const sayfa = sayfalar[secili] ?? null;
  const sayfaYorumu = yorumlar[secili];
  const ad = (dosyaAdi ?? "gorsel").replace(/\.[^.]+$/, "") + (sayfalar.length > 1 && sayfa ? `_sayfa${sayfa.no}` : "");

  return (
    <div className="flex min-h-screen flex-col">
      <header className="border-b bg-card">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-8 px-6 py-4">
          <a href="/" className="flex shrink-0 items-center gap-2.5 font-display text-xl font-bold whitespace-nowrap text-foreground">
            <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary text-primary-foreground">
              <ScanEye className="h-5 w-5" aria-hidden="true" />
            </span>
            <span>
              Eşit<span className="text-primary">Dijital</span>
            </span>
          </a>
          <nav aria-label="Sayfa bölümleri" className="hidden items-center gap-6 text-sm font-medium text-muted-foreground md:flex">
            {[
              ["#yukleme", "Dosya Yükle"],
              ["#workspace", "Karşılaştırma"],
              ["#analiz-ozeti", "Analiz Özeti"],
            ].map(([adres, metin]) => (
              <a key={adres} href={adres} className="shrink-0 whitespace-nowrap transition-colors hover:text-foreground">
                {metin}
              </a>
            ))}
          </nav>
          <span className="hidden shrink-0 rounded-full border px-3 py-1 font-mono text-xs whitespace-nowrap text-muted-foreground sm:inline">
            Renk düzeltme bu bilgisayarda
          </span>
        </div>
      </header>

      <main className="flex-1">
        <section id="yukleme" className="grid-paper border-b">
          <div className="mx-auto grid max-w-7xl gap-10 px-6 py-12 lg:grid-cols-[1.15fr_1fr] lg:items-center">
            <div className="min-w-0">
              <p className="mb-3 inline-flex items-center gap-2 rounded-full bg-highlight px-3 py-1 text-xs font-semibold text-highlight-foreground">
                <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
                <span>Deuteranopia &amp; Protanopia için</span>
              </p>
              <h1 className="max-w-2xl text-3xl leading-tight font-bold text-balance md:text-5xl">
                Her öğrenci aynı ders notunu <span className="text-primary">aynı netlikte</span> görsün.
              </h1>
              <p className="mt-4 max-w-xl text-base leading-relaxed text-muted-foreground md:text-lg">
                Ekran görüntüsünü veya PDF&apos;i yükle. Kırmızı-yeşil yüzünden karışan renkleri bulup
                ayırt edebileceğin renklere çeviriyoruz. Yetmezse yapay zekâ neyin nerede olduğunu anlatıyor.
              </p>
            </div>
            <UploadZone
              onFile={(f) => void baslat(f.name, async () => f)}
              onOrnek={(o) => void baslat(o, (signal) => ornekAl(o, signal))}
              yukleniyor={yukleniyor}
              hata={hata}
            />
          </div>
        </section>

        <section id="workspace" className="mx-auto max-w-7xl space-y-6 px-6 py-9">
          <p role="status" className="sr-only">
            {yukleniyor
              ? `${dosyaAdi} işleniyor`
              : sayfa
                ? `${dosyaAdi}, ${sayfalar.length} sayfa. Sayfa ${sayfa.no}: ${sayfa.mesaj}`
                : ""}
          </p>
          <SplitWorkspace
            key={`calisma-${yuklemeNo}`}
            sayfalar={sayfalar}
            secili={secili}
            onSec={setSecili}
            dosyaAdi={dosyaAdi}
            indirmeAdi={`${ad}_duzeltilmis.png`}
            yukleniyor={yukleniyor}
          />
          <div id="analiz-ozeti" className="pt-2">
            <AnalysisInsightsRow
              key={`ozet-${yuklemeNo}-${secili}`}
              sayfa={sayfa}
              yukleniyor={yukleniyor}
              yorum={sayfaYorumu}
              onAcikla={() => void sayfayiAcikla(secili)}
              csvAdi={`${ad}_degerler.csv`}
            />
          </div>
          {sayfa && sayfaYorumu?.durum === "hazir" && (
            <GrafikOkuma
              key={`grafik-${yuklemeNo}-${secili}`}
              sayfa={sayfa}
              yorum={sayfaYorumu}
              grafikler={grafikler[secili] ?? []}
              sira={sira[secili]}
              onOku={(g) => void grafigiOku(secili, g)}
              onHepsi={() => void hepsiniOku(secili)}
              onElle={(k) => elleSec(secili, k)}
              ad={ad}
            />
          )}
        </section>
      </main>

      <footer className="border-t bg-card">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-5 text-xs text-muted-foreground">
          <span>Yeni renkler, renk körü dostu Okabe-Ito paletinden ve tonlarından seçilir</span>
          <span className="flex items-center gap-1.5" role="img" aria-label="Okabe-Ito paletinden renkler">
            {PALET.map((r) => (
              <span key={r.hex} title={r.ad} className="h-4 w-4 rounded" style={{ background: r.hex }} />
            ))}
          </span>
        </div>
      </footer>
    </div>
  );
}
