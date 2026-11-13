---
skill: gus-regon
danaco-id: danaco-id-0101
program: gus-regon
plik: references/reports-and-fields.md
temat: "Raporty BIR 1.1 (P, F, LP, LF, PKD), najważniejsze pola, kody błędów GUS i klucz produkcyjny"
---

# Raporty BIR 1.1, pola i błędy

## Kiedy czytać ten plik

Gdy potrzebujesz pełnego raportu (forma prawna, daty, PKD), czytasz pola wyniku, dostajesz `ErrorCode`
albo konfigurujesz klucz produkcyjny.

## Typy podmiotów i raporty

Pole `Typ` z wyszukania (`nip`, `regon`, `krs`) wskazuje raport:

| `Typ` | `--typ` | Raport BIR 1.1 | Z `--pkd` |
|---|---|---|---|
| P — osoba prawna | `P` | `BIR11OsPrawna` | `BIR11OsPrawnaPkd` |
| F — osoba fizyczna (działalność) | `F` | `BIR11OsFizycznaDaneOgolne` | `BIR11OsFizycznaPkd` |
| LP — jednostka lokalna osoby prawnej | `LP` | `BIR11JednLokalnaOsPrawnej` | bez zmiany |
| LF — jednostka lokalna osoby fizycznej | `LF` | `BIR11JednLokalnaOsFizycznej` | bez zmiany |

`--typ` przyjmuje też pełną nazwę raportu `BIR11…` z dokumentacji GUS. Raport wymaga numeru REGON — NIP daje
`ErrorCode 4` (sprawdzone 10.10.2026: `gus-regon raport 5261040828 --typ P`).

## Najważniejsze pola

Wyszukanie: `Regon`, `Nip`, `Nazwa`, `Wojewodztwo`, `Powiat`, `Gmina`, `Miejscowosc`, `KodPocztowy`, `Ulica`,
`NrNieruchomosci`, `NrLokalu`, `Typ`, `SilosID`, `DataZakonczeniaDzialalnosci` (niepusta = działalność
zakończona).

Raport `P` (prefiks `praw_`): `praw_podstawowaFormaPrawna_Nazwa`, `praw_szczegolnaFormaPrawna_Nazwa`,
`praw_dataPowstania`, `praw_dataRozpoczeciaDzialalnosci`, `praw_dataZawieszeniaDzialalnosci`,
`praw_dataWznowieniaDzialalnosci`, `praw_dataZakonczeniaDzialalnosci`, `praw_dataSkresleniaZRegon`,
`praw_dataOrzeczeniaOUpadlosci`, `praw_adSiedz…` (adres siedziby), `praw_adresEmail`,
`praw_adresStronyinternetowej`.

Raport PKD: lista z `praw_pkdKod`, `praw_pkdNazwa`, `praw_pkdPrzewazajace` (`"1"` = działalność
przeważająca).

## Kody błędów GUS

Program wypisuje błąd GUS jako JSON z kodem wyjścia 0, więc sprawdzaj pole `ErrorCode`:

| `ErrorCode` | Znaczenie |
|---|---|
| 4 | nie znaleziono podmiotu albo wpisu (także raport z NIP zamiast REGON) |

```bash
gus-regon nip 5261040828 2>/dev/null | jq -e 'all(.[]; has("ErrorCode") | not)' >/dev/null && echo znaleziono
```

Nazwa raportu spoza listy (`--typ XYZ`) kończy się komunikatem `blad GUS BIR: 'Invailid report name: XYZ'` i kodem 1.

Kod wyjścia 1: także brak pliku z `GUS_BIR_KLUCZ_PLIK`, klucz odrzucony przez GUS (`blad GUS BIR: klucz
odrzucony…`, bez wypisywania klucza) albo błąd połączenia. Kod 3: pusta odpowiedź.

## Klucz produkcyjny

- Klucz wydaje GUS bezpłatnie (wniosek: regon_bir@stat.gov.pl).
- Podawaj go plikiem z prawami 0600: `GUS_BIR_KLUCZ_PLIK=/ścieżka/do/pliku gus-regon nip …`; zmienna
  `GUS_BIR_KLUCZ` też działa, ale wartość w wierszu polecenia trafia do historii i `ps`.
- Na danaco-nexus 10.10.2026 klucza nie ma (zadanie dla właściciela). Do tego czasu każdy wynik pochodzi ze
  środowiska testowego GUS: nazwa i numery bywają prawdziwe, adres jest fikcyjny (`ul. Test-Krucza`,
  `ul. Test-Wilcza`).
- Sprawdzenie, z którego środowiska jest wynik: komunikat `srodowisko TESTOWE GUS` na stderr. Przy
  przekierowaniu `2>/dev/null` znika — w raportach zawsze odnotuj środowisko.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gus-regon` · danaco-id-0101 · plik `references/reports-and-fields.md`
