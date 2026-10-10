---
skill: ksef
danaco-id: danaco-id-0102
program: ksef
plik: references/polskie-znaki-i-xml.md
temat: "Polskie znaki, znaki specjalne i biały znak w XML faktury: kodowanie, escapowanie, nazwy firm z ampersandem, wykrywanie zepsutego tekstu"
---

# Polskie znaki i znaki specjalne w XML

## Kiedy czytać ten plik

Gdy dane klienta pochodzą z Excela, CSV, starego systemu lub kopiowania z internetu, gdy nazwa firmy zawiera `&`,
cudzysłów lub apostrof, albo gdy w KSeF pojawiły się „krzaczki” (`Å‚`, `Ä…`).

## Zasady

1. Plik jest UTF-8 bez BOM, deklaracja `<?xml version="1.0" encoding="UTF-8"?>`. `buduj-fa3.py` zapisuje tak
   zawsze (`open(..., encoding="utf-8")`).
2. `&`, `<`, `>` w tekście muszą być encjami (`&amp;`, `&lt;`, `&gt;`). Skrypt robi to sam
   (`xml.sax.saxutils.escape`): `Żółć & Spółka Sp. z o.o.` trafia do pliku jako `Żółć &amp; Spółka Sp. z o.o.`
   i przechodzi `waliduj` oraz KSeF. Cudzysłów i apostrof w treści elementu escapować nie trzeba.
3. Biały znak: pola tekstowe są zwijane (`" ".join(s.split())`), więc twarda spacja (U+00A0), spacja zerowej
   szerokości, tabulator i nowe wiersze z wklejonego tekstu znikają. Bez tego system księgowy nabywcy dostaje
   inny tekst niż ten, który widzi użytkownik.
4. Limity długości pól (w skrypcie: nazwa podmiotu 512, nazwa towaru 256, stopka 3500 znaków) skrypt egzekwuje:
   odrzuca dłuższy tekst z nazwą pola, zamiast ucinać.

## Co przechodzi schemat, a jest błędem

Sprawdzone 10.10.2026 plikami testowymi na `ksef-narzedzia waliduj` (cztery pierwsze dały `OK`) i `audyt-fa3.py`:

| Plik | `waliduj` | `audyt-fa3.py` | Skutek w KSeF |
|---|---|---|---|
| „Żółć” odczytane jako latin1 (podwójne kodowanie) | OK | E13 ślad podwójnego kodowania | faktura przyjęta z krzaczkami na stałe, tylko korekta |
| deklaracja ISO-8859-2, bajty latin2 | OK | E13 niepoprawny UTF-8 | paczka przyjmuje wyłącznie UTF-8 |
| BOM na początku | OK | U01 usuń BOM | część parserów się potyka |
| twarda spacja w nazwie towaru | OK | U02 | nabywca widzi inny tekst niż w systemie |
| `&` bez encji | BLAD (`xmlParseEntityRef`) | E00 ParseError | niepoprawny XML, nie dochodzi do schematu |

Wniosek: `waliduj` nie widzi zepsutych liter, bo każdy ciąg znaków jest dla schematu poprawny. Zepsuty tekst
wyłapuje tylko `audyt-fa3.py` i oczy. Po wygenerowaniu zawsze wydrukuj nazwy stron i pierwszy wiersz towarów i
przeczytaj je.

## Skąd biorą się krzaczki i jak je naprawić

| Przyczyna | Rozpoznanie | Naprawa |
|---|---|---|
| CSV z Excela w cp1250, czytany jako UTF-8 | zamiast ą ć ę ł ń ó ś ź ż znaki zastępcze `�` | czytaj `encoding="cp1250"` (lub `iconv -f CP1250`), zapisz UTF-8 |
| UTF-8 przeczytany jako latin1 i zapisany ponownie | `Å‚`, `Ä…`, `Ã³` | odwróć: `s.encode("latin-1").decode("utf-8")` na źródle, nie w XML |
| JSON z ucieczkami `ł` | w terminalu `ł` zamiast ł | `json.load` zwraca poprawny tekst; zapisuj z `ensure_ascii=False` |
| ucięcie na bajtach (limit znaków liczony bajtowo) | brak ostatniej litery, połowa znaku | tnij po znakach, nie po bajtach |

Przykład detekcji w danych wejściowych przed budową (to samo co E13):

```python
import re
PODWOJNE = re.compile("Ä[\u0085\u0087\u0099ąćę]|Å[\u0082\u0084\u009bº¼\u0081\u0083\u009a]|Ã[\u0093³]")
assert not PODWOJNE.search(tekst_z_systemu), "dane mają ślad podwójnego kodowania"
```

## Nazwy i adresy: formy, które lubią psuć faktury

- Nazwa nabywcy z tabeli klientów bywa pisana WIELKIMI LITERAMI i ze skrótami; na fakturze ma być nazwa z
  rejestru. Pobierz ją z `gus-regon` (dane rejestrowe) albo `api-pl krs`, jeśli klient nie ma lepszego źródła.
- Znak końca wiersza w adresie (`ul. Długa 1\n80-001 Gdańsk`) rozbij na `AdresL1` i `AdresL2`; skrypt zwija nowy
  wiersz w spację i zgubiłby podział. W JSON są osobne pola `l1`, `l2`.
- Myślnik (en dash `–`) i cudzysłowy drukarskie są poprawnymi znakami Unicode; nie zamieniaj ich „dla
  bezpieczeństwa” na ASCII, zmieniłbyś dane klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ksef` · danaco-id-0102 · plik `references/polskie-znaki-i-xml.md`
