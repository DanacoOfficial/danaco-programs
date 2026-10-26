---
skill: evidence-nowy
danaco-id: danaco-id-0131
program: evidence-nowy
plik: references/kryteria-i-bledy.md
temat: "Kryteria jakości raportu, lista kontrolna przed oddaniem i błędy typowe agenta przy Evidence"
---

# Kryteria jakości i błędy typowe

## Kiedy czytać ten plik

Po pierwszej budowie i przed oddaniem raportu. Sama udana budowa nic nie dowodzi: Evidence kończy `npm run build` kodem 0 także
przy błędnych zapytaniach.

## Pętla oceny

1. `bash $SKILL_DIR/scripts/zbuduj-i-sprawdz.sh KATALOG` (źródła, budowa, log, `lang`, zrzuty 375 i 1280 px, pomiar).
2. Obejrzyj oba PNG narzędziem Read: układ, obcięte osie, zawijanie wniosku, kolejność słupków.
3. Popraw, zbuduj ponownie. Zwykle dwa obiegi; budowa ok. 50 s.

## Progi

| Miara | Próg | Skąd |
|---|---|---|
| błędy zapytań w logu | 0 | `sprawdz-log-budowy.sh` |
| angielskie separatory w treści (`1,234`) | 0 | `kontrola-raportu.mjs` |
| `NaN`, `undefined`, `null` w treści | 0 | `kontrola-raportu.mjs` |
| przewijanie poziome strony przy 375 px | 0 px | `kontrola-raportu.mjs` |
| wykres bez treści (pusty canvas) | 0 | `kontrola-raportu.mjs` |
| najmniejszy ΔE palety (protanopia, deuteranopia, tritanopia) | co najmniej 10 | `python-ocena paleta-cvd.py` |
| wniosek na 375 px | do 5 linii | zrzut |
| liczba wskaźników na górze | 3-4 | zrzut |
| `lang` | `pl` | `kontrola-raportu.mjs` |

Host `extensions.duckdb.org` w kontroli to znane zachowanie DuckDB-WASM, nie błąd raportu (`komponenty-i-pulpit.md`, pułapka 9).

## Lista kontrolna przed oddaniem

- Pierwszy ekran zawiera odpowiedź na pytanie ze zlecenia, z liczbą wyliczoną z danych.
- Każdy wykres ma tytuł-wniosek i jedno pytanie; każda liczba jednostkę.
- Okres danych i źródło są w raporcie (zdanie pod wnioskiem albo stopka); porównywane okresy są równe.
- Liczby i miesiące po polsku także na osiach i w tabelach.
- Zrzuty obejrzane w obu szerokościach, bez obciętych osi i nachodzących etykiet.
- `build/` nie zawiera danych osobowych; serwer podglądu zatrzymany po PID.

## Błędy typowe agenta

| # | Błąd | Złe | Dobre |
|---|---|---|---|
| 1 | Uznanie raportu za gotowy po kodzie 0 budowy | brak zapytania do logu | `sprawdz-log-budowy.sh` i zrzut |
| 2 | Wniosek wpisany z głowy | „sprzedaż rośnie” bez liczby | `{zmiana(p / q - 1)}` z zapytania |
| 3 | Tytuł strony jako zdanie na pół ekranu | `title: Przychód rośnie o 17,8% wobec…` | krótki `title`, wniosek w akapicie |
| 4 | Liczby przez `fmt` dla odbiorcy polskiego | `2,480,158 zł` | `{zl(x)}`, kolumny tekstowe z SQL |
| 5 | Tekstowa oś X bez `sort=false` | słupki i linia w kolejności malejącej | `sort=false` albo data |
| 6 | `comparison` z wartością okresu porównawczego | `210 622 635,0%` | zmiana względna policzona w SQL |
| 7 | Domyślna paleta | niebieskie odcienie, protanopia ΔE 6,0 | Okabe-Ito w `evidence.config.yaml` |
| 8 | Porównanie niepełnego okresu z pełnym | I-IX 2026 wobec całego 2025 | I-IX z I-IX |
| 9 | Surowe rekordy w raporcie | 25 000 wierszy w Parquet w `build/` | agregaty w zapytaniach źródłowych `.sql` |
| 10 | Projekt w `$TMPDIR` | 700 MB znika po czyszczeniu | katalog projektu |
| 11 | Ocena wyglądu bez zrzutu | „wykres działa” | PNG w 375 i 1280 px obejrzane Read |
| 12 | Wykres kołowy, dziesięć serii, gradienty | nieczytelne | słupki poziome, najwyżej 4-5 kolorów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `evidence-nowy` · danaco-id-0131 · plik `references/kryteria-i-bledy.md`
