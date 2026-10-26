---
skill: observable
danaco-id: danaco-id-0156
program: observable
plik: references/integracje.md
temat: "Współpraca z duckdb, python-ocena, playwright i evidence-nowy: odesłania zamiast dublowania"
---

# Integracje

## Kiedy czytać ten plik

Gdy w potoku raportu są inne programy serwera: zapytania i dane (`duckdb`), pomiar palety i ocena ekranu (`python-ocena`), zrzuty (`playwright`), raporty z SQL (`evidence-nowy`). Paczka odsyła do nich zamiast powtarzać ich wiedzę.

| Potrzeba | Program i miejsce | Jak z `observable` |
|---|---|---|
| zapytania, typy, polskie CSV, okna, złączenia | `duckdb` (paczka `duckdb`, `references/polskie-dane.md`, `okna-i-zlaczenia.md`) | wynik zapytania jako ładowarka `*.csv.sh` (`ladowacze-danych.md`) |
| rozliczenie liczby z wejściem | `duckdb` (`kryteria-jakosci.md`, `kontrola-joinu.sql`) | suma kontrolna wejścia i strony przed oddaniem |
| pomiar palety dla daltonistów, symulacja wad | `python-ocena` (`scripts/paleta-cvd.py`, `daltonizm.py`) | `kolor-i-dostepnosc.md`: progi i wynik pomiaru |
| ocena ekranu, kontrast, regresja wizualna | `python-ocena` (`ocena-ekranu.py`, `regresja-wizualna.py`) | po zrzutach z `kontrola-raportu.mjs` |
| zrzuty, pętla wzroku, audyt dostępności | `playwright` (`petla-wzroku.sh`, `ocena-wizualna.mjs`, `przeglad-responsywny.mjs`) | `kontrola-raportu.mjs` sprawdza to, co dotyczy raportu: pismo SVG, obce hosty, lang; ogólny audyt kontrastu i fokusu daje `ocena-wizualna.mjs` na `dist/index.html` |
| raport z SQL i gotowymi komponentami | `evidence-nowy` | gdy autor zna SQL, a wykresy są typowe; `observable`, gdy forma jest nietypowa |
| styl CSS strony | `tailwindcss` | raport Frameworka stylujesz zwykłym CSS; Tailwind nie jest potrzebny |
| hosting statyczny, HTTPS | `caddy` | `dist/` jako `file_server` |

Wiedza o samych narzędziach leży w ich własnych paczkach; tutaj jest tylko miejsce styku z raportem, żeby agent wiedział, po który skrypt sięgnąć i w którym momencie pracy.

Kolejność w potoku: dane (`duckdb`) → ładowarki → szkielet (`nowy-raport.sh`) → `observable build` → zrzuty
(`kontrola-raportu.mjs`, `playwright`) → pomiar palety (`python-ocena`) → oddanie `dist/`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `references/integracje.md`
