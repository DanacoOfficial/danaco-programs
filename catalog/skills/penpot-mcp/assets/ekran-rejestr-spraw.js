// skill: penpot-mcp | danaco-id: danaco-id-0589 | plik: assets/ekran-rejestr-spraw.js
// Rejestr spraw kancelarii: tokeny, biblioteka, komponent znacznika statusu i ekran 1280x800 w układach flex.
const T = { papier: "#F5F1E8", tusz: "#16213A", tuszBlady: "#5B6477", linia: "#DCD5C4", biel: "#FFFFFF", ceglasty: "#B3432A", zielen: "#2F6B4F", bursztyn: "#9A6A12" };

// 1. Tokeny: zestaw "kancelaria" z kolorami i odstępami; ekran bierze wartości stąd, nie z napisów w kodzie.
// Skrypt jest powtarzalny: przy ponownym uruchomieniu czyści stronę i nie dubluje zestawu, kolorów ani komponentów.
penpot.root.children.forEach(s => s.remove());
penpot.library.local.components.filter(c => c.path === "Znacznik statusu").forEach(c => c.remove());
const kat = penpot.library.local.tokens;
const zestaw = kat.sets.find(s => s.name === "kancelaria") ?? kat.addSet({ name: "kancelaria" });
if (!zestaw.active) zestaw.toggleActive();
const maToken = n => zestaw.tokens.some(t => t.name === n);
for (const [k, v] of Object.entries(T)) if (!maToken(`kolor.${k}`)) zestaw.addToken({ type: "color", name: `kolor.${k}`, value: v });
for (const [k, v] of Object.entries({ xs: 4, s: 8, m: 16, l: 24, xl: 40 })) if (!maToken(`odstep.${k}`)) zestaw.addToken({ type: "spacing", name: `odstep.${k}`, value: v });

// 2. Biblioteka kolorów (widoczna w panelu zasobów klienta).
for (const [k, v] of Object.entries(T)) if (!penpot.library.local.colors.some(c => c.name === `kancelaria/${k}`)) { const c = penpot.library.local.createColor(); c.name = `kancelaria/${k}`; c.color = v; }

// 3. Pomocnicze: tekst z krojem, plansza flex.
const tekst = (rodzic, tresc, { rodzina = "Inter", waga = 400, rozmiar = 14, kolor = T.tusz, wys = 1.4 } = {}) => {
  const t = penpot.createText(tresc);
  if (!t) throw new Error("createText zwrócił null (pusty napis?)");
  t.fontFamily = rodzina; t.fontWeight = String(waga); t.fontStyle = "normal"; t.fontSize = String(rozmiar); t.lineHeight = String(wys); t.fills = [{ fillColor: kolor, fillOpacity: 1 }];
  rodzic.appendChild(t); t.growType = "auto-width"; return t;
};
const plansza = (rodzic, nazwa, dir, { gap = 0, pad = [0, 0, 0, 0], tlo = null, szer = null, wys = null, alignItems = "start", justify = "start" } = {}) => {
  const b = penpot.createBoard(); b.name = nazwa; if (rodzic) rodzic.appendChild(b);
  b.fills = tlo ? [{ fillColor: tlo, fillOpacity: 1 }] : []; b.clipContent = false;
  const l = b.addFlexLayout(); l.dir = dir; l.rowGap = gap; l.columnGap = gap;
  [l.topPadding, l.rightPadding, l.bottomPadding, l.leftPadding] = pad; l.alignItems = alignItems; l.justifyContent = justify;
  if (szer) b.resize(szer, b.height); if (wys) b.resize(b.width, wys);
  l.horizontalSizing = szer ? "fix" : "auto"; l.verticalSizing = wys ? "fix" : "auto"; return b;
};

// 4. Komponent: znacznik statusu (kropka + tekst), trzy tony.
const znacznik = (rodzic, tekstStatusu, kolor) => {
  const z = plansza(rodzic, tekstStatusu, "row", { gap: 8, alignItems: "center" });
  const k = penpot.createEllipse(); k.resize(8, 8); k.fills = [{ fillColor: kolor, fillOpacity: 1 }]; k.name = "Kropka"; z.appendChild(k);
  tekst(z, tekstStatusu, { waga: 500, rozmiar: 13, kolor }); return z;
};
// Wzorce komponentów zostają na planszy poza ekranem: usunięcie kształtu wzorca usuwa komponent z biblioteki.
const wzorce = plansza(penpot.root, "Biblioteka/Znaczniki", "row", { gap: 24, pad: [24, 24, 24, 24], tlo: T.biel });
wzorce.x = 0; wzorce.y = 900;
const probki = [["Wyznaczona", T.bursztyn], ["W toku", T.zielen], ["Pilna", T.ceglasty]].map(([s, k]) => znacznik(wzorce, s, k));
const komponenty = probki.map(p => penpot.library.local.createComponent([p]));
// Nazwa ze znakiem "/" to ścieżka: c.path = "Znacznik statusu", c.name = "Pilna".
komponenty.forEach((c, i) => { c.name = `Znacznik statusu/${probki[i].name}`; });

// 5. Ekran.
const ekran = plansza(null, "Rejestr spraw / 1280", "row", { tlo: T.papier, szer: 1280, wys: 800 }); penpot.root.appendChild(ekran);
ekran.x = 0; ekran.y = 0;
const menu = plansza(ekran, "Menu", "column", { gap: 4, pad: [32, 24, 32, 24], tlo: T.tusz, szer: 248, wys: 800 });
menu.layoutChild.verticalSizing = "fill";
tekst(menu, "Kancelaria\nNaharnowicz", { rodzina: "Source Serif 4", waga: 600, rozmiar: 22, kolor: T.papier, wys: 1.15 });
const odstep = plansza(menu, "Odstęp", "row", { szer: 1, wys: 36 });
[["Sprawy", true], ["Terminy", false], ["Dokumenty", false], ["Rozliczenia", false]].forEach(([n, a]) => {
  const p = plansza(menu, `Pozycja/${n}`, "row", { pad: [10, 12, 10, 12], tlo: a ? "#243252" : null, szer: 200, alignItems: "center" });
  p.borderRadius = 6; tekst(p, n, { waga: a ? 600 : 400, rozmiar: 15, kolor: a ? T.biel : "#AEB6C8" });
});

const tresc = plansza(ekran, "Treść", "column", { gap: 24, pad: [40, 48, 40, 48], szer: 1032, wys: 800 });
tresc.layoutChild.horizontalSizing = "fill";
tekst(tresc, "Sprawy w toku", { rodzina: "Source Serif 4", waga: 600, rozmiar: 36, wys: 1.1 });
tekst(tresc, "Dwanaście spraw, trzy wymagają działania przed piątkiem.", { rozmiar: 16, kolor: T.tuszBlady });

const tabela = plansza(tresc, "Tabela spraw", "column", { tlo: T.biel, szer: 936 });
tabela.layoutChild.horizontalSizing = "fill"; tabela.borderRadius = 8; tabela.strokes = [{ strokeColor: T.linia, strokeWidth: 1, strokeAlignment: "inner" }];
const wiersz = (c1, c2, c3, c4, naglowek) => {
  const w = plansza(tabela, naglowek ? "Wiersz/nagłówek" : `Wiersz/${c1}`, "row", { pad: [16, 24, 16, 24], szer: 936, alignItems: "center" });
  w.layoutChild.horizontalSizing = "fill";
  const kol = (txt, sz, opcje) => { const k = plansza(w, "Komórka", "row", { szer: sz, alignItems: "center" }); if (typeof txt === "string" && txt) tekst(k, txt, opcje); return k; };
  kol(c1, 160, naglowek ? { rozmiar: 12, waga: 600, kolor: T.tuszBlady } : { rozmiar: 14, waga: 600 });
  kol(c2, 340, naglowek ? { rozmiar: 12, waga: 600, kolor: T.tuszBlady } : { rozmiar: 15 });
  kol(c3, 180, naglowek ? { rozmiar: 12, waga: 600, kolor: T.tuszBlady } : { rozmiar: 14, kolor: T.tuszBlady });
  const ostatnia = kol(naglowek ? c4 : "", 160, { rozmiar: 12, waga: 600, kolor: T.tuszBlady });
  if (!naglowek) ostatnia.appendChild(c4.instance());
  { const l = plansza(tabela, "Linia", "row", { szer: 936, wys: 1, tlo: T.linia }); l.layoutChild.horizontalSizing = "fill"; }
};
wiersz("SYGNATURA", "SPRAWA", "TERMIN", "STATUS", true);
wiersz("I C 412/26", "Zachowek po zmarłym, powód Nowak", "14 paź 2026", komponenty[2]);
wiersz("VIII GC 88/26", "Zapłata za dostawę, pozwana spółka Alfa", "21 paź 2026", komponenty[1]);
wiersz("II K 301/25", "Obrona w sprawie o zniesławienie", "03 lis 2026", komponenty[0]);
wiersz("III RC 17/26", "Alimenty, zmiana wysokości", "10 lis 2026", komponenty[1]);

await new Promise(r => setTimeout(r, 600));
return { ekran: ekran.id, dzieci: ekran.children.length, wys: tabela.height };

// ---
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `penpot-mcp` · danaco-id-0589 · plik `assets/ekran-rejestr-spraw.js`
