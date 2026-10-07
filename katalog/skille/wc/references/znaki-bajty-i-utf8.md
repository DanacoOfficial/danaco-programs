---
skill: wc
danaco-id: danaco-id-0237
program: wc
plik: references/znaki-bajty-i-utf8.md
temat: "Znaki a bajty w UTF-8, polskie litery, limity SMS i meta description, locale, cut -c w uutils, pułapka tr przy zliczaniu"
---

# Znaki, bajty i UTF-8 w liczeniu

**Kiedy czytać ten plik.** Sięgnij po niego, gdy liczysz długość tekstu z polskimi literami (limit SMS, meta description, pole w bazie), gdy wynik `wc -c` nie zgadza się z liczbą znaków widoczną w edytorze albo gdy dane przechodzą przez `tr`, `cut` lub `rev` przed policzeniem. Sprawdzono 01.10.2026 na uutils coreutils 0.10.0 w locale `pl_PL.UTF-8`.

## Cztery liczby, cztery opcje

| Opcja | Co liczy |
|---|---|
| `-l` | znaki końca wiersza (`\n`) |
| `-w` | słowa rozdzielone białymi znakami |
| `-c` | bajty |
| `-m` | znaki (polska litera to jeden znak) |

Przykład: `echo 'Zażółć' | wc -m -c` daje 7 znaków i 11 bajtów. Siódmy znak to koniec wiersza, a bajty to 6 liter (cztery z nich dwubajtowe: ż, ó, ł, ć) razem z `\n`: 6 + 4 + 1 = 11.

## Którą opcję wybrać

| Pytanie | Opcja |
|---|---|
| ile znaków ma tekst (SMS, meta description, pole formularza) | `-m` |
| ile bajtów zajmie plik lub pole w bazie | `-c` |
| ile słów | `-w` |
| ile wierszy | `-l` |

Limit znaków mierz zawsze `-m`, limit rozmiaru pliku `-c`. Dla tekstu z polskimi literami `-c` zawyża wynik, bo każda litera z ogonkiem zajmuje dwa bajty.

## Znak końca wiersza w pomiarach

- `echo` dopisuje `\n`, który `-m` i `-c` liczą jako jeden znak i jeden bajt.
- `printf '%s' 'tekst'` nie dopisuje końca wiersza i daje wynik bez jednej jednostki.
- Do pomiaru samego tekstu, bez końca wiersza, używaj `printf '%s'`.

## Locale

- Domyślne locale serwera to `LANG=pl_PL.UTF-8`.
- W piaskownicy `run_program` proces roboczy ma `LANG=C.UTF-8`, które także jest UTF-8.
- Pomiar znaków zakłada locale UTF-8.
- Do pomiaru znaków ustaw jawnie `LC_ALL=C.UTF-8` albo `LC_ALL=pl_PL.UTF-8`, żeby wynik nie zależał od sesji.

## Pułapki przy przetwarzaniu przed liczeniem

| Polecenie | Wynik dla `Zażółć gęślą jaźń` | Ocena |
|---|---|---|
| `tr 'a-z' 'A-Z'` | `ZAżółć GęśLą JAźń` | polskie litery pominięte |
| `tr 'ąćęłńóśźż' 'acelnoszz'` | `Zazzzzzznl gnozzlnc jazzzz` | tekst zniszczony, bo `tr` mapuje bajty |
| `sed 's/.*/\U&/'` | `ZAŻÓŁĆ GĘŚLĄ JAŹŃ` | poprawnie |
| `iconv -f utf-8 -t ascii//TRANSLIT` | `Zazolc gesla jazn` | poprawna transliteracja |
| `cut -c1-4` | `Zażó` | uutils liczy znaki (GNU `cut -c` liczy bajty) |
| `rev` | `ńźaj ąlśęg ćłóżaZ` | poprawnie |

Wniosek: `tr` stosuj tylko do znaków ASCII (`tr -d '\r'`, `tr ',' '\t'`, `tr -s ' '`). Po zamianie przez `tr` liczba bajtów i znaków może być inna niż się spodziewasz.

## Limity treści w praktyce

1. Zapisz tekst do pliku bez końca wiersza (`printf '%s'`).
2. Policz znaki: `wc -m < plik`.
3. Porównaj z limitem (SMS, meta description, pole bazy).
4. Dla pola bazy liczonego w bajtach policz także `wc -c < plik`.
5. Przy przycinaniu tekstu z polskimi literami tnij po znakach, nie po bajtach: `head -c` może przeciąć wielobajtowy znak na końcu.

## Pliki z Windows

- Plik CRLF ma dodatkowy bajt `\r` w każdym wierszu, więc `wc -c` jest większe niż dla tej samej treści z końcami Unix.
- `wc -l` liczy tyle samo wierszy, bo liczy `\n`.
- Normalizacja: `tr -d '\r' < plik.txt > plik.unix`.
- Wykrycie: `cat -A plik.txt | head -3` pokazuje `^M$` na końcach wierszy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wc` · danaco-id-0237 · plik `references/znaki-bajty-i-utf8.md`
