import { Fragment, useEffect, useState, type ReactNode } from "react";
import { AlertTriangle, Loader2 } from "lucide-react";
import { ekrandakiRenkler, type HazirYorum, type Rapor, type Renk, type Sayfa, type YorumDurumu } from "../../lib/api";
import { csvMetni, kopyalanacakMetin, okunacakMetin } from "../../lib/yorum";
import { ANA, BAG, Kontrol, KUCUK, Ok, RenkAdi, sayi, Uyari } from "./ortak";

const AltBaslik = ({ children }: { children: ReactNode }) => <h4 className="font-bold">{children}</h4>;

/** Karışan her çiftin farkı, ayrışma sınırını da gösteren bir cetvelde: içi boş kare önce, dolu kare sonra. */
function FarkCetveli({ rapor }: { rapor: Rapor }) {
  const ust = Math.max(60, ...rapor.ciftler.flatMap((c) => [c.once, c.sonra]));
  const yer = (x: number) => `${(x / ust) * 100}%`;
  return (
    <div>
      <ul aria-label="Karışan renk çiftleri" className="space-y-2">
        {rapor.ciftler.map((c, i) => (
          <li key={i}>
            <div className="flex flex-wrap items-baseline justify-between gap-x-4">
              <span>{c.a.ad} ile {c.b.ad} arasındaki fark</span>
              <span className="inline-flex items-center gap-2 text-baslik font-bold tabular-nums">
                {sayi(c.once)} <Ok /> <span className="sr-only">düzeltmeden sonra</span> {sayi(c.sonra)}
              </span>
            </div>
            <div className="relative mt-1 h-11" aria-hidden="true">
              <span className="absolute inset-x-0 top-2.5 h-px bg-kenar" />
              <span className="absolute top-0 h-5 w-0.5 -translate-x-1/2 bg-murekkep" style={{ left: yer(rapor.esik) }} />
              <span className="absolute top-5 -translate-x-1/2 text-kucuk whitespace-nowrap" style={{ left: yer(rapor.esik) }}>
                sınır {rapor.esik}
              </span>
              <span className="absolute top-2.5 h-[3px] -translate-y-1/2 bg-lacivert" style={{ left: yer(Math.min(c.once, c.sonra)), width: yer(Math.abs(c.sonra - c.once)) }} />
              <span className="absolute top-2.5 h-3 w-3 -translate-x-1/2 -translate-y-1/2 border-2 border-lacivert bg-white" style={{ left: yer(c.once) }} />
              <span className="absolute top-2.5 h-3 w-3 -translate-x-1/2 -translate-y-1/2 bg-lacivert" style={{ left: yer(c.sonra) }} />
            </div>
            {!c.ayristi && (
              <p className="mt-1 flex items-center gap-2 font-bold">
                <AlertTriangle className="h-4 w-4 shrink-0" aria-hidden="true" /> Hâlâ birbirine yakın
              </p>
            )}
          </li>
        ))}
      </ul>
      <p className="mt-2 text-kucuk text-gri">Renk körü gözüyle ölçülen fark (ΔE). Sınırda ve üstünde olan çift ayrışmış sayılır.</p>
    </div>
  );
}

/** Ürünün imzası: hangi renk neye döndü ve fark ne kadar açıldı. Yalnızca gerçekten değişen renk varsa görünür. */
export function RenkSeridi({ sayfa }: { sayfa: Sayfa }) {
  const { degisimler, rapor } = sayfa;
  if (!degisimler.length) return null;
  const kutu = (r: Renk) => <span className="block h-14 w-full border border-murekkep/50" style={{ background: r.hex }} />;
  return (
    <section data-serit className="rapor-satiri border-t-2 border-murekkep" aria-labelledby="serit">
      <h2 id="serit" className="text-baslik font-bold">Renk değişimi</h2>
      <div>
        <ul className="grid grid-cols-[repeat(auto-fill,minmax(min(100%,15.5rem),1fr))] gap-x-10 gap-y-6">
          {degisimler.map((d, i) => (
            <li key={i} className="grid max-w-80 grid-cols-[1fr_auto_1fr] content-start items-center gap-x-3 gap-y-1">
              {kutu(d.eski)}
              <Ok />
              {kutu(d.yeni)}
              <span className="self-start">{d.eski.ad}</span>
              <span className="sr-only">yerine</span>
              <span className="col-start-3 font-bold">
                {d.yeni.ad}
                {d.not && <span className="font-normal text-gri"> ({d.not})</span>}
              </span>
            </li>
          ))}
        </ul>
        <p className="mt-4 text-kucuk text-gri">Görseldeki yazılarda eski renk adları geçebilir.</p>
      </div>
      {rapor && rapor.ciftler.length > 0 && (
        <div className="rapor-yani">
          <FarkCetveli rapor={rapor} />
        </div>
      )}
    </section>
  );
}

/** Sonuç satırı: yeterliyse düz metin, değilse simge ve kalın yazı. */
function Olcum({ ad, iyi, children }: { ad: string; iyi: boolean; children: ReactNode }) {
  return (
    <div className="grid gap-x-6 sm:grid-cols-[13rem_minmax(0,1fr)]">
      <dt className="text-gri">{ad}</dt>
      <dd className={iyi ? "" : "flex gap-2 font-semibold"}>
        {!iyi && <AlertTriangle className="mt-[0.3em] h-4 w-4 shrink-0" aria-hidden="true" />}
        <span>{children}</span>
      </dd>
    </div>
  );
}

function Bulgular({ sayfa }: { sayfa: Sayfa }) {
  const { rapor } = sayfa;
  if (!rapor) return null;
  const { parlaklik, kontrast, ciftler } = rapor;
  const ayrisan = ciftler.filter((c) => c.ayristi).length;
  const dusuk = kontrast.filter((k) => !k.yeterli);
  return (
    <section className="rapor-satiri" aria-labelledby="bulgular">
      <h2 id="bulgular" className="text-baslik font-bold">Ne bulundu</h2>
      <div className="rapor-geni max-w-[52rem]">
        <dl className="space-y-3">
          <Olcum ad="Karışan renkler" iyi={ayrisan === ciftler.length}>
            {ciftler.length ? ciftler.map((c) => `${c.a.ad} ile ${c.b.ad}${c.ayristi ? "" : " (hâlâ yakın)"}`).join(", ") : "Yok"}
          </Olcum>
          <Olcum ad="Siyah-beyaz baskı" iyi={parlaklik.yeterli || !parlaklik.en_dusuk}>
            {parlaklik.en_dusuk ? (
              <>
                {parlaklik.yeterli ? "Renkler ayırt edilir." : "Bazı renkler birbirine benzeyebilir."} En yakın iki renk{" "}
                <RenkAdi renk={parlaklik.en_dusuk.a} /> ile <RenkAdi renk={parlaklik.en_dusuk.b} />.
              </>
            ) : (
              "Karşılaştırılacak ikinci bir renkli seri yok."
            )}
          </Olcum>
          {kontrast.length > 0 && (
            <Olcum ad="Zeminde görünürlük" iyi={!dusuk.length}>
              {dusuk.length ? (
                <>
                  İnce çizgi ve yazıda soluk kalabilir:{" "}
                  {dusuk.map((k, i) => (
                    <Fragment key={i}>
                      {i > 0 && ", "}
                      <RenkAdi renk={k} />
                    </Fragment>
                  ))}
                  .
                </>
              ) : (
                "Bütün renkler zeminde yeterince belirgin."
              )}
            </Olcum>
          )}
        </dl>
        <details className="mt-5">
          <summary className={`${BAG} w-fit`}>Ölçüm ayrıntıları</summary>
          <div className="mt-4 grid gap-x-10 gap-y-5 sm:grid-cols-2">
            {!sayfa.degisimler.length && ciftler.length > 0 && <FarkCetveli rapor={rapor} />}
            {parlaklik.en_dusuk && (
              <div>
                <AltBaslik>Parlaklık farkı</AltBaslik>
                <p>
                  En küçük fark {sayi(parlaklik.en_dusuk.fark)}. {parlaklik.cift_sayisi} çiftten {parlaklik.yeterli_sayisi} tanesi yeterli.
                </p>
                <p className="text-kucuk text-gri">{parlaklik.esik} ve üzeri yeterli sayılır.</p>
              </div>
            )}
            <div>
              <AltBaslik>Zeminle kontrast (zemin: {rapor.zemin})</AltBaslik>
              <ul>
                {kontrast.map((k, i) => (
                  <li key={i} className="flex justify-between gap-4 border-b py-1">
                    <span>
                      <RenkAdi renk={k} />
                      {!k.degisti && <span className="text-gri"> (değiştirilmedi)</span>}
                    </span>
                    <span className="whitespace-nowrap tabular-nums">
                      {k.oran.toLocaleString("tr-TR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} {k.yeterli ? "yeterli" : <strong>düşük</strong>}
                    </span>
                  </li>
                ))}
              </ul>
              <p className="mt-1 text-kucuk text-gri">{rapor.kontrast_esik} ve üzeri yeterli sayılır.</p>
            </div>
          </div>
        </details>
      </div>
    </section>
  );
}

const DAVET: Record<Sayfa["durum"], string> = {
  duzeltilemez: "Renklerini düzeltemedik, ama yapay zekâ sana anlatabilir.",
  uyari: "Emin olmadığın yeri yapay zekâ anlatabilir.",
  duzeltildi: "Hâlâ anlaşılmayan bir yer mi var?",
  sorun_yok: "Görseli anlamakta zorlandın mı?",
};

export function Aciklama({ yorum, sayfa, renkler }: { yorum: HazirYorum; sayfa: Sayfa; renkler: Renk[] }) {
  return (
    <div className="max-w-[38rem] space-y-5">
      <p>
        {yorum.aciklama} <Kontrol gerekli={yorum.aciklama_kontrol_gerekli} />
      </p>
      {yorum.ogeler.length > 0 && (
        <div>
          <AltBaslik>Görselde ne nerede?</AltBaslik>
          <dl className="mt-1 space-y-2">
            {yorum.ogeler.map((o, i) => (
              <div key={i}>
                {o.yer && <dt className="inline font-semibold">{o.yer}: </dt>}
                <dd className="inline">
                  {o.ne}
{" "}
                  {renkler[o.renk_no] && <RenkAdi renk={renkler[o.renk_no]} />} <Kontrol gerekli={o.kontrol_gerekli} />
                </dd>
              </div>
            ))}
          </dl>
        </div>
      )}
      {yorum.seriler.some((s) => renkler[s.renk_no]) && (
        <div>
          <AltBaslik>{sayfa.degisimler.length ? "Düzeltilmiş grafikte" : "Grafikte"} hangi renk neyi gösteriyor?</AltBaslik>
          <ul className="mt-1 space-y-1">
            {yorum.seriler.map((s, i) => (
              <li key={i}>
                {renkler[s.renk_no] && (
                  <>
                    <RenkAdi renk={renkler[s.renk_no]} />:{" "}
                  </>
                )}
                <strong>{s.ad}</strong> <Kontrol gerekli={s.kontrol_gerekli} />
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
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
    <div className="flex flex-wrap items-center gap-2">
      {sesVar && (
        <button type="button" onClick={dinle} className={KUCUK}>
          {okuyor ? "Durdur" : "Dinle"}
        </button>
      )}
      <button type="button" onClick={() => void kopyala()} className={KUCUK}>
        <span role="status">{kopya === "tamam" ? "Kopyalandı" : kopya === "hata" ? "Kopyalanamadı" : "Kopyala"}</span>
      </button>
      {yorum.onbellekten && <span className="ml-1 text-kucuk text-gri">önbellekten</span>}
    </div>
  );
}

const benzersiz = (x: string[]) => [...new Set(x)];

function DegerTablosu({ yorum, kategoriler, seriler }: { yorum: HazirYorum; kategoriler: string[]; seriler: string[] }) {
  const hucre = (seri: string, kategori: string) => {
    const bulunan = yorum.degerler.filter((d) => d.seri === seri && d.kategori === kategori);
    // İşaret sayının solunda: sayılar sağda alt alta hizalı kalır
    return bulunan.length
      ? bulunan.map((d, i) => (
          <span key={i} className="flex flex-wrap items-center justify-end gap-x-2 gap-y-0.5">
            <Kontrol gerekli={d.kontrol_gerekli} />
            {d.deger}
          </span>
        ))
      : "–";
  };
  const TH = "py-2 pl-4 text-right align-bottom font-bold";
  const TD = "py-2 pl-4 text-right align-top tabular-nums";
  const tekSutun = kategoriler.length === 1; // pasta gibi: her seri bir satır
  return (
    <div className="max-h-[30rem] overflow-auto border-y-2 border-murekkep" tabIndex={0} role="region" aria-label="Okunan değerler tablosu">
      <table className="w-full border-collapse">
        <thead className="sticky top-0 bg-white">
          <tr className="border-b border-murekkep">
            <th scope="col" className="py-2 text-left align-bottom font-bold">{tekSutun ? "Veri" : <span className="sr-only">Kategori</span>}</th>
            {tekSutun ? (
              <th scope="col" className={TH}>{kategoriler[0] || "Değer"}</th>
            ) : (
              seriler.map((s) => <th key={s} scope="col" className={TH}>{s || "Değer"}</th>)
            )}
          </tr>
        </thead>
        <tbody>
          {(tekSutun ? seriler : kategoriler).map((satir) => (
            <tr key={satir} className="border-b last:border-b-0">
              <th scope="row" className="py-2 text-left align-top font-normal">{satir}</th>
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

function csvIndir(yorum: HazirYorum, ad: string) {
  const adres = URL.createObjectURL(new Blob([csvMetni(yorum.degerler)], { type: "text/csv;charset=utf-8" }));
  const bag = document.createElement("a");
  bag.href = adres;
  bag.download = ad;
  bag.click();
  window.setTimeout(() => URL.revokeObjectURL(adres), 1000);
}

export function Degerler({ yorum, csvAdi }: { yorum: HazirYorum; csvAdi: string }) {
  const kategoriler = benzersiz(yorum.degerler.map((d) => d.kategori));
  const seriler = benzersiz(yorum.degerler.map((d) => d.seri));
  const genis = kategoriler.length > 1 && seriler.length > 3; // yan sütuna sığmaz, metnin altına konur
  return (
    <div className={genis ? "rapor-geni" : "rapor-yani"}>
      <div className="mb-2 flex min-h-9 flex-wrap items-center justify-between gap-2">
        <AltBaslik>Okunan değerler</AltBaslik>
        {yorum.degerler.length > 0 && (
          <button type="button" onClick={() => csvIndir(yorum, csvAdi)} className={KUCUK}>
            CSV indir
          </button>
        )}
      </div>
      {yorum.degerler.length ? (
        <DegerTablosu yorum={yorum} kategoriler={kategoriler} seriler={seriler} />
      ) : (
        <p className="text-gri">Bu görselde tabloya aktarılacak değer bulunamadı.</p>
      )}
    </div>
  );
}

export function KullanilamiyorNotu({ neden }: { neden: string }) {
  return <Uyari>Yapay zekâ şu an kullanılamıyor. {neden} Renk düzeltmesi bundan etkilenmez.</Uyari>;
}

export function RaporMetni({ sayfa, yorum, onAcikla, csvAdi }: {
  sayfa: Sayfa;
  yorum: YorumDurumu;
  onAcikla: () => void;
  csvAdi: string;
}) {
  const hazir = yorum?.durum === "hazir" ? yorum : null;
  const bekliyor = yorum?.durum === "bekliyor";
  const renkler = ekrandakiRenkler(sayfa);

  return (
    <>
      <Bulgular sayfa={sayfa} />
      <section className="rapor-satiri" aria-labelledby="anlatim">
        <h2 id="anlatim" className="text-baslik font-bold">Görsel ne anlatıyor</h2>
        <div aria-live="polite" className="min-w-0 space-y-5">
          {hazir ? (
            <>
              {hazir.baslik && <h3 className="text-baslik font-bold">{hazir.baslik}</h3>}
              <AciklamaAraclari yorum={hazir} renkler={renkler} />
              <p className="max-w-[38rem] font-semibold">
                Açıklamayı ve değerleri yapay zekâ yazdı, hata yapabilir. &quot;kontrol et&quot; yazan bilgiler görselde yazılı olmayabilir; onlara görselden bak.
              </p>
              <Aciklama yorum={hazir} sayfa={sayfa} renkler={renkler} />
            </>
          ) : (
            <>
              {yorum?.durum === "kullanilamiyor" && <KullanilamiyorNotu neden={yorum.neden} />}
              <p className="max-w-[38rem]">{DAVET[sayfa.durum]} Yapay zekâ neyin nerede olduğunu ve renklerin neyi ayırdığını yazar.</p>
              <button type="button" data-acikla disabled={bekliyor} onClick={onAcikla} className={ANA}>
                {bekliyor && <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />}
                {bekliyor ? "Yapay zekâ okuyor…" : "Yapay zekâ ile açıkla"}
              </button>
              <p className="text-kucuk text-gri">Basarsan bu sayfanın görseli Google Gemini servisine gönderilir.</p>
            </>
          )}
        </div>
        {hazir && hazir.grafik_sayisi <= 1 && <Degerler yorum={hazir} csvAdi={csvAdi} />}
      </section>
    </>
  );
}
