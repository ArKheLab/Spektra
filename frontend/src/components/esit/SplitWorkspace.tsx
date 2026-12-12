import { useState, type PointerEvent, type ReactNode } from "react";
import { AlertTriangle, CheckCircle2, Columns2, Contrast, Download, Eye, Loader2, SlidersHorizontal, Wand2 } from "lucide-react";
import type { Sayfa } from "../../lib/api";

const ARAC = "inline-flex shrink-0 items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-semibold whitespace-nowrap transition-colors";

const sorunluMu = (s: Sayfa) => s.durum === "duzeltilemez" || s.durum === "uyari";

function Panel({ baslik, altYazi, simge, vurgulu, children }: {
  baslik: string;
  altYazi: string;
  simge: ReactNode;
  vurgulu?: boolean;
  children: ReactNode;
}) {
  return (
    <section aria-label={baslik} className={`flex min-w-0 flex-col rounded-2xl bg-card shadow-panel ${vurgulu ? "border-2 border-primary" : "border"}`}>
      <header className="border-b p-4">
        <h2 className="flex items-center gap-2 font-display text-lg font-semibold text-foreground">
          {simge}
          {baslik}
        </h2>
        <p className="truncate text-xs text-muted-foreground">{altYazi}</p>
      </header>
      <div className="flex-1 p-4">{children}</div>
    </section>
  );
}

export function SplitWorkspace({ sayfalar, secili, onSec, dosyaAdi, indirmeAdi, yukleniyor }: {
  sayfalar: Sayfa[];
  secili: number;
  onSec: (no: number) => void;
  dosyaAdi: string | null;
  indirmeAdi: string;
  yukleniyor: boolean;
}) {
  const [gorunum, setGorunum] = useState<"yan" | "surgu">("yan");
  const [konum, setKonum] = useState(50);
  const [gri, setGri] = useState(false);
  const sayfa = sayfalar[secili];

  if (!sayfa) {
    return (
      <div className="grid gap-6 lg:grid-cols-2">
        {[
          { baslik: "Orijinal Girdi", metin: yukleniyor ? (dosyaAdi ?? "") : "Bir PNG, JPG veya PDF dosyası seçin" },
          {
            baslik: "Erişilebilir Çıktı",
            metin: yukleniyor ? "Karışan renkler aranıyor ve düzeltiliyor…" : "Renkleri düzeltilmiş görsel burada görünecek",
          },
        ].map((p) => (
          <div key={p.baslik} className="flex aspect-[4/3] min-w-0 flex-col items-center justify-center rounded-2xl border border-dashed bg-card p-6 text-center">
            {yukleniyor && <Loader2 className="mb-3 h-7 w-7 animate-spin text-primary" aria-hidden="true" />}
            <p className="font-display text-lg font-semibold text-foreground">{p.baslik}</p>
            <p className="mt-1 max-w-full text-sm break-words text-muted-foreground">{p.metin}</p>
          </div>
        ))}
      </div>
    );
  }

  const degisti = sayfa.degisimler.length > 0;
  const griGoster = gri && degisti && !!sayfa.siyah_beyaz;
  const surgulu = gorunum === "surgu" && degisti;
  const sorunlu = sorunluMu(sayfa);
  const sagBaslik = degisti ? "Erişilebilir Çıktı" : "Değiştirilmedi";
  const sagAlt = griGoster ? "Siyah-beyaz önizleme" : degisti ? `${sayfa.degisimler.length} renk değiştirildi` : "Görsel orijinaliyle aynı";
  const resim = (src: string, alt: string, no: string) => (
    <img src={src} alt={alt} data-gorsel={no} draggable={false} className="block h-auto w-full rounded-lg border border-border/60 bg-white" />
  );
  const orijinal = resim(sayfa.orijinal, `Orijinal: ${dosyaAdi}`, "orijinal");
  const duzeltilmis = resim(griGoster ? sayfa.siyah_beyaz! : sayfa.duzeltilmis, `${sagBaslik}${griGoster ? " (siyah-beyaz önizleme)" : ""}: ${dosyaAdi}`, "sonuc");

  const surukle = (e: PointerEvent<HTMLDivElement>) => {
    if (e.type === "pointerdown") e.currentTarget.setPointerCapture(e.pointerId);
    else if (!e.currentTarget.hasPointerCapture(e.pointerId)) return;
    const k = e.currentTarget.getBoundingClientRect();
    setKonum(Math.round(Math.min(100, Math.max(0, ((e.clientX - k.left) / k.width) * 100))));
  };

  return (
    <div className="space-y-4">
      {sayfalar.length > 1 && (
        <div role="group" aria-label="PDF sayfaları" className="flex flex-wrap items-center gap-2">
          {sayfalar.map((s, i) => (
            <button
              key={s.no}
              type="button"
              aria-pressed={i === secili}
              onClick={() => onSec(i)}
              className={`${ARAC} ${i === secili ? "border-primary bg-primary text-primary-foreground" : "bg-card text-foreground hover:bg-muted"}`}
            >
              {sorunluMu(s) && <AlertTriangle className="h-3.5 w-3.5" aria-label="Dikkat gerektiriyor:" />}
              Sayfa {s.no}
            </button>
          ))}
        </div>
      )}

      <div data-durum={sayfa.durum} className={`flex items-start gap-3 rounded-xl border-2 bg-card px-4 py-3 ${sorunlu ? "border-accent" : "border-primary"}`}>
        {sorunlu ? (
          <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-ink" aria-hidden="true" />
        ) : (
          <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-primary" aria-hidden="true" />
        )}
        <p className="text-sm font-semibold text-foreground">
          {sorunlu && "Dikkat: "}
          {sayfa.mesaj}
        </p>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border bg-card px-4 py-2.5">
        <span className="min-w-0 max-w-full truncate text-xs font-medium text-foreground sm:max-w-[280px]">{dosyaAdi}</span>
        {degisti && (
          <div className="flex flex-wrap items-center gap-2">
            <div className="inline-flex rounded-lg bg-muted p-0.5" role="group" aria-label="Karşılaştırma görünümü">
              {([["yan", "Yan Yana", Columns2], ["surgu", "Sürgülü Karşılaştır", SlidersHorizontal]] as const).map(([deger, metin, Simge]) => (
                <button
                  key={deger}
                  type="button"
                  aria-pressed={gorunum === deger}
                  onClick={() => setGorunum(deger)}
                  className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium whitespace-nowrap transition-colors ${
                    gorunum === deger ? "bg-card text-foreground shadow-sm" : "text-muted-foreground hover:text-foreground"
                  }`}
                >
                  <Simge className="h-3.5 w-3.5" aria-hidden="true" />
                  {metin}
                </button>
              ))}
            </div>
            <button
              type="button"
              aria-pressed={griGoster}
              onClick={() => setGri((g) => !g)}
              className={`${ARAC} ${griGoster ? "border-ink bg-ink text-ink-foreground" : "bg-card text-foreground hover:bg-muted"}`}
            >
              <Contrast className="h-3.5 w-3.5" aria-hidden="true" />
              Siyah-beyaz önizleme
            </button>
            <a href={sayfa.duzeltilmis} download={indirmeAdi} className={`${ARAC} border-primary bg-primary text-primary-foreground hover:bg-primary/90`}>
              <Download className="h-3.5 w-3.5" aria-hidden="true" />
              Düzeltilmiş PNG&apos;yi indir
            </a>
          </div>
        )}
      </div>

      {surgulu ? (
        <section aria-label="Sürgülü karşılaştırma" className="space-y-3 rounded-2xl border bg-card p-4 shadow-panel">
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
            <span className="text-muted-foreground">
              <strong className="text-foreground">Sol:</strong> Orijinal Girdi · <strong className="text-primary">Sağ:</strong> {sagBaslik}
              {griGoster && " (siyah-beyaz)"}
            </span>
            <label className="flex items-center gap-2 font-medium text-foreground">
              Karşılaştırma konumu
              <input type="range" min={0} max={100} value={konum} onChange={(e) => setKonum(Number(e.target.value))} className="w-36 accent-primary" />
              <span className="w-9 font-mono tabular-nums">%{konum}</span>
            </label>
          </div>
          <div
            onPointerDown={surukle}
            onPointerMove={surukle}
            className="relative cursor-ew-resize touch-pan-y overflow-hidden rounded-lg select-none"
          >
            {duzeltilmis}
            <div className="absolute inset-0" style={{ clipPath: `inset(0 ${100 - konum}% 0 0)` }}>
              {orijinal}
            </div>
            <div className="pointer-events-none absolute inset-y-0 w-1 -translate-x-1/2 bg-highlight outline-1 outline-ink" style={{ left: `${konum}%` }} />
          </div>
        </section>
      ) : (
        <div className="grid items-start gap-6 lg:grid-cols-2">
          <Panel baslik="Orijinal Girdi" altYazi={dosyaAdi ?? ""} simge={<Eye className="h-5 w-5 shrink-0" aria-hidden="true" />}>
            {orijinal}
          </Panel>
          <Panel baslik={sagBaslik} altYazi={sagAlt} vurgulu={degisti} simge={<Wand2 className="h-5 w-5 shrink-0 text-primary" aria-hidden="true" />}>
            {duzeltilmis}
          </Panel>
        </div>
      )}
    </div>
  );
}
