---
skill: watchmedo
danaco-id: danaco-id-0914
program: watchmedo
plik: references/zdarzenia-i-wzorce.md
temat: "Zdarzenia systemu plików w watchmedo: created, modified, closed, wielokrotne wyzwolenie, wzorce -p, rekurencja -R, zmienne watch_src_path i watch_event_type, --drop"
---

# Zdarzenia, wzorce i wielokrotne wyzwalanie

**Kiedy czytać ten plik.** Sięgnij po niego, gdy polecenie uruchamia się kilka razy na jeden zapis pliku, gdy `watchmedo` nie widzi zmian w podkatalogu albo gdy chcesz wiedzieć, jakie zmienne opisują zdarzenie. Fakty z rejestru (watchdog 6.0, zweryfikowano 2026-10-01) i prób z 28.09.2026.

## Jakie zdarzenia zgłasza watchmedo

- System plików zgłasza osobno: utworzenie (`created`), zmianę (`modified`) i zamknięcie (`closed`) pliku.
- Pojedynczy zapis `echo tekst > plik` generuje kilka zdarzeń, zależnie od tego, jak program zapisuje plik.
- Próba z rejestru: `watchmedo shell-command -p "*.txt" -c "echo ZDARZENIE ${watch_event_type}" wx` po zapisie pliku wypisała `created`, `modified` i `closed`.
- Próba z 28.09: dwa zapisy do pliku dały pięć wykonań polecenia.

Wniosek: `watchmedo shell-command` uruchamia polecenie przy każdym zdarzeniu osobno, a nie raz na „logiczną” zmianę.

## Jak ograniczyć powtórzenia

| Sposób | Opis |
|---|---|
| `--drop` | pomija zdarzenia, które nadchodzą w trakcie wykonywania poprzedniego polecenia |
| filtr po `${watch_event_type}` | polecenie reaguje tylko na wybrany typ zdarzenia, na przykład `closed` |
| zabezpieczenie w poleceniu | blokada plikowa lub sprawdzenie sumy kontrolnej treści |

Jeśli wyzwalane polecenie ma efekt uboczny, który nie powinien się powtarzać w krótkim odstępie (kosztowna przebudowa), dodaj zabezpieczenie, zamiast zakładać jedno wywołanie na zapis.

## Zmienne dostępne w poleceniu

| Zmienna | Znaczenie |
|---|---|
| `${watch_src_path}` | ścieżka pliku, którego dotyczy zdarzenie |
| `${watch_event_type}` | typ zdarzenia: `created`, `modified`, `closed`, `deleted`, `moved` |

W poleceniu ujętym w apostrofy powłoka nie rozwija zmiennych; rozwija je dopiero `watchmedo`.

## Wzorce plików

- `-p`, `--patterns "WZORZEC"` zawęża zdarzenia do plików pasujących do wzorca, na przykład `-p "*.txt"`.
- Domyślnie zdarzenia dotyczą wszystkich plików.
- Wiele wzorców rozdziela się średnikiem.

## Rekurencja

- Bez `-R` (`--recursive`) `watchmedo` obserwuje tylko wskazany katalog, bez podkatalogów.
- Z `-R` obserwuje też podkatalogi, na przykład `watchmedo auto-restart -d src -p '*.py' -R -- python serwer.py`.

## Podgląd zdarzeń: `watchmedo log`

```
watchmedo log -v --patterns="*.txt" katalog
```

Opcja `-v` jest obowiązkowa: bez niej polecenie nic nie wypisuje, bo domyślny poziom pomija zdarzenia. Polecenie tylko wypisuje zdarzenia (utworzenie, zmiana, usunięcie, przeniesienie) na standardowe wyjście, bez uruchamiania czegokolwiek. Służy do diagnozy, co dokładnie generuje system plików.

## Proces obserwatora

- `watchmedo` z natury czeka na zdarzenia, więc w piaskownicy agenta zawsze uruchamiaj go z jawnym `timeout`.
- Proces bez ograniczenia czasu zablokuje wywołanie do limitu domyślnego (600 s) albo maksymalnego (3600 s).
- Do ciągłego nasłuchu w projekcie poza piaskownicą użyj narzędzi projektu (na przykład `nodemon` lub `vite`).

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie uruchamia się kilka razy | wiele zdarzeń na jeden zapis | `--drop`, filtr po `${watch_event_type}` |
| brak reakcji na zmianę w podkatalogu | brak `-R` | dodaj `-R` |
| polecenie nie widzi zmiennych | zmienne rozwinięte przez powłokę | ujmij polecenie w apostrofy |
| proces nie kończy się | brak `timeout` | `timeout SEKUNDY watchmedo …` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `watchmedo` · danaco-id-0914 · plik `references/zdarzenia-i-wzorce.md`
