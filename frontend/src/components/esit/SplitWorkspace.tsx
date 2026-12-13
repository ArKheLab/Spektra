import { useState, type PointerEvent, type ReactNode } from "react";
import { AlertTriangle, Loader2 } from "lucide-react";
import type { Sayfa } from "../../lib/api";
import { KUCUK, SECILI, Uyari } from "./ortak";

const sorunluMu = (s: Sayfa) => s.durum === "duzeltilemez" || s.durum === "uyari";

function Sekil({ no, ad, not, children }: { no: number; ad: string; not?: string; children: ReactNode }) {
  return (
    <figure className="min-w-0">
      {children}
      <figcaption className="mt-2.5">
        <strong>Şekil {no}.</strong> {ad}
        {not && <span className="text-gri">, {not}</span>}
      </figcaption>
    </figure>
  );
}

export function SplitWorkspace({ sayfalar, secili, onSec, dosyaAdi, indirmeAdi }: {
  sayfalar: Sayfa[];
  secili: number;
  onSec: (no: number) => void;
  dosyaAdi: string;
  indirmeAdi: string;
}) {
  const [gorunum, setGorunum] = useState<"yan" | "surgu">("yan");
  const [konum, setKonum] = useState(50);
  const [gri, setGri] = useState(false);
  const sayfa = sayfalar[secili];

  if (!sayfa) {
    return (
      <div className="space-y-5">
        <p className="flex min-h-9 items-center gap-3 text-baslik font-bold">
          <Loader2 className="h-5 w-5 shrink-0 animate-spin" aria-hidden="true" />
          Karışan renkler aranıyor…
        </p>
        <div className="grid gap-x-8 gap-y-6 lg:grid-cols-2">
          {["Orijinal", "Düzeltilmiş"].map((ad, i) => (
            <Sekil key={ad} no={i + 1} ad={ad}>
              <div className="aspect-[5/3] border border-cizgi" />
            </Sekil>
          ))}
        </div>
      </div>
    );
  }

  const degisti = sayfa.degisimler.length > 0;
  const griGoster = gri && degisti && !!sayfa.siyah_beyaz;
  const surgulu = gorunum === "surgu" && degisti;
  const sagAd = degisti ? "Düzeltilmiş" : "Değiştirilmedi";
  const sagNot = griGoster ? "siyah-beyaz önizleme" : degisti ? undefined : "orijinaliyle aynı";
  const resim = (src: string, alt: string, no: string) => (
    <img src={src} alt={alt} data-gorsel={no} draggable={false} className="block h-auto w-full border border-kenar bg-white" />
  );
  const orijinal = resim(sayfa.orijinal, `Orijinal: ${dosyaAdi}`, "orijinal");
  const duzeltilmis = resim(griGoster ? sayfa.siyah_beyaz! : sayfa.duzeltilmis, `${sagAd}${griGoster ? " (siyah-beyaz önizleme)" : ""}: ${dosyaAdi}`, "sonuc");

  const surukle = (e: PointerEvent<HTMLDivElement>) => {
    if (e.type === "pointerdown") e.currentTarget.setPointerCapture(e.pointerId);
    else if (!e.currentTarget.hasPointerCapture(e.pointerId)) return;
    const k = e.currentTarget.getBoundingClientRect();
    setKonum(Math.round(Math.min(100, Math.max(0, ((e.clientX - k.left) / k.width) * 100))));
  };

  return (
    <div className="space-y-5">
      {sayfalar.length > 1 && (
        <div role="group" aria-label="PDF sayfaları" className="flex flex-wrap gap-x-6 border-b">
          {sayfalar.map((s, i) => (
            <button
              key={s.no}
              type="button"
              aria-pressed={i === secili}
              onClick={() => onSec(i)}
              className={`-mb-px inline-flex min-h-11 items-center gap-1.5 border-b-[3px] font-semibold ${
                i === secili ? "border-lacivert text-lacivert" : "border-transparent text-gri hover:border-kenar hover:text-murekkep"
              }`}
            >
              {sorunluMu(s) && <AlertTriangle className="h-4 w-4" aria-label="Dikkat gerektiriyor:" />}
              Sayfa {s.no}
            </button>
          ))}
        </div>
      )}

      <div className="flex flex-wrap items-center justify-between gap-x-8 gap-y-4">
        {sorunluMu(sayfa) ? (
          <Uyari durum={sayfa.durum}>Dikkat: {sayfa.mesaj}</Uyari>
        ) : (
          <p data-durum={sayfa.durum} className="max-w-[34em] flex-1 basis-80 text-baslik font-bold text-balance">
            {sayfa.mesaj}
          </p>
        )}
        {degisti && (
          <div className="flex flex-wrap items-center gap-2">
            <div className="flex" role="group" aria-label="Karşılaştırma görünümü">
              {([["yan", "Yan yana"], ["surgu", "Sürgülü"]] as const).map(([deger, metin], i) => (
                <button
                  key={deger}
                  type="button"
                  aria-pressed={gorunum === deger}
                  onClick={() => setGorunum(deger)}
                  className={`${gorunum === deger ? SECILI : KUCUK} ${i ? "rounded-l-none border-l-0" : "rounded-r-none"}`}
                >
                  {metin}
                </button>
              ))}
            </div>
            <button type="button" aria-pressed={griGoster} onClick={() => setGri((g) => !g)} className={griGoster ? SECILI : KUCUK}>
              Siyah-beyaz önizleme
            </button>
            <a href={sayfa.duzeltilmis} download={indirmeAdi} className={KUCUK}>
              Düzeltilmiş PNG&apos;yi indir
            </a>
          </div>
        )}
      </div>

      {surgulu ? (
        <figure>
          <div onPointerDown={surukle} onPointerMove={surukle} className="relative mx-auto max-w-5xl cursor-ew-resize touch-pan-y overflow-hidden select-none">
            {duzeltilmis}
            <div className="absolute inset-0" style={{ clipPath: `inset(0 ${100 - konum}% 0 0)` }}>
              {orijinal}
            </div>
            <div className="pointer-events-none absolute inset-y-0 w-1 -translate-x-1/2 bg-lacivert outline-2 outline-white" style={{ left: `${konum}%` }} />
          </div>
          <figcaption className="mx-auto mt-2.5 flex max-w-5xl flex-wrap items-center justify-between gap-x-8 gap-y-2">
            <span>
              Çizginin solu <strong>Şekil 1.</strong> Orijinal, sağı <strong>Şekil 2.</strong> {sagAd}
              {griGoster && <span className="text-gri">, siyah-beyaz önizleme</span>}
            </span>
            <label className="flex items-center gap-3 text-kucuk">
              Karşılaştırma konumu
              <input type="range" min={0} max={100} value={konum} onChange={(e) => setKonum(Number(e.target.value))} className="w-40 accent-lacivert" />
              <span className="w-10 tabular-nums">%{konum}</span>
            </label>
          </figcaption>
        </figure>
      ) : (
        <div className="grid items-start gap-x-8 gap-y-6 lg:grid-cols-2">
          <Sekil no={1} ad="Orijinal">{orijinal}</Sekil>
          <Sekil no={2} ad={sagAd} not={sagNot}>{duzeltilmis}</Sekil>
        </div>
      )}
    </div>
  );
}
