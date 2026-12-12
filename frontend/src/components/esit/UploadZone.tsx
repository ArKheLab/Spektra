import { useRef, useState } from "react";
import { AlertCircle, FileImage, UploadCloud } from "lucide-react";

const ORNEKLER = [
  ["kampus_elektrik.png", "Çubuk"],
  ["deney_sicaklik.png", "Çizgi"],
  ["ulasim_pasta.png", "Pasta"],
  ["ders_notu.pdf", "2 sayfalık PDF"],
  ["renk_gecisli.png", "Renk geçişli"],
];

export function UploadZone({
  onFile,
  onOrnek,
  yukleniyor,
  hata,
}: {
  onFile: (dosya: File) => void;
  onOrnek: (ad: string) => void;
  yukleniyor: boolean;
  hata: string | null;
}) {
  const giris = useRef<HTMLInputElement>(null);
  const [ustunde, setUstunde] = useState(false);

  const al = (dosyalar: FileList | null) => {
    const dosya = dosyalar?.[0];
    if (dosya) onFile(dosya);
    if (giris.current) giris.current.value = ""; // aynı dosya yeniden seçilebilsin
  };

  return (
    <div className="min-w-0 space-y-3">
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setUstunde(true);
        }}
        onDragLeave={(e) => {
          if (!e.currentTarget.contains(e.relatedTarget as Node | null)) setUstunde(false);
        }}
        onDrop={(e) => {
          e.preventDefault();
          setUstunde(false);
          al(e.dataTransfer.files);
        }}
        className={`flex flex-col items-center justify-center gap-3 rounded-xl border-2 border-dashed p-7 text-center transition-colors ${
          ustunde ? "border-primary bg-secondary" : "border-border bg-card shadow-panel"
        }`}
      >
        <span className="flex h-12 w-12 items-center justify-center rounded-full bg-primary/10 text-primary">
          <UploadCloud className="h-6 w-6" aria-hidden="true" />
        </span>
        <div>
          <p className="font-display text-lg font-semibold text-foreground">Ders notunu buraya sürükle</p>
          <p className="mt-0.5 text-sm text-muted-foreground">PNG, JPG veya PDF · en fazla 20 MB, PDF en fazla 5 sayfa</p>
        </div>
        <button
          type="button"
          onClick={() => giris.current?.click()}
          className="inline-flex min-h-10 shrink-0 items-center justify-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-semibold whitespace-nowrap text-primary-foreground transition-colors hover:bg-primary/90"
        >
          <FileImage className="h-4 w-4" aria-hidden="true" />
          {yukleniyor ? "Başka dosya seç" : "Dosya seç"}
        </button>
        <div role="group" aria-label="Hazır örnekler" className="flex flex-wrap items-center justify-center gap-1.5 text-xs text-muted-foreground">
          <span>Örnek dene:</span>
          {ORNEKLER.map(([ad, metin]) => (
            <button
              key={ad}
              type="button"
              data-ornek={ad}
              onClick={() => onOrnek(ad)}
              className="rounded-full border bg-card px-2.5 py-1 font-medium whitespace-nowrap text-foreground transition-colors hover:bg-muted"
            >
              {metin}
            </button>
          ))}
        </div>
        <input
          ref={giris}
          id="dosya"
          type="file"
          accept=".png,.jpg,.jpeg,.pdf"
          className="hidden"
          aria-label="Görsel veya PDF yükle"
          onChange={(e) => al(e.target.files)}
        />
      </div>

      {hata && (
        <div role="alert" className="flex items-start gap-2.5 rounded-lg border-2 border-accent bg-card px-3.5 py-2.5 text-sm font-medium text-foreground">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-ink" aria-hidden="true" />
          <span>{hata}</span>
        </div>
      )}
    </div>
  );
}
