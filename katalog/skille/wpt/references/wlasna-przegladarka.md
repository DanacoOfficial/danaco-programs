---
skill: wpt
danaco-id: danaco-id-1265
program: wpt
plik: references/wlasna-przegladarka.md
temat: "Testowanie zbudowanej przeglądarki i pętla regresji"
---

## Kiedy czytać ten plik

Gdy mierzysz zgodność własnej budowy przeglądarki (drzewo z `chromium-drzewo`) albo porównujesz dwie wersje.

## Przebieg

1. W drzewie budowy zbuduj cele `chrome` i `chromedriver` (`autoninja -C <katalog budowy> chrome chromedriver`); wersja główna sterownika musi zgadzać się z przeglądarką.
2. Uruchom: `wpt run --binary <katalog budowy>/chrome --webdriver-binary <katalog budowy>/chromedriver --log-wptreport nowa.json chrome dom`.
3. Bazą porównawczą jest przebieg tym samym poleceniem na Chrome 153 z `web/chrome` (domyślna binarka): `wpt run --log-wptreport baza.json chrome dom`.
4. `python3 "$SKILL_DIR/scripts/podsumowanie-raportu.py" baza.json --po nowa.json --glebokosc 2` wypisuje REGRESJE (testy, które w bazie przechodziły, a w nowej budowie nie).
5. Każdą regresję odtwórz pojedynczo z `--log-tbpl -`, zanim zaczniesz szukać przyczyny w kodzie.

## Zasady

- Raport z `--log-wptreport` jest jedynym wiarygodnym wynikiem; kod wyjścia i ostatnia linia logu nie wystarczą.
- Przy dużych katalogach dodaj `--processes 4` (domyślnie liczba rdzeni; serwer jest współdzielony).
- Wynik zapisuj w katalogu projektu, nie w `$TMPDIR`, jeśli ma służyć jako baza porównawcza po 24 godzinach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wpt` · danaco-id-1265 · plik `references/wlasna-przegladarka.md`
