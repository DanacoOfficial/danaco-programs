---
skill: observable
danaco-id: danaco-id-0156
program: observable
plik: references/konfiguracja-i-hostowanie.md
temat: "Ładowarki danych w różnych językach, importy z sieci i pamięć podręczna, podgląd na żywo, polecenia wysyłające dane do chmury"
---

# Ładowarki, sieć i podgląd Observable Framework

## Kiedy czytać ten plik

Czytaj go, gdy piszesz ładowarkę danych w Pythonie, R, SQL albo powłoce, gdy budowa kończy się błędem z powodu sieci
lub pamięci podręcznej importów, gdy uruchamiasz podgląd na żywo na serwerze współdzielonym albo gdy ktoś prosi o
`observable deploy` lub `observable login`. Konfigurację projektu, hostowanie i aktualizację raportu opisuje
`SKILL.md`.

## Spis treści

1. Ładowarki danych
2. Importy z sieci i pamięć podręczna
3. Podgląd na żywo
4. Polecenia wysyłające dane do chmury

## 1. Ładowarki danych

Ładowarka to plik w `src/` o nazwie wyniku z dopiskiem języka, na przykład `src/data/miasta.csv.py`. Framework
uruchamia go przy budowie, a jego standardowe wyjście staje się plikiem `miasta.csv`. Strona czyta wynik przez
`FileAttachment("data/miasta.csv").csv({typed: true})`.

| Język ładowarki | Uwagi |
|---|---|
| Python | `*.csv.py`; dla `pandas` użyj `#!/usr/bin/env python-dane` i pliku wykonywalnego albo przygotuj CSV wcześniej |
| R | uruchamiany interpreterem z `PATH` |
| SQL (DuckDB) | wynik zapytania jako CSV na wyjściu |
| powłoka | skrypt wypisujący CSV na wyjście |

Wszystkie ładowarki uruchamia interpreter z `PATH`, więc ten sam skrypt da inny wynik na serwerze bez wymaganego
programu. Szablon ładowarki w tej paczce (`assets/miasta.csv.py`) czyta `zamowienia.csv` położony obok siebie, sumuje
kwoty według miast i wypisuje `miasto,przychod`. Zasady:

- ładowarka pisze wynik na standardowe wyjście, a błędy kończy komunikatem i kodem różnym od zera;
- agregację wykonuj w ładowarce: do przeglądarki powinny trafiać dane zagregowane, nie surowe rekordy;
- wszystko, co trafi do `dist/`, może pobrać każdy odbiorca strony, więc bez danych osobowych i poufnych kolumn;
- ładowarkę sprawdź ręcznie przed budową, uruchamiając ją jak zwykły skrypt i oglądając wyjście.

## 2. Importy z sieci i pamięć podręczna

Importy pakietów npm (`d3`, `Plot`, `duckdb-wasm`) Framework pobiera przy budowie z `cdn.jsdelivr.net` do katalogu
`src/.observablehq/cache`. Bez sieci `observable build` kończy się błędem. Próba z jedną stroną i wykresem
`Plot.barY` zbudowała `dist/index.html` z 576 kB importów w 4,5 s. Katalog pamięci podręcznej zostaje w projekcie,
więc kolejne budowy tych samych importów są szybsze.

Program działa bez `npm install` w projekcie: nakładka `observable` wskazuje środowisko
`/danaco-nexus/danaco-programs/web/observable-framework/srodowisko` (Framework 1.13.4). Na serwerze sieć jest dostępna wyłącznie
przez pośrednika na portach 80 i 443, więc w piaskownicy agenta ustaw zmienne `HTTPS_PROXY` i `HTTP_PROXY`, jeśli
sesja ich nie ma.

## 3. Podgląd na żywo

```bash
observable preview --port 17012 --host 127.0.0.1
```

Serwer podglądu domyślnie słucha na porcie 3000. Na tym serwerze uruchamiaj go w tle z `--port` powyżej 20000, tylko
na 127.0.0.1, i zatrzymuj po PID po pracy. Podgląd odświeża stronę przy zmianie plików. Przed oddaniem raportu
zbuduj go poleceniem `observable build`, bo podgląd nie dowodzi, że budowa przechodzi.

## 4. Polecenia wysyłające dane do chmury

`observable deploy` i `observable login` wysyłają dane do chmury Observable. Nie uruchamiaj ich bez wyraźnej zgody
właściciela raportu i klienta: dane z raportu opuszczają wtedy serwer. `observable create` jest interaktywny i bez
terminala kończy się komunikatem „TTY initialization failed”, dlatego projekt zakłada się ręcznie
(`scripts/nowy-projekt.sh`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `references/konfiguracja-i-hostowanie.md`
