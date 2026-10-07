# web-ext — katalog kodów błędów lintu i różnice Manifest V2/V3

## Kody błędów/ostrzeżeń potwierdzone bezpośrednio testem na ns341156

| Kod | Poziom | Znaczenie | Naprawa |
|---|---|---|---|
| `ADDON_ID_REQUIRED` | error (V3) / — | Manifest V3 wymaga `browser_specific_settings.gecko.id` | dodaj sekcję z unikalnym ID w formie `nazwa@domena.pl` |
| `MISSING_ADDON_ID` | warning (V2) | To samo pole brakuje, ale w V2 to tylko ostrzeżenie | jak wyżej, mniej pilne dla V2 |
| `MANIFEST_FIELD_INVALID` | error | Pole ma zły typ danych (np. string zamiast tablicy) | popraw typ zgodnie z komunikatem (podaje oczekiwany kształt) |
| `VERSION_FORMAT_INVALID` | error | `version` zawiera litery/zły format | użyj 1–4 liczb całkowitych oddzielonych kropkami, bez liter, bez wiodących zer |
| `MISSING_DATA_COLLECTION_PERMISSIONS` | warning | Brak `browser_specific_settings.gecko.data_collection_permissions` | dodaj pole zgodnie z https://mzl.la/firefox-builtin-data-consent (wymagane dla nowych rozszerzeń) |

Każdy komunikat lintu zawiera link do dokumentacji MDN/Mozilli z pełnym wyjaśnieniem — przy
nieznanym kodzie błędu, nie zgaduj naprawy, otwórz podany link (poprzez treść odpowiedzi, nie trzeba
faktycznie nawigować przeglądarką, żeby zrozumieć wymóg z samego opisu w komunikacie).

## Pełne różnice Manifest V2 kontra V3 istotne dla lintu

| Aspekt | Manifest V2 | Manifest V3 |
|---|---|---|
| Akcja paska narzędzi | `browser_action` / `page_action` | ujednolicone jako `action` |
| Skrypty w tle | `background.scripts` (trwały proces) | `background.service_worker` (efemeryczny) — inna architektura, nie tylko zmiana nazwy pola |
| ID rozszerzenia | opcjonalne (tylko ostrzeżenie przy braku) | **wymagane** (błąd blokujący przy braku) |
| Uprawnienia hosta | częściowo w `permissions` | rozdzielone na `permissions` i `host_permissions` |
| Zgoda na zbieranie danych | nieobecne pole | `browser_specific_settings.gecko.data_collection_permissions` (ostrzeżenie, staje się wymagane) |
| Content Security Policy | string | obiekt z osobnymi kluczami per kontekst |

**Wniosek dla agenta doradzającego klientowi migrację V2→V3:** to NIE jest tylko zmiana kilku nazw
pól — zmiana modelu `background` (proces trwały → service worker efemeryczny) często wymaga
przepisania logiki rozszerzenia (np. jeśli kod zakładał trwały stan w pamięci między zdarzeniami),
nie tylko poprawek manifestu. `web-ext lint` wykrywa problemy manifestu, ale NIE analizuje, czy kod
JS jest zgodny z modelem service workera — to wymaga ręcznego przeglądu.

## Pełny przepływ `sign` (dla zadania z prawdziwymi kluczami klienta)

Gdy zadanie faktycznie dostarcza prawdziwe poświadczenia klienta (przez zmienną środowiskową albo
`/etc/danaco/klucze/`, zgodnie z zasadą z sekcji 4 głównego pliku — **nigdy nie wpisuj kluczy na
stałe ani nie wypisuj ich w logu**):

```bash
web-ext sign \
  --source-dir=ext \
  --api-key="$AMO_API_KEY" \
  --api-secret="$AMO_API_SECRET" \
  --channel=unlisted \
  --artifacts-dir=dist
```

`--channel unlisted` — podpisane, ale NIE publikowane w katalogu AMO (do dystrybucji własnym kanałem
klienta, np. przez stronę firmową) — zwykle właściwy wybór dla rozszerzeń tworzonych na zlecenie,
niepublikowanych w publicznym katalogu Mozilli. `--channel listed` wymaga pełnego procesu recenzji
AMO i publikacji w wyszukiwarce dodatków — znacznie dłuższy, formalny proces, zwykle poza zakresem
jednorazowego zadania agenta.

`--approval-timeout`/`--timeout` kontrolują, jak długo `web-ext sign` czeka na odpowiedź/zatwierdzenie
API Mozilli — w piaskownicy z limitem czasu `run_program` (600 s domyślnie) warto jawnie ustawić
rozsądny, krótszy timeout niż czekać na domyślne (potencjalnie długie) oczekiwanie na automatyczną
weryfikację po stronie Mozilli, żeby zadanie nie zostało przerwane w połowie operacji sieciowej.

## Konfiguracja przez plik `web-ext-config.js` zamiast powtarzania flag

```javascript
// web-ext-config.js w katalogu projektu (CommonJS)
module.exports = {
  sourceDir: "./ext",
  artifactsDir: "./dist",
  build: { overwriteDest: true },
  ignoreFiles: ["**/*.test.js", "*.map"],
};
```
Wykrywany automatycznie przez `--config-discovery` (domyślnie włączone) w katalogu roboczym i
katalogu domowym — dobry wzorzec dla repozytorium klienta z rozszerzeniem, gdzie te same ustawienia
(katalog źródłowy, wzorce ignorowania plików mapowań źródłowych/testów) mają obowiązywać przy każdym
wywołaniu `lint`/`build` bez powtarzania długich flag. `dump-config` (przepis 5.8 głównego pliku) to
właściwe narzędzie do potwierdzenia, że taki plik faktycznie został wykryty i zastosowany.

## Ignorowanie plików przy pakowaniu/lincie

`--ignore-files` (albo `ignoreFiles` w konfiguracji) wyklucza pliki pasujące do wzorców glob z
lintu/pakowania — przydatne dla plików testowych, map źródłowych, dokumentacji wewnętrznej
znajdującej się w tym samym katalogu co kod rozszerzenia, ale niepotrzebnej (a czasem niepożądanej —
np. komentarze deweloperskie) w finalnym pakiecie wysyłanym do sklepu/klienta.

## Checklista audytu rozszerzenia klienta przed publikacją

Wyprowadzona z ustaleń tego skilla, do systematycznego przeglądu kodu rozszerzenia dostarczonego
przez klienta:

1. **`web-ext lint --source-dir=.`** jako pierwszy krok — zero błędów krytycznych to warunek
   konieczny (nie wystarczający) do publikacji w dowolnym sklepie.
2. **Sprawdź wersję manifestu** (`manifest_version`) — jeśli `2`, ustal z klientem, czy potrzebna
   jest migracja do `3` (Chrome Web Store od pewnego czasu wymaga V3 dla nowych zgłoszeń; Firefox
   nadal akceptuje oba, ale V2 jest w fazie wycofywania w całym ekosystemie).
3. **Dla V3: potwierdź `browser_specific_settings.gecko.id`** obecny i w poprawnym formacie
   (przypomina adres e-mail albo UUID w nawiasach klamrowych).
4. **Sprawdź `permissions`/`host_permissions`** pod kątem zasady minimalnych uprawnień — rozszerzenie
   żądające szerszych uprawnień niż faktycznie potrzebuje do działania (np. `<all_urls>` gdy
   wystarczyłoby kilka konkretnych domen) budzi nieufność recenzentów sklepu i użytkowników,
   wydłuża/utrudnia proces recenzji AMO/Chrome Web Store.
5. **`web-ext build`** i inspekcja `unzip -l` wyniku — potwierdź, że w paczce NIE MA plików
   deweloperskich (`.git`, `node_modules`, plików `.env`, kluczy testowych) przypadkowo
   niewykluczonych przez `--ignore-files`.
6. **Manualna kontrola kodu `background`/`content_scripts`** pod kątem wywołań do zewnętrznych
   serwerów (`fetch`/`XMLHttpRequest`) — recenzenci sklepów zwracają szczególną uwagę na
   nieujawnioną telemetrię/zbieranie danych; `web-ext lint` NIE analizuje treści wywołań sieciowych
   w kodzie, tylko deklaracje manifestu.

## Instalacja tymczasowa do szybkiego podglądu bez `web-ext run`

Gdy zadanie ma dostęp do przeglądarki headless (np. przez `chrome-for-testing`), tymczasowe
załadowanie rozszerzenia bez pełnego `web-ext run` (które oczekuje interaktywnego okna):

```bash
env -u DISPLAY chrome --headless=new --disable-extensions-except=/pelna/sciezka/ext \
  --load-extension=/pelna/sciezka/ext about:blank
```
To rozwiązanie dotyczy rozszerzeń zgodnych z Chrome (Manifest V3 w formacie Chrome) — dla
rozszerzeń czysto Firefoksowych (API specyficzne dla `browser.*` bez polyfillu) taki test w
Chrome nie odzwierciedli pełnego zachowania docelowego w Firefoksie; traktuj to jako szybki test
załadowania/braku błędów startowych, nie pełną weryfikację funkcjonalną.

## Podsumowanie: co realnie sprawdza `web-ext lint`, a czego nie

Sprawdza: obecność i typ wymaganych pól manifestu, zgodność z wersją Manifest V2/V3, podstawowe
odwołania do plików deklarowanych w manifeście (czy wskazane ikony/skrypty istnieją), format numeru
wersji, obecność zalecanych/wymaganych pól prywatności. NIE sprawdza: logiki JavaScript (użyj
`eslint`), rzeczywistego działania w przeglądarce (użyj `run`/testu ręcznego), zgodności z konkretną
wersją API przeglądarki docelowej poza tym, co wynika z samego manifestu, ani treści komunikacji
sieciowej wykonywanej przez kod rozszerzenia w czasie działania.
