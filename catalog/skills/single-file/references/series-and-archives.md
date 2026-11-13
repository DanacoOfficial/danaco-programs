---
skill: single-file
danaco-id: danaco-id-1104
program: single-file
plik: references/series-and-archives.md
temat: "Lista adresów, przeszukiwanie linków, archiwa ZIP i samorozpakowujące, porównanie przed i po wdrożeniu"
---

# Serie i archiwa

## Kiedy czytać ten plik

Gdy zapisujesz więcej niż jedną stronę: katalog adresów, całą sekcję serwisu, archiwum do przekazania klientowi albo stan przed i po zmianie.

## Lista adresów

`--urls-file lista.txt` czyta po jednym adresie w wierszu; po adresie można podać opcje tylko dla niego (sprawdzono: `URL --filename-template=telefon.html --browser-mobile-emulation`). Wspólne opcje podajesz w wierszu poleceń. Do 8 przeglądarek pracuje naraz (`--max-parallel-workers`); na wspólnym serwerze ustaw 2–4. Ten sam adres wpisany dwa razy zostaje zapisany raz, więc wersje tej samej strony (komputer i telefon) zapisuj osobnymi wywołaniami. Wynik: wiersze `[1/2] saved URL (plik)`. Katalog z `--output-directory` musi istnieć.

## Przeszukiwanie linków

`--crawl-links` zapisuje strony linkowane z podanej. Sprawdzono na stronie głównej z jednym linkiem wewnętrznym i jednym zewnętrznym:

- `--crawl-max-depth 1` zapisuje stronę i linkowane z niej (głębiej tylko z wyższą wartością; `0` oznacza bez limitu, więc ostrożnie);
- domyślnie `--crawl-inner-links-only`: link zewnętrzny nie został pobrany;
- `--crawl-replace-urls` zamienia linki między zapisanymi stronami na ścieżki do plików, więc archiwum działa bez sieci;
- `--filename-template "{url-pathname-flat}.html"` daje nazwy od ścieżki adresu (`_oferta.html.html`).

Zapamiętanie sesji przeszukiwania: `--crawl-save-session sesja.json`, wznowienie `--crawl-load-session sesja.json`.

## Archiwum ZIP z całym serwisem

`--compress-content --crawl-save-archive` składa strony w jeden plik: każda strona w `pages/N/index.html` z własnymi zasobami, plus `sfz-pages.json`. Sprawdzono: archiwum z dwoma stronami miało 10 plików i 88 KB. Plik ma rozszerzenie zgodne z nazwą podaną w poleceniu, ale jest ZIP-em (zawartość `unzip -l archiwum.html`). Opcje: `--crawl-save-archive-dedup` (wspólne zasoby raz), `--crawl-save-archive-toc` (spis treści), `--crawl-save-archive-page-list` (lista stron w nagłówku).

## Samorozpakowujący się plik

`--compress-content` (z domyślnym `--self-extracting-archive`) daje jeden plik HTML, który po otwarciu rozpakowuje się w przeglądarce; ma stały narzut ok. 78 KB, więc opłaca się przy dużych stronach lub osadzonym zrzucie (`--embed-screenshot`) i PDF (`--embed-pdf`). Dla jednej małej strony zwykły zapis jest mniejszy (1783 B wobec 78701 B). `--password` szyfruje archiwum.

## Porównanie przed i po wdrożeniu

1. Przed zmianą: `scripts/zapisz-strone.sh URL przed/strona.html` dla każdej istotnej strony i ten sam zestaw opcji (szerokość okna, tryb telefonu).
2. Po zmianie: ta sama komenda do `po/`.
3. Różnice w treści: `diff <(sed 's/data:[^"]*//g' przed/strona.html) <(sed 's/data:[^"]*//g' po/strona.html)`; różnice wizualne: zrzuty obu plików (`shot-scraper` na `file://`) i porównanie obrazów.
4. Zapisy zachowaj w katalogu projektu z datą w nazwie katalogu.

## Dziennik błędów serii

`--errors-file bledy.txt` zapisuje błędy ładowania poszczególnych stron, a `--console-messages-file konsola.json` komunikaty konsoli strony. Seria z `--urls-file` kończy się kodem 0 także wtedy, gdy część stron zwróciła 404, więc statusy sprawdzaj osobno (`--dump-json`) albo pętlą z `scripts/zapisz-strone.sh`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `single-file` · danaco-id-1104 · plik `references/series-and-archives.md`
