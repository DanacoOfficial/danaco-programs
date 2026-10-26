---
skill: freesound
danaco-id: danaco-id-0500
program: freesound
plik: references/klucz-i-bledy.md
temat: "Freesound: klucz API i jego źródła, opcja wyszukiwania --licencja, komunikaty błędów, wybór między freesound, python-stable-audio i stock-szukaj"
---

# Klucz API i błędy w freesound

**Kiedy czytać ten plik.** Sięgnij po niego, gdy program zgłasza brak klucza albo błąd autoryzacji albo decydujesz, czy efekt wyszukać, czy wygenerować. Fakty z rejestru (zweryfikowano 2026-10-01) i z pomiarów 02.10.2026.

## Klucz API

- Program wymaga darmowego klucza Freesound.
- Klucz podajesz jedną z trzech dróg: zmienna `FREESOUND_API_KEY`, plik wskazany zmienną `FREESOUND_API_KEY_FILE` albo plik `/etc/danaco/klucze/freesound`.
- Program czyta klucz sam; nie wypisuj klucza na ekran ani do plików poza miejscami o prawach 0600.
- Rejestr z 01.10.2026 notuje brak klucza na serwerze; pomiary z 02.10.2026 pokazują działające wyszukiwanie. Stan klucza sprawdzisz po komunikacie programu, nie po tym opisie.

## Komunikaty błędów

| Komunikat | Znaczenie | Naprawa |
|---|---|---|
| `Brak klucza API` (kod wyjścia 1) | żadna z trzech dróg nie dała klucza | ustaw `FREESOUND_API_KEY_FILE` albo poproś właściciela o klucz |
| `Freesound: blad HTTP 401` z `Invalid token` | klucz nieprawidłowy | podaj poprawny klucz |

Klucz rejestruje się za darmo na stronie Freesound (adres wypisuje sam program przy braku klucza).

## Kryterium zbioru w wyszukiwaniu

Opcja `--licencja` przyjmuje wartości `cc0`, `cc-by` i `wszystkie` (domyślnie `wszystkie`) to kryterium wyszukiwania w API serwisu.
Autora, nazwę dźwięku i adres strony przepisuj z pliku `.json` obok pobranego dźwięku, nie z pamięci.

## Wybór źródła efektu

| Potrzeba | Narzędzie |
|---|---|
| gotowy nagrany efekt z serwisu | `freesound` |
| efekt wygenerowany z opisu, bez sieci | `python-stable-audio` (`small-sfx`) |
| efekty i zdjęcia z banków stock | `stock-szukaj` |
| głośność i przycięcie | `sox`, `ffmpeg-normalize` |

## Miejsce zapisu

Wyniki pobieraj do katalogu projektu lub `$TMPDIR`, nie do katalogu domowego (zamknięty do zapisu).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `freesound` · danaco-id-0500 · plik `references/klucz-i-bledy.md`
