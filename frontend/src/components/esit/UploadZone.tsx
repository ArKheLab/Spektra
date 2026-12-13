import { useRef, useState } from "react";
import { ANA, BAG, KUCUK, Uyari } from "./ortak";

/** Dosya adı, kısa ad, tam ad ve örneğin içindeki şekiller. PDF'in sayfaları ilk iki örnekle aynı grafiklerdir. */
const ORNEKLER = [
  ["kampus_elektrik.png", "Çubuk", "Çubuk grafik", ["kampus_elektrik.png"]],
  ["deney_sicaklik.png", "Çizgi", "Çizgi grafik", ["deney_sicaklik.png"]],
  ["ulasim_pasta.png", "Pasta", "Pasta grafik", ["ulasim_pasta.png"]],
  ["ders_notu.pdf", "2 sayfalık PDF", "2 sayfalık PDF", ["kampus_elektrik.png", "deney_sicaklik.png"]],
  ["renk_gecisli.png", "Renk geçişli", "Renk geçişli grafik", ["renk_gecisli.png"]],
] as const;

export function UploadZone({ onFile, onOrnek, hata, dosyaAdi }: {
  onFile: (dosya: File) => void;
  onOrnek: (ad: string) => void;
  hata: string | null;
  /** Açık dosya varsa bölüm tek satıra iner. */
  dosyaAdi: string | null;
}) {
  const giris = useRef<HTMLInputElement>(null);
  const [ustunde, setUstunde] = useState(false);

  const al = (dosyalar: FileList | null) => {
    const dosya = dosyalar?.[0];
    if (dosya) onFile(dosya);
    if (giris.current) giris.current.value = ""; // aynı dosya yeniden seçilebilsin
  };

  const birakma = {
    onDragOver: (e: React.DragEvent) => {
      e.preventDefault();
      setUstunde(true);
    },
    onDragLeave: (e: React.DragEvent) => {
      if (!e.currentTarget.contains(e.relatedTarget as Node | null)) setUstunde(false);
    },
    onDrop: (e: React.DragEvent) => {
      e.preventDefault();
      setUstunde(false);
      al(e.dataTransfer.files);
    },
  };
  const dosyaGirisi = (
    <input
      ref={giris}
      id="dosya"
      type="file"
      accept=".png,.jpg,.jpeg,.pdf"
      className="hidden"
      aria-label="Görsel veya PDF yükle"
      onChange={(e) => al(e.target.files)}
    />
  );

  if (dosyaAdi) {
    return (
      <div {...birakma} data-birak className={`flex min-w-0 basis-full flex-wrap items-center gap-x-6 gap-y-2 lg:flex-1 lg:basis-0 ${ustunde ? "bg-lacivert-acik outline-2 outline-offset-4 outline-lacivert" : ""}`}>
        <span className="max-w-full min-w-0 flex-1 basis-40 truncate" title={dosyaAdi}>{dosyaAdi}</span>
        <button type="button" onClick={() => giris.current?.click()} className={KUCUK}>
          Başka dosya seç
        </button>
        <div role="group" aria-label="Hazır örnekler" className="flex flex-wrap items-center gap-x-4 gap-y-1 text-kucuk">
          <span className="text-gri">Örnekler:</span>
          {ORNEKLER.map(([ad, kisa]) => (
            <button key={ad} type="button" data-ornek={ad} onClick={() => onOrnek(ad)} className={`${BAG} py-1`}>
              {kisa}
            </button>
          ))}
        </div>
        {dosyaGirisi}
      </div>
    );
  }

  return (
    <div className="space-y-5">
      {hata && <Uyari rol="alert">{hata}</Uyari>}
      <div className="grid gap-x-12 gap-y-10 lg:grid-cols-[minmax(0,1fr)_20rem]">
        {/* Boş şekil çerçevesi: dosya gelince yerine Şekil 1 oturur */}
        <figure className="flex min-w-0 flex-col">
          <div
            {...birakma}
            data-birak
            className={`flex min-h-80 flex-1 flex-col border p-5 transition-colors sm:p-8 ${
              ustunde ? "border-lacivert bg-lacivert-acik outline-2 outline-lacivert" : "border-kenar"
            }`}
          >
            {/* Verisi olmayan eksen: grafiğini bekleyen şekil */}
            <div className="relative flex flex-1 flex-col items-start justify-center gap-5 border-b border-l border-kenar py-6 pl-6 sm:pl-12">
              {[0, 25, 50, 75].map((y) => (
                <span key={y} className="absolute -left-2 h-px w-2 bg-kenar" style={{ top: `${y}%` }} />
              ))}
              {[20, 40, 60, 80, 100].map((x) => (
                <span key={x} className="absolute -bottom-2 h-2 w-px bg-kenar" style={{ left: `${x}%` }} />
              ))}
              <div>
                <p className="text-baslik font-bold">{ustunde ? "Bırakabilirsin" : "Dosyanı buraya sürükle"}</p>
                <p className="mt-1 text-gri">PNG, JPG veya PDF. En fazla 20 MB, PDF en fazla 5 sayfa.</p>
              </div>
              <button type="button" onClick={() => giris.current?.click()} className={`${ANA} min-h-13 px-8`}>
                Dosya seç
              </button>
            </div>
            {dosyaGirisi}
          </div>
          <figcaption className="mt-2.5">
            <strong>Şekil 1.</strong> Senin grafiğin
          </figcaption>
        </figure>

        <section aria-labelledby="ornekler">
          <h2 id="ornekler" className="font-bold">Ya da bir örnekle dene</h2>
          <ul className="mt-2 border-b">
            {ORNEKLER.map(([ad, , tam, sekiller]) => (
              <li key={ad} className="border-t">
                <button type="button" data-ornek={ad} onClick={() => onOrnek(ad)} className="group flex w-full items-center gap-4 py-2.5 text-left hover:bg-lacivert-acik">
                  <span className="relative block aspect-[5/3] w-28 shrink-0">
                    {sekiller.map((s, n) => (
                      <img
                        key={s}
                        src={`/ornekler/${s}`}
                        alt=""
                        className={`absolute border border-kenar bg-white group-hover:border-lacivert ${
                          sekiller.length === 1 ? "inset-0 h-full w-full" : n ? "right-0 bottom-0 w-[84%]" : "top-0 left-0 w-[84%]"
                        }`}
                      />
                    ))}
                  </span>
                  <span className={BAG}>{tam}</span>
                </button>
              </li>
            ))}
          </ul>
          <p className="mt-2.5 text-kucuk text-gri">Örneklerdeki veriler temsilidir.</p>
        </section>
      </div>
    </div>
  );
}
