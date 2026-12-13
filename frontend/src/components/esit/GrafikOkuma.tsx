import { useEffect, useRef, useState, type PointerEvent } from "react";
import { Loader2 } from "lucide-react";
import { ekrandakiRenkler, type Grafik, type HazirYorum, type Kutu, type Sayfa } from "../../lib/api";
import { Aciklama, AciklamaAraclari, Degerler, KullanilamiyorNotu } from "./Rapor";
import { ANA, IKINCI, Uyari } from "./ortak";

/** Sunucudaki en küçük seçimle aynı (EN_KUCUK_SECIM). */
const EN_KUCUK = 0.03;

/** Sayfa görselinin yalnızca kutu içindeki parçasını gösterir. */
function Onizleme({ src, kutu: [x0, y0, x1, y1], alt }: { src: string; kutu: Kutu; alt: string }) {
  const [oran, setOran] = useState(1.5); // sayfanın genişliği / yüksekliği, görsel yüklenince ölçülür
  const [g, y] = [x1 - x0, y1 - y0];
  return (
    <div className="max-w-52">
      <div className="relative overflow-hidden border border-kenar bg-white" style={{ aspectRatio: (g * oran) / y }}>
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

/** Raporun numaralı alt bölümü: önizleme kenar sütununda, açıklama ortada, tablo sağda. */
function GrafikBolumu({ no, grafik, sayfa, mesgul, onOku, csvAdi }: {
  no: number;
  grafik: Grafik;
  sayfa: Sayfa;
  mesgul: boolean;
  onOku: () => void;
  csvAdi: string;
}) {
  const { yorum } = grafik;
  const hazir = yorum?.durum === "hazir" ? yorum : null;
  const bekliyor = yorum?.durum === "bekliyor";
  const baslik = grafik.baslik || hazir?.baslik || (grafik.elle ? "Kendi seçtiğin alan" : "");
  const ad = baslik || `Grafik ${no}`;
  const renkler = ekrandakiRenkler(sayfa);
  return (
    <article data-grafik={grafik.id} aria-labelledby={`grafik-${grafik.id}`} className="rapor-satiri">
      <Onizleme src={sayfa.duzeltilmis} kutu={grafik.kutu} alt={`${ad} önizlemesi`} />
      <div aria-live="polite" className="min-w-0 space-y-4">
        <h3 id={`grafik-${grafik.id}`} className="text-baslik font-bold break-words">
          Grafik {no}.{baslik && ` ${baslik}`}
        </h3>
        {yorum?.durum === "kullanilamiyor" && <KullanilamiyorNotu neden={yorum.neden} />}
        {hazir ? (
          <>
            <AciklamaAraclari yorum={{ ...hazir, baslik: ad }} renkler={renkler} />
            {hazir.grafik_sayisi > 1 && (
              <Uyari>
                Seçilen alanda {hazir.grafik_sayisi} grafik var, bu yüzden değerler okunmadı. &quot;Grafiği kendim seçeyim&quot; ile tek grafiği içeren daha dar bir alan seç.
              </Uyari>
            )}
            <Aciklama yorum={hazir} sayfa={sayfa} renkler={renkler} />
          </>
        ) : (
          <button type="button" data-oku disabled={mesgul} onClick={onOku} className={IKINCI}>
            {bekliyor && <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />}
            {bekliyor ? "Okunuyor…" : "Bu grafiği oku"}
          </button>
        )}
      </div>
      {hazir && hazir.grafik_sayisi <= 1 && <Degerler yorum={hazir} csvAdi={csvAdi} />}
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
      className="space-y-4 border-t pt-4"
    >
      <p className="max-w-[38rem] font-semibold">
        Grafiğin çevresine fareyle veya parmağınla bir kutu çiz. Başlığı, eksen yazılarını ve lejantı da içine al.
      </p>
      <div
        data-secim
        onPointerDown={ciz}
        onPointerMove={ciz}
        onPointerUp={birak}
        onPointerCancel={birak}
        className="relative w-fit cursor-crosshair touch-none overflow-hidden outline-1 outline-kenar select-none"
      >
        <img src={src} alt="Seçim yapılacak sayfa" draggable={false} className="block max-h-[75vh] max-w-full" />
        {kutu && (
          <div
            data-kutu
            className="pointer-events-none absolute border-2 border-lacivert shadow-[0_0_0_9999px_rgb(20_24_31/0.5)] outline-2 outline-white"
            style={{ left: `${kutu[0] * 100}%`, top: `${kutu[1] * 100}%`, width: `${(kutu[2] - kutu[0]) * 100}%`, height: `${(kutu[3] - kutu[1]) * 100}%` }}
          />
        )}
      </div>
      <div className="flex flex-wrap items-center gap-2">
        <button type="button" disabled={!uygun} onClick={() => kutu && onSec(kutu)} className={ANA}>
          Seçileni oku
        </button>
        <button type="button" onClick={onIptal} className={IKINCI}>
          İptal
        </button>
        {kutu && !uygun && <span>Kutu çok küçük, biraz daha büyük çiz.</span>}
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

  return (
    <section id="grafikler" aria-labelledby="grafikler-baslik">
      <div className={`rapor-satiri ${coklu ? "border-t-2 border-murekkep" : ""}`}>
        <h2 id="grafikler-baslik" className="text-baslik font-bold">
          {coklu ? `Bu sayfada ${yorum.grafik_sayisi} grafik bulundu` : "Başka bir grafik mi var?"}
        </h2>
        <div className="rapor-geni space-y-4">
          <p>
            {!coklu
              ? "Sayfada okunmayan bir grafik varsa yerini kendin gösterebilirsin."
              : !bulunan
                ? "Grafiklerin yeri bulunamadı. Okunacak grafiği kendin seç."
                : bulunan < yorum.grafik_sayisi
                  ? `${bulunan} tanesinin yeri bulundu. Diğerlerini kendin seçebilirsin.`
                  : "Değerler karışmasın diye her grafik ayrı okunur. Önizleme yanlışsa grafiği kendin seç."}
          </p>
          <div className="flex flex-wrap items-center gap-3">
            {grafikler.length > 1 && (kalan > 0 || sira) && (
              <button type="button" data-hepsi disabled={mesgul} onClick={onHepsi} className={ANA}>
                {sira && <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />}
                <span role="status" className="tabular-nums">{sira ? `${sira.i}/${sira.n} okunuyor` : `Hepsini sırayla oku (${kalan} istek)`}</span>
              </button>
            )}
            {!seciyor && (
              <button type="button" data-elle disabled={mesgul} onClick={() => setSeciyor(true)} className={IKINCI}>
                Grafiği kendim seçeyim
              </button>
            )}
          </div>
          <p className="text-kucuk text-gri">Her okumada seçilen grafik ve bu sayfanın görseli Google Gemini servisine gönderilir.</p>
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
        </div>
      </div>
      {grafikler.map((g, i) => (
        <GrafikBolumu
          key={g.id}
          no={i + 1}
          grafik={g}
          sayfa={sayfa}
          mesgul={mesgul}
          onOku={() => onOku(g)}
          csvAdi={`${ad}_grafik${i + 1}_degerler.csv`}
        />
      ))}
    </section>
  );
}
