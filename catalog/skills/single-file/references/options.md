---
skill: single-file
danaco-id: danaco-id-1104
program: single-file
plik: references/options.md
temat: "Opcje single-file 2.16.3 pogrupowane według zadania, z wartościami domyślnymi z pomocy"
---

# Opcje według zadania

## Kiedy czytać ten plik

Gdy dobierasz opcje do strony albo szukasz sposobu, żeby plik wynikowy był mniejszy, wierniejszy lub bez niechcianych elementów. Pełna lista jest w `single-file --help`; tu są opcje, które zmieniają wynik w typowych zadaniach.

## Przeglądarka i czekanie

| Opcja | Domyślnie | Zastosowanie |
|---|---|---|
| `--browser-width`, `--browser-height` | 1280, 720 | rozmiar okna decyduje o układzie responsywnym |
| `--browser-mobile-emulation` | wył. | widok telefonu (360×800, skala 2, platforma Android) |
| `--browser-device-width/-height/-scale-factor` | wg trybu telefonu | własne wymiary urządzenia |
| `--user-agent`, `--accept-language` | domyślne Chrome | strony zależne od agenta lub języka |
| `--emulate-media-feature` | brak | np. `"prefers-color-scheme:dark"` dla trybu ciemnego |
| `--browser-wait-until` | `networkIdle` | `load`, `DOMContentLoaded`, `networkAlmostIdle`, `InteractiveTime` przy stronach, które nie milkną |
| `--browser-wait-until-delay` | 1000 ms | opóźnienie po osiągnięciu stanu |
| `--browser-wait-delay`, `--browser-wait-end-delay` | brak | stałe oczekiwanie przed zapisem i po nim |
| `--browser-load-max-time`, `--browser-capture-max-time` | 60000 ms | limity ładowania i zapisu |
| `--browser-wait-until-fallback` | wł. | po limicie zapisuje stan, jeśli strona doszła do `DOMContentLoaded` |

## Co jest blokowane i usuwane

| Opcja | Domyślnie | Skutek |
|---|---|---|
| `--block-scripts` | wł. | skrypty nie trafiają do pliku (wynik ich działania tak) |
| `--block-audios`, `--block-videos` | wł. | brak dźwięku i wideo w pliku |
| `--block-images`, `--block-fonts`, `--block-stylesheets` | wył. | `--block-images` daje plik tekstowy bez grafik |
| `--blocked-url-pattern` | brak | wyrażenie regularne adresów do pominięcia (reklamy, śledzenie) |
| `--removed-elements-selector` | brak | selektory CSS elementów do usunięcia (baner, okno zapisu do newslettera) |
| `--remove-hidden-elements` | wł. | usuwa elementy niewyświetlane |
| `--remove-unused-styles`, `--remove-unused-fonts` | wł. | mniejszy plik, ale reguły dla stanów nieużytych na stronie znikają |
| `--remove-frames` | wył. | pomija ramki |
| `--remove-no-script-tags` | wł. | usuwa `<noscript>` |
| `--max-resource-size` | 10 MB | większe zasoby są pomijane (z `--max-resource-size-enabled`) |

## Rozmiar i zawartość

| Opcja | Domyślnie | Skutek |
|---|---|---|
| `--image-reduction-factor` | 1 | dzieli wymiary PNG, JPEG i WEBP (2 = połowa), z `--image-quality` 0,8 |
| `--group-duplicate-images` | wł. | te same obrazy raz, jako zmienne CSS |
| `--compress-html` | wł. | usuwa zbędne odstępy |
| `--load-deferred-content` | wł. | doczytuje leniwe obrazy i ramki |
| `--load-deferred-content-max-idle-time` | 1500 ms | jak długo czekać na leniwe zasoby |
| `--insert-single-file-comment`, `--remove-saved-date` | wł., wył. | komentarz z adresem i datą w nagłówku pliku |
| `--insert-meta-csp` | wł. | polityka bezpieczeństwa w pliku blokuje żądania do sieci przy otwieraniu |
| `--insert-meta-noindex` | wył. | wstawia `noindex`, gdy plik trafia na publiczny serwer |
| `--include-infobar` | wył. | pasek z adresem źródła na stronie |

## Sesja i sieć

| Opcja | Zastosowanie |
|---|---|
| `--browser-cookies-file plik` | ciasteczka z pliku JSON lub Netscape; plik z prawami 600 |
| `--browser-cookie "nazwa,wartość,domena,ścieżka"` | pojedyncze ciasteczko w wierszu poleceń (trafia do historii powłoki) |
| `--http-header "Nazwa: wartość"` | dodatkowy nagłówek żądań |
| `--http-proxy-server`, `--http-proxy-username/-password` | serwer pośredniczący |
| `--browser-ignore-insecure-certs` | pomija błędy certyfikatu strony próbnej |
| `--browser-profile katalog` | kopia profilu przeglądarki z zalogowaną sesją (profil zakłada `--create-browser-profile`, który wymaga okna) |
| `--browser-script plik`, `--browser-stylesheet plik` | skrypt wykonany przed załadowaniem i arkusz wstawiony po nim |

## Wynik i nazwy plików

| Opcja | Zastosowanie |
|---|---|
| `--output-directory katalog` | katalog musi istnieć |
| `--filename-template` | szablon nazwy (`{page-title}`, `{url-pathname-flat}`, `{date-locale}`); domyślnie tytuł z datą |
| `--filename-conflict-action` | `uniquify` (domyślnie), `overwrite`, `skip` |
| `--filename-max-length` | 192 bajty |
| `--dump-json`, `--output-json` | podsumowanie z adresem, statusem HTTP i nagłówkami (`--dump-json` zostawia plik) |
| `--dump-content` | treść na stdout |
| `--errors-file`, `--console-messages-file` | dzienniki do diagnozy |
| `--save-raw-page` | zapis oryginalnego HTML bez przetwarzania w przeglądarce |
| `--embed-screenshot`, `--embed-pdf` | zrzut PNG lub PDF osadzony w archiwum ZIP albo samorozpakowującym się pliku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `single-file` · danaco-id-1104 · plik `references/options.md`
