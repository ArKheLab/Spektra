import { useEffect, useRef, useState, type PointerEvent } from "react";
import { Crop, Layers, Loader2, Sparkles, X } from "lucide-react";
import { ekrandakiRenkler, type Grafik, type HazirYorum, type Kutu, type Sayfa } from "../../lib/api";
import { Aciklama, AciklamaAraclari, AltBaslik, CsvDugmesi, Degerler, KullanilamiyorNotu } from "./AnalysisInsightsRow";

const ANA = "inline-flex min-h-10 items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground transition-colors hover:bg-primary/90 disabled:opacity-60";
const IKINCI = "inline-flex min-h-10 items-center gap-2 rounded-lg border bg-card px-4 py-2 text-sm font-semibold text-foreground transition-colors hover:bg-muted disabled:opacity-60";
/** Sunucudaki en küçük seçimle aynı (EN_KUCUK_SECIM). */
const EN_KUCUK = 0.03;

/** Sayfa görselinin yalnızca kutu içindeki parçasını gösterir. */
function Onizleme({ src, kutu: [x0, y0, x1, y1], alt }: { src: string; kutu: Kutu; alt: string }) {
  const [oran, setOran] = useState(1.5); // sayfanın genişliği / yüksekliği, görsel yüklenince ölçülür
  const [g, y] = [x1 - x0, y1 - y0];
  return (
    <div className="flex h-28 w-36 shrink-0 items-center justify-center rounded-lg border bg-white p-1">
      <div className="relative max-h-full overflow-hidden" style={{ aspectRatio: (g * oran) / y, width: `${Math.min(100, ((g * oran) / y / (136 / 104)) * 100)}%` }}>
        <img
          src={src}
          alt={alt}
          onLoad={(e) => setOran(e.currentTarget.naturalWidth / e.currentTarget.naturalHeight)}
          className="absolute max-w-none"
          style={{ width: `${100 / g}%`, height: `${100 / y}%`, left: `${(-x0 / g) * 100}%`, top: `${(-y0 / y) * 100}%` }}
        />
      </div>
    </div>
  );
}

function GrafikKarti({ grafik, varsayilanAd, sayfa, mesgul, onOku, csvAdi }: {
  grafik: Grafik;
  varsayilanAd: string;
  sayfa: Sayfa;
  mesgul: boolean;
  onOku: () => void;
  csvAdi: string;
}) {
  const { yorum } = grafik;
  const hazir = yorum?.durum === "hazir" ? yorum : null;
  const bekliyor = yorum?.durum === "bekliyor";
  const ad = grafik.baslik || hazir?.baslik || varsayilanAd;
  const renkler = ekrandakiRenkler(sayfa);
  return (
    <article data-grafik={grafik.id} aria-label={ad} className="min-w-0 rounded-2xl border bg-card p-5 shadow-panel">
      <div className="flex flex-wrap items-start gap-4">
        <Onizleme src={sayfa.duzeltilmis} kutu={grafik.kutu} alt={`${ad} önizlemesi`} />
        <div className="min-w-40 flex-1 space-y-2">
          <h4 className="font-display text-base font-semibold break-words text-foreground">{ad}</h4>
          {hazir ? (
            <AciklamaAraclari yorum={{ ...hazir, baslik: ad }} renkler={renkler} />
          ) : (
            <button type="button" data-oku disabled={mesgul} onClick={onOku} className={ANA}>
              {bekliyor ? <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" /> : <Sparkles className="h-4 w-4" aria-hidden="true" />}
              {bekliyor ? "Okunuyor…" : "Bu grafiği oku"}
            </button>
          )}
        </div>
      </div>
      <div aria-live="polite" className="space-y-3 text-sm leading-relaxed text-foreground">
        {yorum?.durum === "kullanilamiyor" && (
          <div className="mt-4">
            <KullanilamiyorNotu neden={yorum.neden} />
          </div>
        )}
        {hazir && (
          <div className="mt-4 space-y-3 border-t pt-4">
            {hazir.grafik_sayisi > 1 && (
              <p className="rounded-lg border-2 border-accent p-3 font-medium">
                ⚠ Seçilen alanda {hazir.grafik_sayisi} grafik var, bu yüzden değerler okunmadı. &quot;Grafiği kendim seçeyim&quot; ile tek grafiği içeren daha dar bir alan seç.
              </p>
            )}
            <Aciklama yorum={{ ...hazir, baslik: "" }} sayfa={sayfa} renkler={renkler} />
            {hazir.grafik_sayisi <= 1 && (
              <>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <AltBaslik>Okunan değerler</AltBaslik>
                  <CsvDugmesi yorum={hazir} ad={csvAdi} />
                </div>
                <Degerler yorum={hazir} />
              </>
            )}
          </div>
        )}
      </div>
    </article>
  );
}

function ElleSecim({ src, onSec, onIptal }: { src: string; onSec: (k: Kutu) => void; onIptal: () => void }) {
  const [kutu, setKutu] = useState<Kutu | null>(null);
  const baslangic = useRef<[number, number] | null>(null);
  const alan = useRef<HTMLDivElement>(null);
  useEffect(() => alan.current?.focus(), []); // Esc ile iptal edilebilsin
  const uygun = !!kutu && kutu[2] - kutu[0] >= EN_KUCUK && kutu[3] - kutu[1] >= EN_KUCUK;

  const ciz = (e: PointerEvent<HTMLDivElement>) => {
    // Görsel ekranda küçülmüş olabilir: yer piksel değil, görselin kendisine oranla (0-1) tutulur
    const k = e.currentTarget.getBoundingClientRect();
    const sinirla = (x: number) => Math.min(1, Math.max(0, x));
    const [x, y] = [sinirla((e.clientX - k.left) / k.width), sinirla((e.clientY - k.top) / k.height)];
    if (e.type === "pointerdown") {
      if (!e.isPrimary || e.button !== 0) return;
      e.currentTarget.setPointerCapture(e.pointerId);
      baslangic.current = [x, y];
      setKutu(null);
    } else if (baslangic.current && e.isPrimary) {
      const [a, b] = baslangic.current;
      setKutu([Math.min(a, x), Math.min(b, y), Math.max(a, x), Math.max(b, y)]);
    }
  };
  const birak = () => {
    baslangic.current = null;
  };

  return (
    <div
      role="group"
      aria-label="Grafiği kendin seç"
      tabIndex={-1}
      ref={alan}
      onKeyDown={(e) => e.key === "Escape" && onIptal()}
      className="space-y-3 rounded-2xl border-2 border-primary bg-card p-4"
    >
      <p className="text-sm font-medium text-foreground">
        Grafiğin çevresine fareyle veya parmağınla bir kutu çiz. Başlığı, eksen yazılarını ve lejantı da içine al.
      </p>
      <div
        data-secim
        onPointerDown={ciz}
        onPointerMove={ciz}
        onPointerUp={birak}
        onPointerCancel={birak}
        className="relative mx-auto w-fit cursor-crosshair touch-none overflow-hidden rounded-lg outline-1 outline-border select-none"
      >
        <img src={src} alt="Seçim yapılacak sayfa" draggable={false} className="block max-h-[75vh] max-w-full" />
        {kutu && (
          <div
            data-kutu
            className="pointer-events-none absolute border-2 border-primary shadow-[0_0_0_9999px_rgb(15_23_42/0.45)] outline-2 outline-white"
            style={{ left: `${kutu[0] * 100}%`, top: `${kutu[1] * 100}%`, width: `${(kutu[2] - kutu[0]) * 100}%`, height: `${(kutu[3] - kutu[1]) * 100}%` }}
          />
        )}
      </div>
      <div className="flex flex-wrap items-center gap-2">
        <button type="button" disabled={!uygun} onClick={() => kutu && onSec(kutu)} className={ANA}>
          <Sparkles className="h-4 w-4" aria-hidden="true" />
          Seçileni oku
        </button>
        <button type="button" onClick={onIptal} className={IKINCI}>
          <X className="h-4 w-4" aria-hidden="true" />
          İptal
        </button>
        {kutu && !uygun && <span className="text-xs text-muted-foreground">Kutu çok küçük, biraz daha büyük çiz.</span>}
      </div>
    </div>
  );
}

/** Sayfadaki grafikleri tek tek okutur. Sayfanın açıklaması hazır olunca görünür. */
export function GrafikOkuma({ sayfa, yorum, grafikler, sira, onOku, onHepsi, onElle, ad }: {
  sayfa: Sayfa;
  yorum: HazirYorum;
  grafikler: Grafik[];
  /** Sırayla okuma sürüyorsa kaçıncı grafikte olduğu. */
  sira: { i: number; n: number } | undefined;
  onOku: (g: Grafik) => void;
  onHepsi: () => void;
  onElle: (k: Kutu) => void;
  ad: string;
}) {
  const [seciyor, setSeciyor] = useState(false);
  const coklu = yorum.grafik_sayisi > 1;
  const bulunan = grafikler.filter((g) => !g.elle).length;
  const kalan = grafikler.filter((g) => g.yorum?.durum !== "hazir").length;
  const mesgul = !!sira || grafikler.some((g) => g.yorum?.durum === "bekliyor");
  let elleNo = 0;

  return (
    <section id="grafikler" aria-label="Sayfadaki grafikler" className="space-y-4">
      <div className="space-y-3 rounded-2xl border bg-card p-5 shadow-panel">
        <h3 className="flex items-center gap-2 font-display text-base font-semibold text-foreground">
          <Layers className="h-4.5 w-4.5 shrink-0 text-primary" aria-hidden="true" />
          {coklu ? `Bu sayfada ${yorum.grafik_sayisi} grafik bulundu` : "Başka bir grafik mi var?"}
        </h3>
        <p className="text-sm text-muted-foreground">
          {!coklu
            ? "Sayfada okunmayan bir grafik varsa yerini kendin gösterebilirsin."
            : !bulunan
              ? "Grafiklerin yeri bulunamadı. Okunacak grafiği kendin seç."
              : bulunan < yorum.grafik_sayisi
                ? `${bulunan} tanesinin yeri bulundu. Diğerlerini kendin seçebilirsin.`
                : "Her grafik ayrı okunur. Önizleme yanlışsa grafiği kendin seç."}
        </p>
        <div className="flex flex-wrap items-center gap-2">
          {grafikler.length > 1 && (kalan > 0 || sira) && (
            <button type="button" data-hepsi disabled={mesgul} onClick={onHepsi} className={ANA}>
              {sira ? <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" /> : <Sparkles className="h-4 w-4" aria-hidden="true" />}
              <span role="status">{sira ? `${sira.i}/${sira.n} okunuyor` : `Hepsini sırayla oku (${kalan} istek)`}</span>
            </button>
          )}
          {!seciyor && (
            <button type="button" data-elle disabled={mesgul} onClick={() => setSeciyor(true)} className={IKINCI}>
              <Crop className="h-4 w-4" aria-hidden="true" />
              Grafiği kendim seçeyim
            </button>
          )}
        </div>
        <p className="text-xs text-muted-foreground">
          Her okumada seçilen grafik ve bu sayfanın görseli Google Gemini servisine gönderilir.
        </p>
      </div>

      {seciyor && (
        <ElleSecim
          src={sayfa.duzeltilmis}
          onIptal={() => setSeciyor(false)}
          onSec={(k) => {
            setSeciyor(false);
            onElle(k);
          }}
        />
      )}

      {grafikler.length > 0 && (
        <div className="grid items-start gap-5 lg:grid-cols-2">
          {grafikler.map((g, i) => (
            <GrafikKarti
              key={g.id}
              grafik={g}
              varsayilanAd={g.elle ? `Seçtiğin grafik ${++elleNo}` : `${i + 1}. grafik`}
              sayfa={sayfa}
              mesgul={mesgul}
              onOku={() => onOku(g)}
              csvAdi={`${ad}_grafik${i + 1}_degerler.csv`}
            />
          ))}
        </div>
      )}
    </section>
  );
}
