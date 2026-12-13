import { useEffect, useRef, useState } from "react";
import { GrafikOkuma } from "./components/esit/GrafikOkuma";
import { RaporMetni, RenkSeridi } from "./components/esit/Rapor";
import { SplitWorkspace } from "./components/esit/SplitWorkspace";
import { UploadZone } from "./components/esit/UploadZone";
import { acikla, KullaniciHatasi, ornekAl, yukle, type Grafik, type Sayfa, type Yorum, type YorumDurumu } from "./lib/api";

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
    window.scrollTo(0, 0); // sonuç ekranın üstünden başlar
    if (!dosyaAdi) requestAnimationFrame(() => document.getElementById("sonuc")?.focus()); // basılan örnek düğmesi ekrandan kalktı
    try {
      const sonuc = await yukle(await dosyaAl(kontrol.signal), kontrol.signal);
      if (!kontrol.signal.aborted) setSayfalar(sonuc);
    } catch (h) {
      if (kontrol.signal.aborted) return;
      setHata(h instanceof KullaniciHatasi ? h.message : "Dosya işlenemedi.");
      setDosyaAdi(null);
      window.scrollTo(0, 0);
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

  const yukleme = (
    <UploadZone
      onFile={(f) => void baslat(f.name, async () => f)}
      onOrnek={(o) => void baslat(o, (signal) => ornekAl(o, signal))}
      hata={hata}
      dosyaAdi={dosyaAdi}
    />
  );

  return (
    <div className="mx-auto flex min-h-screen max-w-[90rem] flex-col px-5 sm:px-8">
      <header className="flex flex-wrap items-center gap-x-8 gap-y-2 border-b py-3">
        <a href="/" className="flex shrink-0 items-center gap-2.5 text-baslik font-bold">
          <svg viewBox="0 0 24 24" className="h-6 w-6" aria-hidden="true">
            <rect width="24" height="24" rx="2" className="fill-lacivert" />
            <path d="M6 9.5h12M6 14.5h12" stroke="#fff" strokeWidth="2.5" />
          </svg>
          EşitDijital
        </a>
        {dosyaAdi && yukleme}
      </header>

      <p role="status" className="sr-only">
        {yukleniyor
          ? `${dosyaAdi} işleniyor`
          : sayfa
            ? `${dosyaAdi}, ${sayfalar.length} sayfa. Sayfa ${sayfa.no}: ${sayfa.mesaj}`
            : ""}
      </p>

      {dosyaAdi ? (
        <main id="sonuc" tabIndex={-1} className="flex-1 py-6">
          <SplitWorkspace
            key={`calisma-${yuklemeNo}`}
            sayfalar={sayfalar}
            secili={secili}
            onSec={setSecili}
            dosyaAdi={dosyaAdi}
            indirmeAdi={`${ad}_duzeltilmis.png`}
          />
          {sayfa && (
            <div className="mt-8">
              <RenkSeridi sayfa={sayfa} />
              <RaporMetni
                key={`ozet-${yuklemeNo}-${secili}`}
                sayfa={sayfa}
                yorum={sayfaYorumu}
                onAcikla={() => void sayfayiAcikla(secili)}
                csvAdi={`${ad}_degerler.csv`}
              />
              {sayfaYorumu?.durum === "hazir" && (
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
            </div>
          )}
        </main>
      ) : (
        <main className="flex-1 space-y-7 py-8 sm:py-10">
          <h1 className="max-w-[24em] text-giris font-bold text-balance">
            Grafiklerde birbirine karışan kırmızı ve yeşili, ayırt edebileceğin renklere çevirir.
          </h1>
          {yukleme}
        </main>
      )}

      <footer className="border-t py-5 text-kucuk text-gri">
        Renk düzeltme bu bilgisayarda yapılır. Yeni renkler, renk körleri için hazırlanmış Okabe-Ito paletinden ve tonlarından seçilir.
      </footer>
    </div>
  );
}
