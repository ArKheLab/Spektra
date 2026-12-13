import type { ReactNode } from "react";
import { AlertTriangle } from "lucide-react";
import type { Renk } from "../../lib/api";

const DUGME =
  "inline-flex items-center justify-center gap-2 rounded-kose border font-semibold text-center transition-colors disabled:border-kenar disabled:bg-white disabled:text-kenar disabled:cursor-not-allowed";
/** Ekrandaki asıl iş: dolu lacivert. */
export const ANA = `${DUGME} min-h-11 border-lacivert bg-lacivert px-5 py-2 text-white hover:border-lacivert-koyu hover:bg-lacivert-koyu`;
export const IKINCI = `${DUGME} min-h-11 border-kenar bg-white px-4 py-2 text-murekkep hover:border-lacivert hover:bg-lacivert-acik hover:text-lacivert`;
export const KUCUK = `${DUGME} min-h-9 border-kenar bg-white px-3 py-1 text-kucuk text-murekkep hover:border-lacivert hover:bg-lacivert-acik hover:text-lacivert`;
export const SECILI = `${DUGME} min-h-9 border-lacivert bg-lacivert px-3 py-1 text-kucuk text-white`;
export const BAG = "font-semibold text-lacivert underline decoration-1 underline-offset-4 hover:decoration-2";

export const sayi = (x: number) => x.toLocaleString("tr-TR", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

export function RenkAdi({ renk }: { renk: Renk }) {
  return (
    <span className="whitespace-nowrap">
      <span className="mr-1.5 inline-block h-[0.85em] w-[0.85em] border border-murekkep/50 align-[-0.06em]" style={{ background: renk.hex }} />
      {renk.ad}
    </span>
  );
}

/** Yapay zekânın emin olmadığı veya görselde yazmayan bilgi. Renkle değil simge, yazı ve çerçeveyle ayrılır. */
export function Kontrol({ gerekli }: { gerekli: boolean }) {
  return gerekli ? (
    <span className="inline-flex items-center gap-1 rounded-kose border-[1.5px] border-murekkep px-1.5 text-kucuk leading-snug font-bold whitespace-nowrap">
      <AlertTriangle className="h-3.5 w-3.5" strokeWidth={2.5} aria-hidden="true" />
      kontrol et
    </span>
  ) : null;
}

export function Uyari({ children, rol, durum }: { children: ReactNode; rol?: "alert"; durum?: string }) {
  return (
    <div role={rol} data-durum={durum} className="flex items-start gap-3 rounded-kose border-2 border-murekkep px-4 py-3 font-semibold">
      <AlertTriangle className="mt-[0.2em] h-5 w-5 shrink-0" strokeWidth={2.25} aria-hidden="true" />
      <p className="min-w-0">{children}</p>
    </div>
  );
}

export function Ok() {
  return (
    <svg viewBox="0 0 28 12" className="h-3 w-7 shrink-0" fill="none" stroke="currentColor" strokeWidth="1.75" aria-hidden="true">
      <path d="M1 6h25M21 1.5 26 6l-5 4.5" />
    </svg>
  );
}
