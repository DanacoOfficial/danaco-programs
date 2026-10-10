---
skill: petl
danaco-id: danaco-id-0161
program: petl
plik: references/polskie-dane.md
temat: "Polskie pliki CSV od klienta: kodowanie, separator, kwoty ze spacją i przecinkiem, daty, sortowanie po polsku, skrypt normalizujący"
---

# Polskie dane

## Kiedy czytać ten plik

Gdy dostajesz CSV z polskiego Excela, z księgowości albo z systemu urzędowego i musisz uzyskać plik
UTF-8 z kropką dziesiętną i datami ISO.

## Typowe cechy plików z Excela

| Cecha | Objaw | Rozwiązanie |
|---|---|---|
| kodowanie CP1250 | `UnicodeDecodeError: 'charmap' codec can't decode byte 0x81…` albo krzaki `Ł` | `fromcsv(…, encoding='cp1250')`; plik w UTF-8 czytany jako CP1250 też się wywala |
| BOM na początku | w nazwie pierwszej kolumny jest niewidoczny znak BOM | `encoding='utf-8-sig'` |
| separator `;` | cały wiersz w jednej kolumnie | `delimiter=';'` |
| kwota `1 299,90` | spacja (zwykła albo twarda, U+00A0) jako separator tysięcy | usuń spacje i twarde spacje, potem przecinek na kropkę |
| pusta kwota | `float('')` rzuca wyjątek | warunek `if v else None` |
| data `31.12.2026` | tekst | `strptime(v, '%d.%m.%Y')` — poprawna data, w odróżnieniu od odwrócenia napisu |
| zapis dla Excela | Excel czyta UTF-8 bez BOM jako CP1250 | `tocsv(…, encoding='utf-8-sig')` albo `cp1250` |

Konwersja kwoty w wyrażeniu:

```
petl "fromcsv('s.csv', delimiter=';').convert('kwota', lambda v: float(v.replace(' ','').replace(',','.')) if v else None, failonerror=True).tocsv(lineterminator='\n')"
```

Data z kontrolą kalendarza (odrzuci `32.01.2026`, czego nie zrobi odwracanie napisu):

```
.convert('data', lambda v: __import__('datetime').datetime.strptime(v, '%d.%m.%Y').date().isoformat())
```

## Sortowanie po polsku

Domyślne `sort` porównuje kody znaków, więc `Łódź` ląduje za `Zabrze` — także po `casefold()`. Poprawny
porządek daje kolacja `pl_PL.UTF-8` (na serwerze jest zainstalowana): klucz `locale.strxfrm` w dodatkowej
kolumnie. Porządek wzorcowy: `Alfa`, `Łódź`, `Śląsk`, `Zabrze`, `zebra`. Robi to opcja `--sortuj`
skryptu `scripts/normalizuj-csv.py`.  Zmienna `LC_ALL` nie zmienia sortowania petl — Python porównuje kody znaków niezależnie od niej.

## Skrypt normalizujący

`scripts/normalizuj-csv.py` wykonuje całość jednym poleceniem Pythonem środowiska petl
(`/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python`):

```
normalizuj-csv.py WEJSCIE.csv WYJSCIE.csv --kwoty kwota --daty data --sortuj klient --unikalne id
```

- kodowanie (UTF-8 z BOM albo CP1250) i separator (`;`, `,`, tabulator, `|`) wykrywa sam; przy jednej
  kolumnie z przecinkiem dziesiętnym wykrycie separatora jest niejednoznaczne — wskaż `--separator ';'`;
- obcina spacje na brzegach każdej komórki;
- `--kwoty` i `--daty` (formaty `dd.mm.rrrr`, `dd-mm-rrrr`, `dd/mm/rrrr`, `rrrr-mm-dd`) zamieniają kolumny;
  komórka nie do zamiany zostaje oznaczona `BŁĄD`, a skrypt kończy się kodem 1 i podaje liczbę takich wierszy;
- `--unikalne kolumna` zostawia pierwszy wiersz o danej wartości;
- wynik: UTF-8, separator `,`, końce wierszy LF, pusta kwota i data jako puste pole.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `petl` · danaco-id-0161 · plik `references/polskie-dane.md`
