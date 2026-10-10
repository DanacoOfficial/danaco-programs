// skill: observable
// danaco-id: danaco-id-0156
// program: observable
// plik: assets/wzorzec-raportu/src/lib/pl.js
// Polskie formaty liczb i dat oraz paleta dostępna dla daltonistów, wspólne dla wszystkich stron raportu.
const grupowanie = {useGrouping: "always"};

export const liczba = (x) => new Intl.NumberFormat("pl-PL", {maximumFractionDigits: 0, ...grupowanie}).format(x);
export const liczbaDz = (x, miejsca = 1) =>
  new Intl.NumberFormat("pl-PL", {minimumFractionDigits: miejsca, maximumFractionDigits: miejsca, ...grupowanie}).format(x);
export const zl = (x) => `${liczba(x)} zł`;
export const zlKrotko = (x) => {
  if (Math.abs(x) >= 1e6) return `${liczbaDz(x / 1e6)} mln zł`;
  if (Math.abs(x) >= 1e3) return `${liczba(x / 1e3)} tys. zł`;
  return zl(x);
};
export const procent = (u, miejsca = 1) =>
  new Intl.NumberFormat("pl-PL", {style: "percent", minimumFractionDigits: miejsca, maximumFractionDigits: miejsca}).format(u);
export const zmiana = (u, miejsca = 1) =>
  new Intl.NumberFormat("pl-PL", {style: "percent", signDisplay: "exceptZero", minimumFractionDigits: miejsca, maximumFractionDigits: miejsca}).format(u);

// Odmiana rzeczownika: 1 zamówienie, 2 zamówienia, 5 zamówień, 22 zamówienia, 12 zamówień.
export const odmiana = (n, jeden, kilka, wiele) => {
  const k = Math.abs(n) % 100, j = k % 10;
  if (Math.abs(n) === 1) return jeden;
  return j >= 2 && j <= 4 && !(k >= 12 && k <= 14) ? kilka : wiele;
};

export const miesiacKrotko = (d) => new Intl.DateTimeFormat("pl-PL", {month: "short", timeZone: "UTC"}).format(d).replace(".", "");
export const miesiacRok = (d) => new Intl.DateTimeFormat("pl-PL", {month: "long", year: "numeric", timeZone: "UTC"}).format(d);
export const dzienMiesiac = (d) => new Intl.DateTimeFormat("pl-PL", {day: "numeric", month: "long", timeZone: "UTC"}).format(d);
export const dniTygodnia = ["pon", "wt", "śr", "czw", "pt", "sob", "niedz"];
export const dniPelne = ["w poniedziałek", "we wtorek", "w środę", "w czwartek", "w piątek", "w sobotę", "w niedzielę"];

// Okabe-Ito: osiem kolorów rozróżnialnych przy protanopii, deuteranopii i tritanopii. Kolejność ma znaczenie: używaj od początku.
export const kolory = {
  niebieski: "#0072B2", pomaranczowy: "#E69F00", zielony: "#009E73", niebieskiNeb: "#56B4E9",
  czerwony: "#D55E00", fioletowy: "#CC79A7", zolty: "#F0E442", szary: "#8a8f98"
};
export const serie = [kolory.niebieski, kolory.pomaranczowy, kolory.zielony, kolory.fioletowy];
export const akcent = kolory.niebieski;
export const tlo = "#9aa3ae";

// Pismo osi i podpisów w Plot domyślnie ma 10 px, poniżej progu czytelności; 13 px i krój strony.
export const stylWykresu = {fontSize: "13px", fontFamily: "inherit", overflow: "visible"};

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `observable` · danaco-id-0156 · plik `assets/wzorzec-raportu/src/lib/pl.js`
