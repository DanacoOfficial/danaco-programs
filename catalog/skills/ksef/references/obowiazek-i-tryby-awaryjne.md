---
skill: ksef
danaco-id: danaco-id-0102
program: ksef
plik: references/obowiazek-i-tryby-awaryjne.md
temat: "Terminy obowiązku KSeF, skutki prawne wysyłki, korekty, tryby awaryjne i odczyt komunikatów Latarni"
---

# Obowiązek KSeF, skutki prawne i tryby awaryjne

## Kiedy czytać ten plik

Gdy planujesz integrację fakturowania u klienta, ustalasz, od kiedy klient musi wystawiać faktury w KSeF,
co zrobić z błędną fakturą albo jak postąpić przy awarii systemu.

## Terminy obowiązku

Stan prawny po nowelizacji ustawy o VAT z 2025 r.; przed wdrożeniem u klienta sprawdź komunikaty MF na
ksef.podatki.gov.pl:

- od 1.02.2026 — podatnicy ze sprzedażą powyżej 200 mln zł w 2024 r.;
- od 1.04.2026 — pozostali czynni podatnicy VAT;
- od 1.01.2027 — najmniejsi (sprzedaż dokumentowana fakturami do 10 000 zł brutto miesięcznie);
- kary za naruszenia — od 2027 r.

## Skutki prawne, które wpływają na integrację

- Faktura wysłana online jest wystawiona w dniu przesłania do KSeF, a otrzymana przez nabywcę w dniu nadania
  numeru KSeF — nie w dniu z pola `P_1` ani w dniu wysłania PDF.
- Nie ma anulowania. Błąd naprawia faktura korygująca (`RodzajFaktury` `KOR`) z `DaneFaKorygowanej` (numer
  i numer KSeF faktury pierwotnej). Numer KSeF zapisuj w systemie sprzedaży przy każdej fakturze.
- Konsument (nabywca bez NIP) nie odbiera faktur z KSeF — dostaje wizualizację z kodem QR.

## Tryby awaryjne

| Tryb | Kiedy | Co robić |
|---|---|---|
| offline24 | wystawienie poza KSeF z przyczyn po stronie podatnika | przesłanie najpóźniej następnego dnia roboczego |
| awaria ogłoszona przez MF | komunikat w Latarni | dłuższy termin dosłania według komunikatu |
| awaria całkowita | komunikat `TOTAL_FAILURE` | faktury poza KSeF, dosłanie po zakończeniu awarii |

Faktura przekazywana nabywcy poza KSeF (wydruk, PDF) musi mieć kod QR weryfikacji, a w trybie offline także
kod z certyfikatem wystawcy. To wymaga certyfikatu KSeF klienta — na TEST nie sprawdzone.

## Odczyt Latarni

`ksef lighthouse status` i `ksef lighthouse messages` czytają publiczny status bez logowania. 10.10.2026 `ksef lighthouse status`
zwracał `TOTAL_FAILURE` z 31.01.2026 z `end: None` — komunikat archiwalny bez zamknięcia. Patrz na
`start` i `published`: świeży wpis bez `end` traktuj jako trwającą awarię i tryb awaryjny, stary — jako
nieaktualny i potwierdź stan próbą logowania (`ksef health check`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ksef` · danaco-id-0102 · plik `references/obowiazek-i-tryby-awaryjne.md`
