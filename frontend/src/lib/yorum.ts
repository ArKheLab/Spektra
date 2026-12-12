import type { Deger, HazirYorum, Renk } from "./api";

export const KONTROL = "⚠ kontrol et";

const isaret = (gerekli: boolean) => (gerekli ? ` (${KONTROL})` : "");

/** Sesli okunacak metin: açıklama ve neyin nerede olduğu. */
export function okunacakMetin(y: HazirYorum): string {
  return [y.baslik, y.aciklama, ...y.ogeler.map((o) => (o.yer ? `${o.yer}: ${o.ne}` : o.ne))]
    .filter(Boolean)
    .map((m) => (/[.!?]$/.test(m) ? m : m + "."))
    .join(" ");
}

export function kopyalanacakMetin(y: HazirYorum, renkler: Renk[]): string {
  const satirlar = [y.baslik, y.aciklama + isaret(y.aciklama_kontrol_gerekli)].filter(Boolean);
  if (y.ogeler.length) {
    satirlar.push("", "Görselde ne nerede?");
    for (const o of y.ogeler) {
      const renk = renkler[o.renk_no];
      satirlar.push(`- ${o.yer ? o.yer + ": " : ""}${o.ne}${renk ? ` (${renk.ad})` : ""}${isaret(o.kontrol_gerekli)}`);
    }
  }
  if (y.seriler.length) {
    satirlar.push("", "Hangi renk neyi gösteriyor?");
    for (const s of y.seriler) {
      const renk = renkler[s.renk_no];
      satirlar.push(`- ${renk ? renk.ad + ": " : ""}${s.ad}${isaret(s.kontrol_gerekli)}`);
    }
  }
  if (y.degerler.length) {
    satirlar.push("", "Okunan değerler");
    for (const d of y.degerler) {
      satirlar.push(`- ${[d.seri, d.kategori].filter(Boolean).join(", ")}: ${d.deger}${isaret(d.kontrol_gerekli)}`);
    }
  }
  satirlar.push("", "Bu metni yapay zekâ yazdı, hata yapabilir.");
  return satirlar.join("\n");
}

/** Türkçe Excel noktalı virgülle ayrılmış dosyayı doğrudan sütunlara böler. */
export function csvMetni(degerler: Deger[]): string {
  const hucre = (x: string) => {
    // "=", "+", "-", "@" ile başlayan metni Excel formül sayar; sayılar hariç başına ' konur
    const guvenli = /^[=+\-@\t\r]/.test(x) && !/^[+-]?[\d.,]+\s*%?$/.test(x) ? "'" + x : x;
    return `"${guvenli.replace(/"/g, '""')}"`;
  };
  const satirlar = [
    ["Seri", "Kategori", "Değer", "Kontrol"],
    ...degerler.map((d) => [d.seri, d.kategori, d.deger, d.kontrol_gerekli ? "kontrol et" : ""]),
  ];
  return "﻿" + satirlar.map((s) => s.map(hucre).join(";")).join("\r\n");
}
