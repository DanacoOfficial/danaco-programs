---
skill: szukaj-zdjec
danaco-id: danaco-id-0614
program: szukaj-zdjec
plik: references/klucze-bledy-i-weryfikacja.md
temat: "szukaj-zdjec: klucze Pexels i Unsplash, komunikaty błędów, pułapka -z wszystkie, zapytania po angielsku, błąd JSON z Openverse i ponawianie, weryfikacja wyniku i łańcuchy obróbki"
---

# Klucze, błędy i weryfikacja w szukaj-zdjec

**Kiedy czytać ten plik.** Sięgnij po niego, gdy program zgłasza brak klucza, `-z wszystkie` kończy się błędem, wyniki nie pasują do zapytania, skrypt wsadowy przerywa się wyjątkiem albo sprawdzasz zdjęcie przed użyciem. Fakty z rejestru (zweryfikowano 2026-10-01) i z pomiarów 02.10.2026.

## Klucze

- Openverse i Wikimedia działają bez klucza i są domyślnym punktem startowym.
- Pexels i Unsplash wymagają darmowych kluczy.
- Kolejność szukania klucza Pexels: zmienna `PEXELS_API_KEY`, plik wskazany zmienną `PEXELS_API_KEY_FILE`, plik `/etc/danaco/klucze/pexels`.
- Kolejność szukania klucza Unsplash: zmienna `UNSPLASH_ACCESS_KEY`, plik wskazany zmienną `UNSPLASH_ACCESS_KEY_FILE`, plik `/etc/danaco/klucze/unsplash`.
- Rejestr z 01.10.2026 notuje, że tych kluczy na serwerze nie ma; stan klucza poznasz po komunikacie programu.
- Nie odczytuj ani nie wypisuj zawartości plików z kluczami.

## Komunikaty błędów

| Komunikat | Kod wyjścia | Naprawa |
|---|---|---|
| `brak klucza Pexels: ustaw PEXELS_API_KEY, PEXELS_API_KEY_FILE … albo plik /etc/danaco/klucze/pexels` | 1 | podaj klucz albo wybierz `-z openverse,wikimedia` |
| `brak klucza Unsplash: ustaw UNSPLASH_ACCESS_KEY, UNSPLASH_ACCESS_KEY_FILE … albo plik /etc/danaco/klucze/unsplash` | 1 | jak wyżej |

Bez klucza program nie próbuje łączyć się z siecią, więc błąd pojawia się natychmiast. Oba komunikaty mają ten sam wzorzec, więc obsłużysz je jednym wyrażeniem regularnym.

## Pułapka: -z wszystkie

- `-z wszystkie` nie pomija cicho źródeł bez klucza: przerywa całe zapytanie na pierwszym niedostępnym źródle.
- W próbie program zakończył się błędem o braku klucza Pexels, nie zwracając wyników z Openverse i Wikimedia.
- Gdy klucze nie są ustawione, wymieniaj źródła jawnie: `-z openverse,wikimedia`.

## Zapytania po angielsku

- Serwisy źródłowe są indeksowane głównie po angielsku, więc zapytania polskie dają nietrafione wyniki.
- Zapytanie „gory” (bez „ó”) dało jako pierwszy wynik miasto Gori w Gruzji, a „kawa” wynik niepasujący do tematu.
- Tłumacz zapytanie na angielski, niezależnie od języka materiału.
- Zapytania polskie trafiają głównie w Wikimedia, co bywa przydatne dla tematów polskich.

## Błąd odpowiedzi z Openverse

- W jednej próbie zapytanie zakończyło się nieobsłużonym wyjątkiem `JSONDecodeError` (odpowiedź nie była poprawnym JSON).
- Powtórzenie tego samego polecenia chwilę później zakończyło się sukcesem.
- W skrypcie wsadowym dodaj pętlę ponawiania (do trzech prób z krótką przerwą).

## Weryfikacja wyniku

1. Pole `licencja` w wyniku lub w pliku `.json` odpowiada wymogowi projektu.
2. `magick identify plik.jpg` potwierdza poprawny obraz o deklarowanych wymiarach.
3. Kod wyjścia 0 jest warunkiem przejścia dalej w skrypcie.
4. Liczba plików `.jpg` równa się liczbie plików `.json`; różnica oznacza niepełne pobranie.
5. Zdjęcia z rozpoznawalnymi osobami i znakami towarowymi wymagają osobnej weryfikacji: licencja zdjęcia nie daje zgody na wizerunek ani użycie marki.

## Łańcuchy obróbki

- Ilustracja do artykułu: `szukaj-zdjec ZAPYTANIE --komercyjne --pobierz zdjecia/`, wybór zdjęcia, korekta (`rawtherapee`, `magick`), kompresja (`rimage`, `cjxl`), zachowanie `.json` w archiwum projektu.
- Dopasowanie do układu strony: `--orientacja pozioma` lub `pionowa`, potem `magick -resize` lub `-crop` do wymiarów kontenera.
- Podpis po polsku: `stock-szukaj/references/atrybucja.py` z opcją `--uzycie`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `szukaj-zdjec` · danaco-id-0614 · plik `references/klucze-bledy-i-weryfikacja.md`
