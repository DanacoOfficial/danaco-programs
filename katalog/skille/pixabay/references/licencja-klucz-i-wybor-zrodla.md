---
skill: pixabay
danaco-id: danaco-id-0591
program: pixabay
plik: references/licencja-klucz-i-wybor-zrodla.md
temat: "pixabay: klucz API i jego źródła, komunikaty błędów, licencja Pixabay a CC0, zakazy sprzedaży i znaku towarowego, wybór między pixabay, zdjecia-szukaj, szukaj-zdjec i muzea-cc0"
---

# Klucz, licencja i wybór źródła w pixabay

**Kiedy czytać ten plik.** Sięgnij po niego, gdy program zgłasza brak klucza, dokumentujesz źródło materiału dla klienta, nie masz pewności, czy wolno użyć obrazu w logo, albo wybierasz między kilkoma wyszukiwarkami zdjęć. Fakty z rejestru (zweryfikowano 2026-10-01).

## Klucz API

- Program wymaga darmowego klucza Pixabay.
- Klucz podajesz jedną z trzech dróg: zmienna `PIXABAY_API_KEY`, plik wskazany zmienną `PIXABAY_API_KEY_FILE` albo plik `/etc/danaco/klucze/pixabay`.
- Nie wypisuj klucza na ekran i nie zapisuj go w plikach poza miejscami o prawach 0600.
- Rejestr z 01.10.2026 notuje brak klucza na serwerze; stan klucza poznasz po komunikacie programu.

## Komunikaty błędów

| Komunikat | Znaczenie | Naprawa |
|---|---|---|
| `Brak klucza API: ustaw zmienna PIXABAY_API_KEY…` (kod 1) | żadna z dróg nie dała klucza | ustaw `PIXABAY_API_KEY_FILE` albo poproś właściciela o klucz |
| `Pixabay: blad HTTP 400` z `Invalid or missing API key` | klucz nieprawidłowy | podaj poprawny klucz |

Do czasu otrzymania klucza wyszukiwanie w pixabay jest nieużyteczne; użyj `zdjecia-szukaj` albo `szukaj-zdjec`.

## Licencja Pixabay

Licencja Pixabay jest własnym regulaminem serwisu, a nie standardową licencją Creative Commons.

| Zasada | Skutek |
|---|---|
| użycie komercyjne | dozwolone |
| atrybucja | niewymagana |
| sprzedaż niezmienionego pliku | zakazana |
| rejestracja obrazu jako znaku towarowego | zakazana |
| użycie jako logo | nie stosuj |

- Nie myl licencji Pixabay z CC0. CC0 nie ma żadnych ograniczeń, a licencja Pixabay ma zakazy podane wyżej.
- Przy dokumentowaniu źródła materiału klienta zapisz autora, adres strony i datę pobrania.
- Pełne warunki: strona z podsumowaniem licencji Pixabay.
- Regulamin serwisu może się zmieniać niezależnie od programu.

## Wybór źródła obrazu

| Potrzeba | Narzędzie |
|---|---|
| zdjęcie, ilustracja, wektor lub film stockowy z kluczem | `pixabay` |
| zdjęcie bez klucza, offline | `zdjecia-szukaj` (Unsplash Lite) |
| zdjęcia z Openverse i Wikimedia | `szukaj-zdjec` |
| dzieła historyczne CC0 | `muzea-cc0` |
| audio, materiały NASA, banki stock | `stock-szukaj` |

Pixabay sprawdzaj, gdy Openverse, Unsplash i Pexels nie mają odpowiedniego ujęcia.

## Dokumentowanie źródła dla klienta

1. Zapisz autora obrazu i adres jego strony z wyniku wyszukiwania.
2. Zapisz datę pobrania i informację, że obowiązuje licencja Pixabay.
3. Zapisz sposób użycia: element projektu, tło, ilustracja w tekście.
4. Dołącz zapis do dokumentacji projektu, obok pobranego pliku.
5. Przy wątpliwości co do dozwolonego użycia wybierz materiał na licencji CC0 (np. `muzea-cc0`).

## Miejsce zapisu

Wyniki pobieraj do katalogu projektu lub `$TMPDIR`, nie do katalogu domowego (zamknięty do zapisu).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pixabay` · danaco-id-0591 · plik `references/licencja-klucz-i-wybor-zrodla.md`
