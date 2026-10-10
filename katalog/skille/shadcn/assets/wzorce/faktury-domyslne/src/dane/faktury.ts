// skill: shadcn · danaco-id: danaco-id-1102 · program: shadcn · plik: assets/wzorce/faktury-domyslne/src/dane/faktury.ts
export type StatusFaktury = "do-akceptacji" | "zaakceptowana" | "odrzucona" | "zaplacona"

export type Faktura = {
  id: string
  numer: string
  dostawca: string
  opis: string
  kategoria: string
  wystawiona: string
  termin: string
  netto: number
  vat: number
  status: StatusFaktury
}

// Stały dzień odniesienia: lista "po terminie" i zrzuty ekranu nie zależą od zegara maszyny.
export const DZIEN_ODNIESIENIA = "2026-10-10"

export const FAKTURY: Faktura[] = [
  { id: "f1", numer: "FV/2026/10/0412", dostawca: "Hurtownia Elektryczna Beskid", opis: "Przewody i rozdzielnica, budowa przy ul. Lipowej", kategoria: "Materiały", wystawiona: "2026-09-24", termin: "2026-10-08", netto: 12840.0, vat: 2953.2, status: "do-akceptacji" },
  { id: "f2", numer: "2026/09/118", dostawca: "Drukarnia Wiślana", opis: "Druk 2000 ulotek A5, folia matowa", kategoria: "Marketing", wystawiona: "2026-09-29", termin: "2026-10-13", netto: 1860.0, vat: 427.8, status: "do-akceptacji" },
  { id: "f3", numer: "FV 331/10/2026", dostawca: "PHU Kowalczyk Transport", opis: "Dowóz kruszywa, 6 kursów", kategoria: "Transport", wystawiona: "2026-10-01", termin: "2026-10-15", netto: 4200.0, vat: 966.0, status: "do-akceptacji" },
  { id: "f4", numer: "BS/2026/0877", dostawca: "Bit-Serwis Komputerowy", opis: "Wymiana dysków w serwerze plików", kategoria: "Sprzęt", wystawiona: "2026-09-18", termin: "2026-10-02", netto: 3150.0, vat: 724.5, status: "do-akceptacji" },
  { id: "f5", numer: "FV/0094/2026", dostawca: "Papiernia Tarnowska", opis: "Papier ksero, koperty, segregatory", kategoria: "Biuro", wystawiona: "2026-10-02", termin: "2026-10-16", netto: 689.4, vat: 158.56, status: "do-akceptacji" },
  { id: "f6", numer: "LS/10/2026/17", dostawca: "Lex Szkolenia", opis: "Szkolenie z zamówień publicznych, 2 osoby", kategoria: "Szkolenia", wystawiona: "2026-10-05", termin: "2026-10-19", netto: 1400.0, vat: 322.0, status: "do-akceptacji" },
  { id: "f7", numer: "R7/2026/0031", dostawca: "Rynek 7 Zarządzanie Nieruchomościami", opis: "Czynsz za biuro, październik", kategoria: "Najem", wystawiona: "2026-10-01", termin: "2026-10-10", netto: 5600.0, vat: 1288.0, status: "do-akceptacji" },
  { id: "f8", numer: "FV/2026/09/0388", dostawca: "Hurtownia Elektryczna Beskid", opis: "Oprawy LED, 40 sztuk", kategoria: "Materiały", wystawiona: "2026-09-10", termin: "2026-09-24", netto: 7360.0, vat: 1692.8, status: "zaakceptowana" },
  { id: "f9", numer: "2026/09/101", dostawca: "Drukarnia Wiślana", opis: "Wizytówki, 500 sztuk", kategoria: "Marketing", wystawiona: "2026-09-08", termin: "2026-09-22", netto: 240.0, vat: 55.2, status: "zaplacona" },
  { id: "f10", numer: "TR/2026/0720", dostawca: "Taxi Centrum Sp. z o.o.", opis: "Przejazdy służbowe, wrzesień", kategoria: "Transport", wystawiona: "2026-09-30", termin: "2026-10-14", netto: 918.0, vat: 211.14, status: "zaakceptowana" },
  { id: "f11", numer: "BS/2026/0861", dostawca: "Bit-Serwis Komputerowy", opis: "Oprogramowanie biurowe, 12 stanowisk", kategoria: "Oprogramowanie", wystawiona: "2026-09-02", termin: "2026-09-16", netto: 4320.0, vat: 993.6, status: "zaplacona" },
  { id: "f12", numer: "WM/2026/222", dostawca: "Wodociągi i Media Południe", opis: "Zużycie wody, trzeci kwartał", kategoria: "Media", wystawiona: "2026-09-26", termin: "2026-10-10", netto: 412.9, vat: 33.03, status: "odrzucona" },
  { id: "f13", numer: "FV/2026/10/0003", dostawca: "Cateringowa Spiżarnia", opis: "Obiady dla ekipy, 3 dni", kategoria: "Inne", wystawiona: "2026-10-06", termin: "2026-10-20", netto: 1560.0, vat: 124.8, status: "do-akceptacji" },
  { id: "f14", numer: "KR/2026/0540", dostawca: "Kurier Ekspres Małopolska", opis: "Przesyłki, wrzesień", kategoria: "Transport", wystawiona: "2026-09-30", termin: "2026-10-14", netto: 286.5, vat: 65.9, status: "zaplacona" },
]

export function brutto(f: Faktura) {
  return Math.round((f.netto + f.vat) * 100) / 100
}

export function poTerminie(f: Faktura) {
  return f.status === "do-akceptacji" && f.termin < DZIEN_ODNIESIENIA
}

// Locale pl-PL domyślnie nie grupuje liczb czterocyfrowych ("2287,80 zł"); w księgach kwoty mają spację tysięcy zawsze.
const kwota = new Intl.NumberFormat("pl-PL", { style: "currency", currency: "PLN", useGrouping: "always" })
const data = new Intl.DateTimeFormat("pl-PL", { day: "numeric", month: "short", year: "numeric" })

export const formatKwota = (v: number) => kwota.format(v)
export const formatData = (iso: string) => data.format(new Date(`${iso}T12:00:00`))

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `shadcn` · danaco-id-1102 · plik `assets/wzorce/faktury-domyslne/src/dane/faktury.ts`
